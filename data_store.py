#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from __future__ import annotations

import json
import sqlite3
import uuid
from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime
import sys
from pathlib import Path
from typing import Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from models import Mentor, Student

DB_PATH = (BASE_DIR / "mentors.db").resolve()
_DB_INITIALIZED = False


@contextmanager
def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_database(seed: bool = True) -> None:
    """Create tables and optionally seed demo data.

    If the on-disk SQLite database is corrupted (common error: `database disk image is malformed`),
    the file is archived with a timestamp suffix and a fresh database is created automatically.
    """
    global _DB_INITIALIZED
    try:
        with _connect() as conn:
            _create_tables(conn)
            if seed and _is_empty(conn):
                _seed_sample_dataset(conn)
    except sqlite3.DatabaseError as exc:
        if not _attempt_recover_from_corruption(exc):
            raise
        with _connect() as conn:
            _create_tables(conn)
            if seed and _is_empty(conn):
                _seed_sample_dataset(conn)
    _DB_INITIALIZED = True


def get_database_path() -> Path:
    """Return the path of the SQLite database file."""
    return DB_PATH


def _ensure_initialized(seed: bool = False) -> None:
    global _DB_INITIALIZED
    if not _DB_INITIALIZED:
        init_database(seed=seed)
    elif seed:
        with _connect() as conn:
            if _is_empty(conn):
                _seed_sample_dataset(conn)


def list_mentors() -> List[Mentor]:
    """Fetch all mentors with their students attached."""
    _ensure_initialized()
    with _connect() as conn:
        return _fetch_mentors(conn)


def get_mentor(mentor_id: str) -> Optional[Mentor]:
    """Fetch a single mentor by id."""
    _ensure_initialized()
    with _connect() as conn:
        row = conn.execute(
            "SELECT id, name, title, description FROM mentors WHERE id = ?",
            (mentor_id,),
        ).fetchone()
        if row is None:
            return None
        student_rows = conn.execute(
            """
            SELECT id, mentor_id, name, avatar_color, political_status, ethnicity,
                   grade_major, dorm, hometown, financial_status, scholarship,
                   failed_courses, psychological_record, photo_path
            FROM students
            WHERE mentor_id = ?
            ORDER BY name
            """,
            (mentor_id,),
        ).fetchall()
    students = [_row_to_student(student_row) for student_row in student_rows]
    return Mentor(
        id=row["id"],
        name=row["name"],
        title=row["title"],
        description=row["description"],
        students=students,
    )


def create_mentor(mentor: Mentor) -> Mentor:
    """Insert a new mentor record."""
    _ensure_initialized()
    with _connect() as conn:
        conn.execute(
            "INSERT INTO mentors (id, name, title, description) VALUES (?, ?, ?, ?)",
            (mentor.id, mentor.name, mentor.title, mentor.description),
        )
    return get_mentor(mentor.id)


def update_mentor(mentor: Mentor) -> Optional[Mentor]:
    """Update an existing mentor record."""
    _ensure_initialized()
    with _connect() as conn:
        cursor = conn.execute(
            "UPDATE mentors SET name = ?, title = ?, description = ? WHERE id = ?",
            (mentor.name, mentor.title, mentor.description, mentor.id),
        )
        if cursor.rowcount == 0:
            return None
    return get_mentor(mentor.id)


def delete_mentor(mentor_id: str) -> bool:
    """Delete a mentor and cascade to their students."""
    _ensure_initialized()
    with _connect() as conn:
        cursor = conn.execute("DELETE FROM mentors WHERE id = ?", (mentor_id,))
        return cursor.rowcount > 0


def list_students(mentor_id: Optional[str] = None) -> List[Student]:
    """Return all students, optionally filtered by mentor."""
    _ensure_initialized()
    query = (
        """
        SELECT id, mentor_id, name, avatar_color, political_status, ethnicity,
               grade_major, dorm, hometown, financial_status, scholarship,
               failed_courses, psychological_record, photo_path
        FROM students
        """
    )
    params: tuple = ()
    if mentor_id:
        query += " WHERE mentor_id = ?"
        params = (mentor_id,)
    query += " ORDER BY mentor_id, name"
    with _connect() as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_student(row) for row in rows]


