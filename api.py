from __future__ import annotations

import base64
import binascii
import mimetypes
import sqlite3
import sys
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import data_store
from models import Mentor, Student
from scoring import SCORING_RULES, student_details

PHOTOS_DIR = BASE_DIR / "photos"
PHOTO_UPLOAD_DIR = PHOTOS_DIR / "uploads"


class MentorCompetitionAPI:
    """Business logic exposed to the PyWebview front-end."""

    max_students_per_mentor: int = 2

    def __init__(self, mentors: Optional[List[Mentor]] = None):
        self._mentors: List[Mentor] = []
        self._selections: Dict[str, List[str]] = {}
        self._judgements: Dict[str, Dict[str, Dict[str, Optional[bool]]]] = {}
        self._exam_session_id: Optional[str] = None
        self._exam_teacher: Optional[str] = None
        self._exam_mode: str = "practice"
        self._exam_last_session_id: Optional[str] = None
        self._exam_last_total_score: Optional[int] = None
        self._photo_upload_dir: Path = PHOTO_UPLOAD_DIR
        if mentors is not None:
            self._refresh_state(mentors)
        else:
            self._reload_mentors()

    @property
    def photo_upload_dir(self) -> Path:
        return self._photo_upload_dir

    @photo_upload_dir.setter
    def photo_upload_dir(self, value: Path) -> None:
        self._photo_upload_dir = Path(value)

    # --------------------------------------------------------------------- #
    # Public API used by the front-end
    # --------------------------------------------------------------------- #
    def get_initial_state(self) -> Dict[str, object]:
        return {
            "mentors": self._serialize_all_mentors(),
            "scoreboard": self._build_scoreboard(),
            "scoring_rules": SCORING_RULES,
            "max_students_per_mentor": self.max_students_per_mentor,
            "exam": {
                "active": self._exam_session_id is not None,
                "session_id": self._exam_session_id,
                "teacher_name": self._exam_teacher,
                "mode": self._exam_mode,
                "last_session_id": self._exam_last_session_id,
                "last_total_score": self._exam_last_total_score,
            },
        }

    def select_student(self, mentor_id: str, student_id: str) -> Dict[str, object]:
        mentor = self._find_mentor(mentor_id)
        if not mentor:
            return {"success": False, "error": "未找到导师"}

        selections = self._selections.setdefault(mentor_id, [])
        if len(selections) >= self.max_students_per_mentor:
            return {"success": False, "error": "该导师的名额已满"}

        if student_id in selections:
            return {"success": False, "error": "该学生已被选择"}

        student = self._find_student(mentor, student_id)
        if not student:
            return {"success": False, "error": "未找到学生"}

        selections.append(student_id)
        self._initialise_judgements(mentor.id, student)
        mentor_complete = len(selections) >= self.max_students_per_mentor
        all_complete = all(
            len(ids) >= self.max_students_per_mentor for ids in self._selections.values()
        )

        return {
            "success": True,
            "mentor": self._serialize_mentor(mentor),
            "student": self._serialize_student(student, mentor_id),
            "mentor_completed": mentor_complete,
            "all_completed": all_complete,
            "scoreboard": self._build_scoreboard(),
        }

    def reset_mentor(self, mentor_id: str) -> Dict[str, object]:
        mentor = self._find_mentor(mentor_id)
        if not mentor:
            return {"success": False, "error": "未找到导师"}

        self._selections[mentor_id] = []
        self._judgements[mentor_id] = {}
        return {
            "success": True,
            "mentor": self._serialize_mentor(mentor),
            "scoreboard": self._build_scoreboard(),
        }

    def judge_detail(
        self, mentor_id: str, student_id: str, detail_key: str, verdict: bool
    ) -> Dict[str, object]:
        mentor = self._find_mentor(mentor_id)
        if not mentor:
            return {"success": False, "error": "未找到导师"}

        student = self._find_student(mentor, student_id)
        if not student:
            return {"success": False, "error": "未找到学生"}

        if student_id not in self._selections.get(mentor_id, []):
            return {"success": False, "error": "请先选定该学生"}

        if detail_key not in SCORING_RULES:
            return {"success": False, "error": "评分项不存在"}

        judgements = self._initialise_judgements(mentor_id, student)
        judgements[detail_key] = bool(verdict)

        return {
            "success": True,
            "mentor": self._serialize_mentor(mentor),
            "scoreboard": self._build_scoreboard(),
        }

    def record_student_review(self, payload: Dict[str, Any]) -> Dict[str, object]:
        mentor_id = str(payload.get("mentor_id", "")).strip()
        student_id = str(payload.get("student_id", "")).strip()
        notes = self._clean_optional_str(payload.get("notes"))
        if not mentor_id or not student_id:
            return {"success": False, "error": "导师或学生信息缺失"}

        mentor = self._find_mentor(mentor_id)
        if not mentor:
            return {"success": False, "error": "未找到导师"}
        student = self._find_student(mentor, student_id)
        if not student:
            return {"success": False, "error": "未找到学生"}

        judgements = self._initialise_judgements(mentor_id, student)
        total_score = self._awarded_points(mentor_id, student)
        details = []
        for key, rule in SCORING_RULES.items():
            verdict = judgements.get(key)
            details.append(
                {
                    "key": key,
                    "label": rule["label"],
                    "points": rule["points"],
                    "verdict": None if verdict is None else bool(verdict),
                }
            )

        entry = {
            "mentor_id": mentor.id,
            "mentor_name": mentor.name,
            "student_id": student.id,
            "student_name": student.name,
            "total_score": total_score,
            "notes": notes,
            "reviewed_at": datetime.utcnow().isoformat(),
            "details": details,
            "session_id": self._exam_session_id,
        }
        data_store.log_student_review(entry)

        reviews = data_store.list_student_reviews(mentor.id)

        response: Dict[str, object] = {
            "success": True,
            "total_score": total_score,
            "details": details,
            "mentor": self._serialize_mentor(mentor),
            "student": self._serialize_student(student, mentor.id),
            "reviews": reviews,
        }
        return response

    def list_student_reviews(
        self, mentor_id: Optional[str] = None, limit: Optional[int] = None
    ) -> Dict[str, object]:
        reviews = data_store.list_student_reviews(mentor_id, limit)
        return {"success": True, "reviews": reviews}

    def delete_student_review(
        self, review_id: int, mentor_id: Optional[str] = None
    ) -> Dict[str, object]:
        try:
            review_id_int = int(review_id)
        except (TypeError, ValueError):
            return {"success": False, "error": "无效的记录 ID"}

        if not data_store.delete_student_review(review_id_int):
            return {"success": False, "error": "未找到记录"}

        reviews = data_store.list_student_reviews(mentor_id)
        return {"success": True, "reviews": reviews}

    # ------------------------------------------------------------------ #
    # CRUD operations for mentors and students
    # ------------------------------------------------------------------ #
    def create_mentor(self, payload: Dict[str, Any]) -> Dict[str, object]:
        validation = self._validate_payload(payload, ["name"])
        if validation is not None:
            return validation

        mentor_id = str(payload.get("id", "")).strip() or self._generate_identifier("mentor")
        name = str(payload.get("name", "未命名导师")).strip() or "未命名导师"
        title = str(payload.get("title", "未填写职称")).strip() or "未填写职称"
        description = str(payload.get("description", "")).strip()

        mentor = Mentor(
            id=mentor_id,
            name=name,
            title=title,
            description=description,
            students=[],
        )
        try:
            data_store.create_mentor(mentor)
        except sqlite3.IntegrityError:
            return {"success": False, "error": "导师 ID 已存在"}

        self._reload_mentors()
        created = self._find_mentor(mentor.id)
        return {
            "success": True,
            "mentor": self._serialize_mentor(created) if created else None,
            "mentors": self._serialize_all_mentors(),
            "scoreboard": self._build_scoreboard(),
        }

    def update_mentor(self, mentor_id: str, payload: Dict[str, Any]) -> Dict[str, object]:
        mentor_id = mentor_id.strip()
        if not mentor_id:
            return {"success": False, "error": "导师 ID 不能为空"}

        existing = data_store.get_mentor(mentor_id)
        if not existing:
            return {"success": False, "error": "未找到导师"}

        updated = Mentor(
            id=existing.id,
            name=str(payload.get("name", existing.name)).strip() or existing.name,
            title=str(payload.get("title", existing.title)).strip() or existing.title,
            description=str(payload.get("description", existing.description)).strip()
            or existing.description,
            students=existing.students,
        )
        data_store.update_mentor(updated)
        self._reload_mentors()
        mentor = self._find_mentor(mentor_id)
        return {
            "success": True,
            "mentor": self._serialize_mentor(mentor) if mentor else None,
            "mentors": self._serialize_all_mentors(),
            "scoreboard": self._build_scoreboard(),
        }

    def delete_mentor(self, mentor_id: str) -> Dict[str, object]:
        mentor_id = mentor_id.strip()
        if not mentor_id:
            return {"success": False, "error": "导师 ID 不能为空"}

        if not data_store.delete_mentor(mentor_id):
            return {"success": False, "error": "未找到导师"}

        self._reload_mentors()
        return {
            "success": True,
            "mentors": self._serialize_all_mentors(),
            "scoreboard": self._build_scoreboard(),
        }

    def create_student(self, mentor_id: str, payload: Dict[str, Any]) -> Dict[str, object]:
        mentor_id = mentor_id.strip()
        if not mentor_id:
            return {"success": False, "error": "导师 ID 不能为空"}

        if not data_store.get_mentor(mentor_id):
            return {"success": False, "error": "未找到导师"}

        validation = self._validate_payload(payload, ["name"])
        if validation is not None:
            return validation

        student = self._student_from_payload(
            payload, default_id=self._generate_identifier("student")
        )
        student.photo_path = self._process_photo_payload(student.id, payload, None)
        try:
            stored = data_store.create_student(mentor_id, student)
        except sqlite3.IntegrityError:
            return {"success": False, "error": "学生 ID 已存在"}

        self._reload_mentors()
        mentor = self._find_mentor(mentor_id)
        created_student = (
            self._find_student(mentor, stored.id) if mentor and stored else None
        )
        return {
            "success": True,
            "mentor": self._serialize_mentor(mentor) if mentor else None,
            "student": self._serialize_student(created_student, mentor_id)
            if mentor and created_student
            else None,
            "mentors": self._serialize_all_mentors(),
            "scoreboard": self._build_scoreboard(),
        }

    def update_student(self, *args: Any) -> Dict[str, object]:
        if len(args) == 2:
            student_id_raw, payload = args
            mentor_hint: Optional[str] = None
        elif len(args) == 3:
            mentor_hint, student_id_raw, payload = args
            mentor_hint = str(mentor_hint or "").strip() or None
        else:
            return {"success": False, "error": "参数数量不正确"}

        student_id = str(student_id_raw or "").strip()
        if not student_id:
            return {"success": False, "error": "学生 ID 不能为空"}

        if not isinstance(payload, dict):
            return {"success": False, "error": "学生数据格式不正确"}

        existing = data_store.get_student(student_id)
        if not existing:
            return {"success": False, "error": "未找到学生"}

        new_mentor_id = payload.get("mentor_id")
        target_mentor_id: Optional[str]
        if new_mentor_id is None:
            target_mentor_id = mentor_hint
        else:
            target_mentor_id = str(new_mentor_id).strip()
            if not target_mentor_id:
                target_mentor_id = None

        if target_mentor_id and not data_store.get_mentor(target_mentor_id):
            return {"success": False, "error": "目标导师不存在"}

        updated = Student(
            id=existing.id,
            name=str(payload.get("name", existing.name)).strip() or existing.name,
            political_status=str(payload.get("political_status", existing.political_status)).strip()
            or existing.political_status,
            ethnicity=str(payload.get("ethnicity", existing.ethnicity)).strip()
            or existing.ethnicity,
            grade_major=str(payload.get("grade_major", existing.grade_major)).strip()
            or existing.grade_major,
            dorm=str(payload.get("dorm", existing.dorm)).strip() or existing.dorm,
            hometown=str(payload.get("hometown", existing.hometown)).strip()
            or existing.hometown,
            financial_status=str(payload.get("financial_status", existing.financial_status)).strip()
            or existing.financial_status,
            scholarship=str(payload.get("scholarship", existing.scholarship)).strip()
            or existing.scholarship,
            failed_courses=str(payload.get("failed_courses", existing.failed_courses)).strip()
            or existing.failed_courses,
            psychological_record=str(
                payload.get("psychological_record", existing.psychological_record)
            ).strip()
            or existing.psychological_record,
            avatar_color=str(payload.get("avatar_color", existing.avatar_color)).strip()
            or existing.avatar_color,
            photo_path=existing.photo_path,
        )

        updated.photo_path = self._process_photo_payload(updated.id, payload, existing.photo_path)
        data_store.update_student(updated, mentor_id=target_mentor_id)
        self._reload_mentors()
        mentor, student = self._locate_student(student_id)
        return {
            "success": True,
            "mentor": self._serialize_mentor(mentor) if mentor else None,
            "student": self._serialize_student(student, mentor.id) if mentor and student else None,
            "mentors": self._serialize_all_mentors(),
            "scoreboard": self._build_scoreboard(),
        }

    def delete_student(self, *args: Any) -> Dict[str, object]:
        if not args:
            return {"success": False, "error": "学生 ID 不能为空"}

        if len(args) == 1:
            student_id_raw = args[0]
        else:
            student_id_raw = args[1]

        student_id = str(student_id_raw or "").strip()
        if not student_id:
            return {"success": False, "error": "学生 ID 不能为空"}

        mentor_before, student_before = self._locate_student(student_id)
        if not data_store.delete_student(student_id):
            return {"success": False, "error": "未找到学生"}
        if student_before and student_before.photo_path:
            self._delete_photo_file(student_before.photo_path)

        self._reload_mentors()
        mentor = self._find_mentor(mentor_before.id) if mentor_before else None
        return {
            "success": True,
            "mentor": self._serialize_mentor(mentor) if mentor else None,
            "mentors": self._serialize_all_mentors(),
            "scoreboard": self._build_scoreboard(),
        }

    # ------------------------------------------------------------------ #
    # Exam workflow management
    # ------------------------------------------------------------------ #
    def start_exam(self, teacher_name: str, mode: str = "formal") -> Dict[str, object]:
        teacher = str(teacher_name or "").strip()
        if not teacher:
            return {"success": False, "error": "教师姓名不能为空"}
        exam_mode = mode if mode in {"formal", "practice"} else "formal"
        if self._exam_session_id:
            data_store.cancel_exam_session(self._exam_session_id)
        session_id = data_store.start_exam_session(teacher, exam_mode)
        self._exam_session_id = session_id
        self._exam_teacher = teacher
        self._exam_mode = exam_mode
        self._reload_mentors()
        self._reset_runtime_state()
        state = self.get_initial_state()
        return {
            "success": True,
            "exam_session_id": session_id,
            "teacher_name": teacher,
            "mode": exam_mode,
            "state": state,
        }

    def finalize_exam(self) -> Dict[str, object]:
        if not self._exam_session_id:
            return {"success": False, "error": "当前没有正在进行的正式考试"}
        scoreboard = self._build_scoreboard()
        total_score = sum(row["total_score"] for row in scoreboard)
        answers: List[Dict[str, object]] = []
        for mentor in self._mentors:
            selection = self._selections.get(mentor.id, [])
            for order, student_id in enumerate(selection, start=1):
                student = self._find_student(mentor, student_id)
                if not student:
                    continue
                judgements = self._initialise_judgements(mentor.id, student)
                details = []
                awarded = 0
                for key, rule in SCORING_RULES.items():
                    verdict = judgements.get(key)
                    if verdict:
                        awarded += rule["points"]
                    details.append(
                        {
                            "key": key,
                            "verdict": None if verdict is None else bool(verdict),
                            "points": rule["points"],
                        }
                    )
                answers.append(
                    {
                        "mentor_id": mentor.id,
                        "student_id": student.id,
                        "selection_order": order,
                        "total_score": awarded,
                        "details": details,
                    }
                )
        session_id = self._exam_session_id
        if answers:
            data_store.save_exam_answers(session_id, answers)
        data_store.finalize_exam_session(session_id, total_score)
        self._exam_last_session_id = session_id
        self._exam_last_total_score = total_score
        self._exam_session_id = None
        self._exam_teacher = None
        self._exam_mode = "practice"
        state = self.get_initial_state()
        return {
            "success": True,
            "exam_session_id": session_id,
            "total_score": total_score,
            "scoreboard": scoreboard,
            "state": state,
        }

    def reset_app(self) -> Dict[str, object]:
        if self._exam_session_id:
            data_store.cancel_exam_session(self._exam_session_id)
        self._exam_session_id = None
        self._exam_teacher = None
        self._exam_mode = "practice"
        self._reload_mentors()
        self._reset_runtime_state()
        state = self.get_initial_state()
        return {"success": True, "state": state}

    def list_exam_history(self, limit: Optional[int] = None) -> Dict[str, object]:
        sessions = data_store.list_exam_sessions(limit=limit)
        return {"success": True, "sessions": sessions}

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #
    def _reload_mentors(self) -> None:
        data_store.init_database(seed=True)
        mentors = data_store.list_mentors()
        self._refresh_state(mentors)

    def _refresh_state(self, mentors: List[Mentor]) -> None:
        previous_selections = self._selections
        previous_judgements = self._judgements

        self._mentors = mentors
        new_selections: Dict[str, List[str]] = {}
        new_judgements: Dict[str, Dict[str, Dict[str, Optional[bool]]]] = {}

        for mentor in self._mentors:
            valid_ids = {student.id for student in mentor.students}
            new_selections[mentor.id] = [
                sid for sid in previous_selections.get(mentor.id, []) if sid in valid_ids
            ]

            mentor_judge: Dict[str, Dict[str, Optional[bool]]] = {}
            previous_for_mentor = previous_judgements.get(mentor.id, {})
            for student in mentor.students:
                template = {key: None for key in SCORING_RULES}
                previous_student = previous_for_mentor.get(student.id) or {}
                for key in SCORING_RULES:
                    if key in previous_student:
                        template[key] = previous_student[key]
                mentor_judge[student.id] = template
            new_judgements[mentor.id] = mentor_judge

        self._selections = new_selections
        self._judgements = new_judgements

    def _reset_runtime_state(self) -> None:
        self._selections = {mentor.id: [] for mentor in self._mentors}
        self._judgements = {mentor.id: {} for mentor in self._mentors}

    def _serialize_all_mentors(self) -> List[Dict[str, object]]:
        return [self._serialize_mentor(mentor) for mentor in self._mentors]

    def _find_mentor(self, mentor_id: str) -> Optional[Mentor]:
        for mentor in self._mentors:
            if mentor.id == mentor_id:
                return mentor
        return None

    def _find_student(self, mentor: Mentor, student_id: str) -> Optional[Student]:
        for student in mentor.students:
            if student.id == student_id:
                return student
        return None

    def _locate_student(self, student_id: str) -> Tuple[Optional[Mentor], Optional[Student]]:
        for mentor in self._mentors:
            for student in mentor.students:
                if student.id == student_id:
                    return mentor, student
        return None, None

    def _serialize_student(self, student: Optional[Student], mentor_id: str) -> Optional[Dict[str, object]]:
        if student is None:
            return None
        judgements = self._initialise_judgements(mentor_id, student)
        details_data = {item["key"]: item for item in student_details(student)}
        return {
            "id": student.id,
            "name": student.name,
            "avatar": student.avatar,
            "details": [
                {
                    "key": key,
                    "label": rule["label"],
                    "value": details_data.get(key, {}).get("value", "暂无信息"),
                    "points": rule["points"],
                    "revealed": judgements.get(key) is not None,
                    "verdict": (
                        "correct"
                        if judgements.get(key) is True
                        else "incorrect"
                        if judgements.get(key) is False
                        else None
                    ),
                }
                for key, rule in SCORING_RULES.items()
            ],
            "total_points": self._awarded_points(mentor_id, student),
            "selected": student.id in self._selections.get(mentor_id, []),
            "political_status": student.political_status,
            "ethnicity": student.ethnicity,
            "grade_major": student.grade_major,
            "dorm": student.dorm,
            "hometown": student.hometown,
            "financial_status": student.financial_status,
            "scholarship": student.scholarship,
            "failed_courses": student.failed_courses,
            "psychological_record": student.psychological_record,
            "photo_path": student.photo_path or "",
        }

    def _serialize_mentor(self, mentor: Optional[Mentor]) -> Optional[Dict[str, object]]:
        if mentor is None:
            return None
        selection = self._selections.get(mentor.id, [])
        serialized_students = [
            self._serialize_student(student, mentor.id) for student in mentor.students
        ]
        selected_students: List[Dict[str, object]] = []
        total_score = 0
        for sid in selection:
            student = self._find_student(mentor, sid)
            if not student:
                continue
            total_score += self._awarded_points(mentor.id, student)
            serialized = self._serialize_student(student, mentor.id)
            if serialized:
                selected_students.append(serialized)

        return {
            "id": mentor.id,
            "name": mentor.name,
            "title": mentor.title,
            "description": mentor.description,
            "students": serialized_students,
            "selected_student_ids": selection,
            "selected_students": selected_students,
            "total_score": total_score,
            "completed": len(selection) >= self.max_students_per_mentor,
            "remaining_slots": self.max_students_per_mentor - len(selection),
        }

    def _build_scoreboard(self) -> List[Dict[str, object]]:
        board: List[Dict[str, object]] = []
        for mentor in self._mentors:
            selected_ids = self._selections.get(mentor.id, [])
            total_score = 0
            for sid in selected_ids:
                student = self._find_student(mentor, sid)
                if student:
                    total_score += self._awarded_points(mentor.id, student)
            board.append(
                {
                    "mentor_id": mentor.id,
                    "mentor_name": mentor.name,
                    "mentor_title": mentor.title,
                    "selected_count": len(selected_ids),
                    "total_score": total_score,
                    "completed": len(selected_ids) >= self.max_students_per_mentor,
                }
            )
        board.sort(key=lambda item: item["total_score"], reverse=True)
        return board

    def _initialise_judgements(
        self, mentor_id: str, student: Student
    ) -> Dict[str, Optional[bool]]:
        mentor_map = self._judgements.setdefault(mentor_id, {})
        detail_map = mentor_map.setdefault(
            student.id, {key: None for key in SCORING_RULES.keys()}
        )
        for key in SCORING_RULES.keys():
            detail_map.setdefault(key, None)
        return detail_map

    def _awarded_points(self, mentor_id: str, student: Student) -> int:
        judgements = self._initialise_judgements(mentor_id, student)
        total = 0
        for key, rule in SCORING_RULES.items():
            if judgements.get(key):
                total += rule["points"]
        return total

    @staticmethod
    def _validate_payload(payload: Dict[str, Any], required: List[str]) -> Optional[Dict[str, object]]:
        missing = [field for field in required if not str(payload.get(field, "")).strip()]
        if missing:
            return {"success": False, "error": f"缺少必要字段: {', '.join(missing)}"}
        return None

    @staticmethod
    def _clean_optional_str(value: Any) -> Optional[str]:
        if value is None:
            return None
        text = str(value).strip()
        return text or None

    @staticmethod
    def _generate_identifier(prefix: str) -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    @staticmethod
    def _safe_extension(source: Optional[str]) -> str:
        if not source:
            return ".png"
        suffix = Path(str(source)).suffix.lower()
        if suffix and len(suffix) <= 6:
            return suffix
        return ".png"

    def _ensure_photo_directory(self) -> Path:
        directory = self._photo_upload_dir
        directory.mkdir(parents=True, exist_ok=True)
        return directory

    def _save_photo_data(self, student_id: str, photo_data: str, filename: Optional[str]) -> Optional[str]:
        data_str = str(photo_data or "").strip()
        if not data_str:
            return None
        header, encoded = "", data_str
        extension = None
        if data_str.startswith("data:") and "," in data_str:
            header, encoded = data_str.split(",", 1)
            mime = header.split(";")[0][5:] if ";" in header else header[5:]
            extension = mimetypes.guess_extension(mime) or ".png"
        try:
            binary = base64.b64decode(encoded)
        except (ValueError, binascii.Error):
            return None

        if extension is None:
            extension = self._safe_extension(filename)
        if not extension.startswith("."):
            extension = f".{extension.lstrip('.')}"

        upload_dir = self._ensure_photo_directory()
        file_name = f"{student_id}_{uuid.uuid4().hex[:8]}{extension}"
        file_path = upload_dir / file_name
        try:
            file_path.write_bytes(binary)
        except OSError:
            return None
        try:
            return file_path.relative_to(BASE_DIR).as_posix()
        except ValueError:
            return file_path.as_posix()

    def _delete_photo_file(self, stored_path: Optional[str], preserve_path: Optional[str] = None) -> None:
        if not stored_path or stored_path == preserve_path:
            return
        try:
            candidate = Path(stored_path)
            if not candidate.is_absolute():
                candidate = (BASE_DIR / candidate).resolve()
            else:
                candidate = candidate.resolve()
        except OSError:
            return
        try:
            upload_root = self.photo_upload_dir.resolve()
        except OSError:
            return
        if upload_root not in candidate.parents:
            return
        try:
            candidate.unlink(missing_ok=True)
        except OSError:
            pass

    def _process_photo_payload(
        self, student_id: str, payload: Dict[str, Any], existing_path: Optional[str]
    ) -> Optional[str]:
        if payload.get("photo_remove"):
            self._delete_photo_file(existing_path)
            return None

        photo_data = payload.get("photo_data")
        if photo_data:
            new_path = self._save_photo_data(student_id, photo_data, payload.get("photo_filename"))
            if new_path:
                self._delete_photo_file(existing_path, preserve_path=new_path)
                return new_path

        if "photo_path" in payload:
            cleaned = self._clean_optional_str(payload.get("photo_path"))
            if cleaned:
                return cleaned
            self._delete_photo_file(existing_path)
            return None

        return existing_path

    def _student_from_payload(
        self, payload: Dict[str, Any], default_id: Optional[str] = None
    ) -> Student:
        student_id = str(payload.get("id", "")).strip()
        if not student_id:
            student_id = default_id or self._generate_identifier("student")
        name = str(payload.get("name", "未命名学生")).strip() or "未命名学生"
        return Student(
            id=student_id,
            name=name,
            political_status=str(payload.get("political_status", "")).strip(),
            ethnicity=str(payload.get("ethnicity", "")).strip(),
            grade_major=str(payload.get("grade_major", "")).strip(),
            dorm=str(payload.get("dorm", "")).strip(),
            hometown=str(payload.get("hometown", "")).strip(),
            financial_status=str(payload.get("financial_status", "")).strip(),
            scholarship=str(payload.get("scholarship", "")).strip(),
            failed_courses=str(payload.get("failed_courses", "")).strip(),
            psychological_record=str(payload.get("psychological_record", "")).strip(),
            avatar_color=str(payload.get("avatar_color", "#2f80ed")).strip() or "#2f80ed",
            photo_path=self._clean_optional_str(payload.get("photo_path")),
        )
