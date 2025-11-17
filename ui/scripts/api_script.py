"""JavaScript fragment: api."""

from __future__ import annotations

from textwrap import dedent

from ..base import ScriptSection

API_SCRIPT = ScriptSection(
    name="api",
    code=dedent(
        """
async function loadInitialState() {
  if (!window.pywebview || !window.pywebview.api) return;
  try {
    const snapshot = await window.pywebview.api.get_initial_state();
    updateStateFromSnapshot(snapshot);
    renderAll();
  } catch (error) {
    console.error(error);
    showToast("加载初始数据失败", "error");
  }
}

function updateStateFromSnapshot(snapshot) {
  if (!snapshot) return;
  if (Array.isArray(snapshot.mentors)) {
    AppState.mentors = snapshot.mentors;
  }
  if (Array.isArray(snapshot.scoreboard)) {
    AppState.scoreboard = snapshot.scoreboard;
  }
  if (snapshot.scoring_rules) {
    AppState.scoringRules = snapshot.scoring_rules;
  }
  if (typeof snapshot.max_students_per_mentor === "number") {
    AppState.maxStudentsPerMentor = snapshot.max_students_per_mentor;
  }
  if (snapshot.exam) {
    AppState.exam = snapshot.exam;
  }
}

function mergeMentorIntoState(mentor) {
  if (!mentor) return;
  let replaced = false;
  AppState.mentors = AppState.mentors.map((item) => {
    if (item.id === mentor.id) {
      replaced = true;
      return mentor;
    }
    return item;
  });
  if (!replaced) {
    AppState.mentors.push(mentor);
  }
}

async function handleSelectStudent(mentorId, studentId) {
  if (!window.pywebview || !window.pywebview.api) return;
  try {
    const result = await window.pywebview.api.select_student(mentorId, studentId);
    if (!result.success) {
      showToast(result.error || "操作失败", "error");
      return;
    }
    if (result.mentors) {
      AppState.mentors = result.mentors;
    } else if (result.mentor) {
      mergeMentorIntoState(result.mentor);
    }
    if (result.scoreboard) {
      AppState.scoreboard = result.scoreboard;
    }
    const mentor = findMentor(mentorId);
    if (mentor && result.student) {
      setSelectedDetailFromStudent(mentor, result.student);
    }
    renderAll();
    renderSelectedStudentDetail();
    showToast("学生已加入评分", "success");
  } catch (error) {
    console.error(error);
    showToast("系统错误，请稍后再试", "error");
  }
}

function resetMentorFormUI(clearNotice = false) {
  if (!Dom.mentorForm) return;
  Dom.mentorForm.mode.value = "create";
  Dom.mentorForm.id.removeAttribute("readonly");
  Dom.mentorForm.reset();
  AppState.management.editingMentor = null;
  if (clearNotice) {
    showToast("", "info");
  }
}

async function submitMentorForm(form) {
  if (!window.pywebview || !window.pywebview.api) return;
  const formData = new FormData(form);
  const mode = formData.get("mode") || "create";
  const payload = {
    id: (formData.get("id") || "").toString().trim(),
    name: (formData.get("name") || "").toString().trim(),
    title: (formData.get("title") || "").toString().trim(),
    description: (formData.get("description") || "").toString().trim(),
  };
  if (!payload.id || !payload.name || !payload.title || !payload.description) {
    showToast("请完整填写导师信息", "error");
    return;
  }
  try {
    let result;
    if (mode === "edit") {
      result = await window.pywebview.api.update_mentor(payload.id, payload);
    } else {
      result = await window.pywebview.api.create_mentor(payload);
    }
    if (!result.success) {
      showToast(result.error || "操作失败", "error");
      return;
    }
    if (result.mentors) {
      AppState.mentors = result.mentors;
    } else if (result.mentor) {
      mergeMentorIntoState(result.mentor);
    }
    if (result.scoreboard) {
      AppState.scoreboard = result.scoreboard;
    }
    resetMentorFormUI(true);
    renderAll();
    showToast(mode === "edit" ? "导师信息已更新" : "导师已创建", "success");
  } catch (error) {
    console.error(error);
    showToast("系统错误，请稍后再试", "error");
  }
}

async function deleteMentor(mentorId) {
  if (!window.pywebview || !window.pywebview.api) return;
  try {
    const result = await window.pywebview.api.delete_mentor(mentorId);
    if (!result.success) {
      showToast(result.error || "操作失败", "error");
      return;
    }
    if (result.mentors) {
      AppState.mentors = result.mentors;
    }
    if (result.scoreboard) {
      AppState.scoreboard = result.scoreboard;
    }
    resetMentorFormUI(true);
    renderAll();
    showToast("导师已删除", "success");
  } catch (error) {
    console.error(error);
    showToast("系统错误，请稍后再试", "error");
  }
}

function collectStudentPayload(formData) {
  const get = (key, fallback = "") => (formData.get(key) || fallback).toString().trim();
  return {
    id: get("id"),
    mentor_id: get("mentor_id"),
    name: get("name"),
    political_status: get("political_status"),
    ethnicity: get("ethnicity"),
    grade_major: get("grade_major"),
    dorm: get("dorm"),
    hometown: get("hometown"),
    financial_status: get("financial_status"),
    scholarship: get("scholarship"),
    failed_courses: get("failed_courses"),
    psychological_record: get("psychological_record"),
    photo_path: get("photo_path"),
  };
}

function resetStudentFormUI(clearNotice = false) {
  if (!Dom.studentForm) return;
  Dom.studentForm.mode.value = "create";
  Dom.studentForm.id.removeAttribute("readonly");
  Dom.studentForm.reset();
  AppState.management.editingStudent = null;
  if (clearNotice) {
    showToast("", "info");
  }
}

async function submitStudentForm(form) {
  if (!window.pywebview || !window.pywebview.api) return;
  const formData = new FormData(form);
  const mode = formData.get("mode") || "create";
  const payload = collectStudentPayload(formData);
  if (!payload.id || !payload.name || !payload.mentor_id) {
    showToast("请填写学生 ID、姓名和导师", "error");
    return;
  }
  try {
    let result;
    if (mode === "edit") {
      result = await window.pywebview.api.update_student(payload.id, payload);
    } else {
      result = await window.pywebview.api.create_student(payload.mentor_id, payload);
    }
    if (!result.success) {
      showToast(result.error || "操作失败", "error");
      return;
    }
    if (result.mentors) {
      AppState.mentors = result.mentors;
    } else if (result.mentor) {
      mergeMentorIntoState(result.mentor);
    }
    if (result.scoreboard) {
      AppState.scoreboard = result.scoreboard;
    }
    resetStudentFormUI(true);
    renderAll();
    showToast(mode === "edit" ? "学生信息已更新" : "学生已创建", "success");
  } catch (error) {
    console.error(error);
    showToast("系统错误，请稍后再试", "error");
  }
}

async function deleteStudent(studentId) {
  if (!window.pywebview || !window.pywebview.api) return;
  try {
    const result = await window.pywebview.api.delete_student(studentId);
    if (!result.success) {
      showToast(result.error || "操作失败", "error");
      return;
    }
    if (result.mentors) {
      AppState.mentors = result.mentors;
    }
    if (result.scoreboard) {
      AppState.scoreboard = result.scoreboard;
    }
    resetStudentFormUI(true);
    renderAll();
    showToast("学生已删除", "success");
  } catch (error) {
    console.error(error);
    showToast("系统错误，请稍后再试", "error");
  }
}

async function handleJudgeDetail(mentorId, studentId, detailKey, verdict) {
  if (!window.pywebview || !window.pywebview.api) return;
  try {
    const result = await window.pywebview.api.judge_detail(mentorId, studentId, detailKey, verdict);
    if (!result.success) {
      showToast(result.error || "操作失败", "error");
      return;
    }
    if (result.mentor) {
      mergeMentorIntoState(result.mentor);
    }
    if (result.scoreboard) {
      AppState.scoreboard = result.scoreboard;
    }
    const mentor = findMentor(mentorId);
    if (mentor) {
      const student = (mentor.students || []).find((item) => item.id === studentId);
      if (student) {
        setSelectedDetailFromStudent(mentor, student, { retainIndex: true });
      }
    }
    renderAll();
    renderSelectedStudentDetail();
  } catch (error) {
    console.error(error);
    showToast("系统错误，请稍后再试", "error");
  }
}

function startEditMentor(mentorId) {
  const mentor = findMentor(mentorId);
  if (!mentor || !Dom.mentorForm) return;
  Dom.mentorForm.mode.value = "edit";
  Dom.mentorForm.id.value = mentor.id;
  Dom.mentorForm.id.setAttribute("readonly", "readonly");
  Dom.mentorForm.name.value = mentor.name || "";
  Dom.mentorForm.title.value = mentor.title || "";
  Dom.mentorForm.description.value = mentor.description || "";
  AppState.management.editingMentor = mentor.id;
  showToast("已载入导师信息", "info");
}

function cancelMentorEdit() {
  resetMentorFormUI(true);
}

function startEditStudent(studentId, mentorId) {
  if (!Dom.studentForm) return;
  const mentor = mentorId ? findMentor(mentorId) : null;
  let student = null;
  if (mentor) {
    student = (mentor.students || []).find((item) => item.id === studentId) || null;
  }
  if (!student) {
    const entry = mentorStudentsFlat().find(({ student }) => student.id === studentId);
    student = entry ? entry.student : null;
    if (entry && !mentorId) {
      mentorId = entry.mentor.id;
    }
  }
  if (!student) return;
  Dom.studentForm.mode.value = "edit";
  Dom.studentForm.id.value = student.id;
  Dom.studentForm.id.setAttribute("readonly", "readonly");
  Dom.studentForm.mentor_id.value = mentorId || student.mentor_id || "";
  Dom.studentForm.name.value = student.name || "";
  if (Dom.studentForm.photo_path) {
    Dom.studentForm.photo_path.value = student.photo_path || "";
  }
  Dom.studentForm.political_status.value = student.political_status || "";
  Dom.studentForm.ethnicity.value = student.ethnicity || "";
  Dom.studentForm.grade_major.value = student.grade_major || "";
  Dom.studentForm.dorm.value = student.dorm || "";
  Dom.studentForm.hometown.value = student.hometown || "";
  Dom.studentForm.financial_status.value = student.financial_status || "";
  Dom.studentForm.scholarship.value = student.scholarship || "";
  Dom.studentForm.failed_courses.value = student.failed_courses || "";
  Dom.studentForm.psychological_record.value = student.psychological_record || "";
  AppState.management.editingStudent = student.id;
  showToast("已载入学生信息", "info");
}

function cancelStudentEdit() {
  resetStudentFormUI(true);
}
        """
    ).strip(),
)

__all__ = ["API_SCRIPT"]