def get_student(student_id: str) -> Optional[Student]:
    """Fetch a single student by id."""
    _ensure_initialized()
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT id, mentor_id, name, avatar_color, political_status, ethnicity,
                   grade_major, dorm, hometown, financial_status, scholarship,
                   failed_courses, psychological_record, photo_path
            FROM students
            WHERE id = ?
            """,
            (student_id,),
        ).fetchone()
    if row is None:
        return None
    return _row_to_student(row)


def create_student(mentor_id: str, student: Student) -> Optional[Student]:
    """Insert a new student and return the stored record."""
    _ensure_initialized()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO students (
                id,
                mentor_id,
                name,
                avatar_color,
                political_status,
                ethnicity,
                grade_major,
                dorm,
                hometown,
                financial_status,
                scholarship,
                failed_courses,
                psychological_record,
                photo_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                student.id,
                mentor_id,
                student.name,
                student.avatar_color,
                student.political_status,
                student.ethnicity,
                student.grade_major,
                student.dorm,
                student.hometown,
                student.financial_status,
                student.scholarship,
                student.failed_courses,
                student.psychological_record,
                student.photo_path,
            ),
        )
    return get_student(student.id)


def update_student(student: Student, mentor_id: Optional[str] = None) -> Optional[Student]:
    """Update a student's details; optionally reassign to a different mentor."""
    _ensure_initialized()
    with _connect() as conn:
        cursor = conn.execute(
            """
            UPDATE students
            SET mentor_id = COALESCE(?, mentor_id),
                name = ?,
                avatar_color = ?,
                political_status = ?,
                ethnicity = ?,
                grade_major = ?,
                dorm = ?,
                hometown = ?,
                financial_status = ?,
                scholarship = ?,
                failed_courses = ?,
                psychological_record = ?,
                photo_path = ?
            WHERE id = ?
            """,
            (
                mentor_id,
                student.name,
                student.avatar_color,
                student.political_status,
                student.ethnicity,
                student.grade_major,
                student.dorm,
                student.hometown,
                student.financial_status,
                student.scholarship,
                student.failed_courses,
                student.psychological_record,
                student.photo_path,
                student.id,
            ),
        )
        if cursor.rowcount == 0:
            return None
    return get_student(student.id)


def delete_student(student_id: str) -> bool:
    """Remove a student record."""
    _ensure_initialized()
    with _connect() as conn:
        cursor = conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        return cursor.rowcount > 0


def start_exam_session(teacher_name: str, mode: str = "formal") -> str:
    """Create a new exam session and return its identifier."""
    _ensure_initialized()
    session_id = uuid.uuid4().hex
    started_at = datetime.utcnow().isoformat()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO exam_sessions (id, teacher_name, mode, started_at)
            VALUES (?, ?, ?, ?)
            """,
            (session_id, teacher_name, mode),
        )
    return session_id


def cancel_exam_session(session_id: str) -> None:
    """Remove an unfinished exam session and its answers."""
    _ensure_initialized()
    with _connect() as conn:
        conn.execute("DELETE FROM exam_answers WHERE session_id = ?", (session_id,))
        conn.execute("DELETE FROM exam_sessions WHERE id = ?", (session_id,))


def save_exam_answers(session_id: str, answers: List[Dict[str, object]]) -> None:
    """Persist exam answers for a session."""
    if not answers:
        return
    _ensure_initialized()
    with _connect() as conn:
        conn.executemany(
            """
            INSERT INTO exam_answers (
                session_id,
                mentor_id,
                student_id,
                selection_order,
                total_score,
                answers_json
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    session_id,
                    str(answer.get("mentor_id")),
                    str(answer.get("student_id")),
                    int(answer.get("selection_order") or 0),
                    int(answer.get("total_score") or 0),
                    json.dumps(answer.get("details", []), ensure_ascii=False),
                )
                for answer in answers
            ],
        )


def log_student_review(entry: Dict[str, object]) -> None:
    """Store a single mentor/student review outcome."""
    _ensure_initialized()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO student_reviews (
                mentor_id,
                mentor_name,
                student_id,
                student_name,
                total_score,
                notes,
                reviewed_at,
                details_json,
                session_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entry.get("mentor_id"),
                entry.get("mentor_name"),
                entry.get("student_id"),
                entry.get("student_name"),
                int(entry.get("total_score") or 0),
                entry.get("notes"),
                entry.get("reviewed_at"),
                json.dumps(entry.get("details") or [], ensure_ascii=False),
                entry.get("session_id"),
            ),
        )


def list_student_reviews(
    mentor_id: Optional[str] = None, limit: Optional[int] = None
) -> List[Dict[str, object]]:
    """Fetch recorded student reviews, optionally filtered by mentor."""
    _ensure_initialized()
    query = """
        SELECT id, mentor_id, mentor_name, student_id, student_name,
               total_score, notes, reviewed_at, details_json, session_id
        FROM student_reviews
    """
    params: List[object] = []
    if mentor_id:
        query += " WHERE mentor_id = ?"
        params.append(mentor_id)
    query += " ORDER BY reviewed_at DESC, id DESC"
    if limit:
        query += f" LIMIT {int(limit)}"
    with _connect() as conn:
        rows = conn.execute(query, params).fetchall()
    reviews: List[Dict[str, object]] = []
    for row in rows:
        reviews.append(
            {
                "id": row["id"],
                "mentor_id": row["mentor_id"],
                "mentor_name": row["mentor_name"],
                "student_id": row["student_id"],
                "student_name": row["student_name"],
                "total_score": row["total_score"],
                "notes": row["notes"],
                "reviewed_at": row["reviewed_at"],
                "details": json.loads(row["details_json"] or "[]"),
                "session_id": row["session_id"],
            }
        )
    return reviews


def delete_student_review(review_id: int) -> bool:
    """Delete a recorded student review."""
    _ensure_initialized()
    with _connect() as conn:
        cursor = conn.execute("DELETE FROM student_reviews WHERE id = ?", (int(review_id),))
        return cursor.rowcount > 0


def finalize_exam_session(session_id: str, total_score: int) -> None:
    """Mark an exam session as finished and store the aggregated score."""
    _ensure_initialized()
    finished_at = datetime.utcnow().isoformat()
    with _connect() as conn:
        conn.execute(
            """
            UPDATE exam_sessions
            SET total_score = ?, finished_at = ?
            WHERE id = ?
            """,
            (int(total_score), finished_at, session_id),
        )


def list_exam_sessions(limit: Optional[int] = None) -> List[Dict[str, object]]:
    """Return recent exam sessions for history display."""
    _ensure_initialized()
    query = """
        SELECT id, teacher_name, mode, started_at, finished_at, total_score
        FROM exam_sessions
        ORDER BY datetime(started_at) DESC
    """
    params: tuple[object, ...] = ()
    if limit is not None:
        query += " LIMIT ?"
        params = (limit,)
    with _connect() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def get_exam_answers(session_id: str) -> List[Dict[str, object]]:
    """Fetch stored answers for a given exam session."""
    _ensure_initialized()
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT mentor_id, student_id, selection_order, total_score, answers_json
            FROM exam_answers
            WHERE session_id = ?
            ORDER BY selection_order ASC
            """,
            (session_id,),
        ).fetchall()
    answers: List[Dict[str, object]] = []
    for row in rows:
        try:
            details = json.loads(row["answers_json"])
        except json.JSONDecodeError:
            details = []
        answers.append(
            {
                "mentor_id": row["mentor_id"],
                "student_id": row["student_id"],
                "selection_order": row["selection_order"],
                "total_score": row["total_score"],
                "details": details,
            }
        )
    return answers


def load_sample_mentors() -> List[Mentor]:
    """Compatibility helper used by the UI bootstrap."""
    _ensure_initialized(seed=True)
    return list_mentors()


def _create_tables(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS mentors (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS students (
            id TEXT PRIMARY KEY,
            mentor_id TEXT NOT NULL,
            name TEXT NOT NULL,
            avatar_color TEXT NOT NULL,
            political_status TEXT NOT NULL,
            ethnicity TEXT NOT NULL,
            grade_major TEXT NOT NULL,
            dorm TEXT NOT NULL,
            hometown TEXT NOT NULL,
            financial_status TEXT NOT NULL,
            scholarship TEXT NOT NULL,
            failed_courses TEXT NOT NULL,
            psychological_record TEXT NOT NULL,
            photo_path TEXT,
            FOREIGN KEY (mentor_id) REFERENCES mentors(id) ON DELETE CASCADE ON UPDATE CASCADE
        );

        CREATE TABLE IF NOT EXISTS exam_sessions (
            id TEXT PRIMARY KEY,
            teacher_name TEXT NOT NULL,
            mode TEXT NOT NULL,
            started_at TEXT NOT NULL,
            finished_at TEXT,
            total_score INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS exam_answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            mentor_id TEXT NOT NULL,
            student_id TEXT NOT NULL,
            selection_order INTEGER,
            total_score INTEGER,
            answers_json TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES exam_sessions(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS student_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mentor_id TEXT NOT NULL,
            mentor_name TEXT NOT NULL,
            student_id TEXT NOT NULL,
            student_name TEXT NOT NULL,
            total_score INTEGER NOT NULL,
            notes TEXT,
            reviewed_at TEXT NOT NULL,
            details_json TEXT NOT NULL,
            session_id TEXT,
            FOREIGN KEY (mentor_id) REFERENCES mentors(id) ON DELETE CASCADE,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (session_id) REFERENCES exam_sessions(id) ON DELETE SET NULL
        );
        """
    )


def _is_empty(conn: sqlite3.Connection) -> bool:
    cursor = conn.execute("SELECT COUNT(*) FROM mentors")
    count = cursor.fetchone()[0]
    return int(count) == 0


def _seed_sample_dataset(conn: sqlite3.Connection) -> None:
    for mentor in _default_dataset():
        conn.execute(
            "INSERT INTO mentors (id, name, title, description) VALUES (?, ?, ?, ?)",
            (mentor.id, mentor.name, mentor.title, mentor.description),
        )
        for student in mentor.students:
            conn.execute(
                """
                INSERT INTO students (
                    id,
                    mentor_id,
                    name,
                    avatar_color,
                    political_status,
                    ethnicity,
                    grade_major,
                    dorm,
                    hometown,
                    financial_status,
                    scholarship,
                    failed_courses,
                    psychological_record,
                    photo_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    student.id,
                    mentor.id,
                    student.name,
                    student.avatar_color,
                    student.political_status,
                    student.ethnicity,
                    student.grade_major,
                    student.dorm,
                    student.hometown,
                    student.financial_status,
                    student.scholarship,
                    student.failed_courses,
                    student.psychological_record,
                    student.photo_path,
                ),
            )


def _fetch_mentors(conn: sqlite3.Connection) -> List[Mentor]:
    mentor_rows = conn.execute(
        "SELECT id, name, title, description FROM mentors ORDER BY name"
    ).fetchall()
    if not mentor_rows:
        return []
    student_rows = conn.execute(
        """
        SELECT id, mentor_id, name, avatar_color, political_status, ethnicity,
               grade_major, dorm, hometown, financial_status, scholarship,
               failed_courses, psychological_record, photo_path
        FROM students
        ORDER BY mentor_id, name
        """
    ).fetchall()
    students_by_mentor: Dict[str, List[Student]] = defaultdict(list)
    for student_row in student_rows:
        students_by_mentor[student_row["mentor_id"]].append(_row_to_student(student_row))
    mentors: List[Mentor] = []
    for mentor_row in mentor_rows:
        mentors.append(
            Mentor(
                id=mentor_row["id"],
                name=mentor_row["name"],
                title=mentor_row["title"],
                description=mentor_row["description"],
                students=students_by_mentor.get(mentor_row["id"], []),
            )
        )
    return mentors


def _row_to_student(row: sqlite3.Row) -> Student:
    return Student(
        id=row["id"],
        name=row["name"],
        political_status=row["political_status"],
        ethnicity=row["ethnicity"],
        grade_major=row["grade_major"],
        dorm=row["dorm"],
        hometown=row["hometown"],
        financial_status=row["financial_status"],
        scholarship=row["scholarship"],
        failed_courses=row["failed_courses"],
        psychological_record=row["psychological_record"],
        avatar_color=row["avatar_color"],
        photo_path=row["photo_path"],
    )


def _s(
    student_id: str,
    name: str,
    color: str,
    political_status: str,
    ethnicity: str,
    grade_major: str,
    dorm: str,
    hometown: str,
    financial_status: str,
    scholarship: str,
    failed_courses: str,
    psychological_record: str,
    photo_path: Optional[str] = None,
) -> Student:
    return Student(
        id=student_id,
        name=name,
        avatar_color=color,
        political_status=political_status,
        ethnicity=ethnicity,
        grade_major=grade_major,
        dorm=dorm,
        hometown=hometown,
        financial_status=financial_status,
        scholarship=scholarship,
        failed_courses=failed_courses,
        psychological_record=psychological_record,
        photo_path=photo_path,
    )


def _default_dataset() -> List[Mentor]:
    return [
        Mentor(
            id="mentor_ai",
            name="陈明",
            title="人工智能学院副教授",
            description="长期研究机器学习与教育结合的实践问题。",
            students=[
                _s(
                    "ai_s1",
                    "李青",
                    "#2f80ed",
                    "共青团员",
                    "汉族",
                    "2022级人工智能",
                    "东苑 3-512",
                    "江苏南京",
                    "城市工薪家庭，勤工助学",
                    "国家励志奖学金",
                    "无挂科记录",
                    "心理辅导档案良好",
                ),
                _s(
                    "ai_s2",
                    "赵航",
                    "#27ae60",
                    "中共党员",
                    "汉族",
                    "2021级数据科学",
                    "研学楼 1-305",
                    "安徽合肥",
                    "单亲家庭，享受生活补贴",
                    "省优秀学生奖",
                    "一次补考通过",
                    "持续跟进心理健康档案",
                ),
                _s(
                    "ai_s3",
                    "孙悦",
                    "#eb5757",
                    "共青团员",
                    "回族",
                    "2023级智能科学",
                    "南苑 5-218",
                    "宁夏银川",
                    "民族地区专项计划，助学贷款",
                    "校级三好学生",
                    "无挂科记录",
                    "心理测评稳定",
                ),
            ],
        ),
        Mentor(
            id="mentor_finance",
            name="张慧",
            title="金融学院教授",
            description="关注普惠金融与学生就业指导，带领多支实践团队。",
            students=[
                _s(
                    "fin_s1",
                    "周敏",
                    "#f2c94c",
                    "中共党员",
                    "汉族",
                    "2021级金融学",
                    "知行楼 2-406",
                    "浙江温州",
                    "家族小微企业，积极创业",
                    "国家奖学金",
                    "无挂科记录",
                    "心理健康跟踪档案",
                ),
                _s(
                    "fin_s2",
                    "林可",
                    "#9b51e0",
                    "共青团员",
                    "壮族",
                    "2022级国际经济",
                    "博学楼 4-110",
                    "广西南宁",
                    "少数民族专项资助",
                    "学院一等奖学金",
                    "无挂科记录",
                    "心理访谈记录良好",
                ),
                _s(
                    "fin_s3",
                    "郭宁",
                    "#56ccf2",
                    "中共预备党员",
                    "汉族",
                    "2020级财务管理",
                    "西苑 6-508",
                    "河南郑州",
                    "城市工薪家庭，实习收入稳定",
                    "优秀学生干部",
                    "曾有一次挂科，已通过重修",
                    "心理咨询稳态跟进",
                ),
            ],
        ),
        Mentor(
            id="mentor_literature",
            name="王蕾",
            title="人文学院副教授",
            description="擅长学生人文素养培养与科创竞赛指导。",
            students=[
                _s(
                    "lit_s1",
                    "徐然",
                    "#ff8a65",
                    "共青团员",
                    "汉族",
                    "2022级汉语言文学",
                    "文渊楼 3-215",
                    "湖北武汉",
                    "城市新市民，父母个体经营",
                    "校级二等奖学金",
                    "无挂科记录",
                    "心理辅导记录正常",
                ),
                _s(
                    "lit_s2",
                    "马佳",
                    "#c4e0e5",
                    "中共党员",
                    "蒙古族",
                    "2021级新闻传播",
                    "朝阳楼 1-118",
                    "内蒙古通辽",
                    "民族地区专项补助",
                    "国家励志奖学金",
                    "无挂科记录",
                    "心理测评优秀",
                ),
                _s(
                    "lit_s3",
                    "何璐",
                    "#ffbe76",
                    "共青团员",
                    "汉族",
                    "2023级历史学",
                    "致知楼 5-309",
                    "四川成都",
                    "单亲家庭，享受助学金",
                    "学院创新实践奖",
                    "无挂科记录",
                    "心理健康定期访谈",
                ),
            ],
        ),
    ]


def _attempt_recover_from_corruption(error: sqlite3.DatabaseError) -> bool:
    """Detect malformed database errors, archive the corrupt file, and return True when handled."""
    message = str(error).lower()
    if "malformed" not in message:
        return False
    backup_path = _archive_corrupt_database()
    if backup_path is not None:
        print(f"[data_store] Corrupted mentors.db detected; moved to {backup_path} and regenerating…")
    else:
        print("[data_store] Corrupted mentors.db detected; regenerating fresh database…")
    return True


def _archive_corrupt_database() -> Optional[Path]:
    """Rename the corrupt database to a timestamped backup and return the new path."""
    if not DB_PATH.exists():
        return None
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    backup_name = f"{DB_PATH.stem}-corrupt-{timestamp}{DB_PATH.suffix}"
    backup_path = DB_PATH.with_name(backup_name)
    try:
        DB_PATH.replace(backup_path)
        return backup_path
    except OSError:
        try:
            DB_PATH.unlink()
        except OSError:
            pass
        return None
