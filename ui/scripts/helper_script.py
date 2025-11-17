"""JavaScript fragment: helpers."""

from __future__ import annotations

from textwrap import dedent

from ..base import ScriptSection


HELPER_SCRIPT = ScriptSection(
    name="helpers",
    code=dedent(
        """
function showToast(message, type = "info") {
  if (!Dom.toast || !message) return;
  Dom.toast.textContent = message;
  Dom.toast.className = `toast show ${type}`;
  clearTimeout(Dom.toast._timer);
  Dom.toast._timer = setTimeout(() => Dom.toast.classList.remove("show"), 2600);
}

function setView(viewName) {
  AppState.activeView = viewName;
  Object.entries(Dom.views).forEach(([name, el]) => {
    if (!el) return;
    el.classList.toggle("active", name === viewName);
  });
}

function findMentor(mentorId) {
  return AppState.mentors.find((mentor) => mentor.id === mentorId) || null;
}

function mentorStudentsFlat() {
  const result = [];
  for (let i = 0; i < AppState.mentors.length; i += 1) {
    const mentor = AppState.mentors[i];
    const students = mentor.students || [];
    for (let j = 0; j < students.length; j += 1) {
      result.push({ mentor, student: students[j] });
    }
  }
  return result;
}

function renderScoreboardRows(data, target) {
  if (!target) return;
  if (!data || !data.length) {
    target.innerHTML =
      '<tr><td colspan="6" style="text-align:center; color:var(--text-muted);">暂无数据</td></tr>';
    return;
  }
  target.innerHTML = data
    .map(
      (item, index) => `
        <tr>
          <td>${index + 1}</td>
          <td>${item.mentor_name || "-"}</td>
          <td>${item.mentor_title || "-"}</td>
          <td>${item.selected_count || 0}/${AppState.maxStudentsPerMentor}</td>
          <td>${item.total_score || 0} 分</td>
          <td>${item.completed ? "已完成" : "待完成"}</td>
        </tr>
      `
    )
    .join("");
}

function syncMentorOptions() {
  const mentorOptions = AppState.mentors.map(
    (mentor) => `<option value="${mentor.id}">${mentor.name}</option>`
  );

  if (Dom.studentMentorSelect) {
    const current = Dom.studentMentorSelect.value;
    Dom.studentMentorSelect.innerHTML = ['<option value="">请选择导师</option>']
      .concat(mentorOptions)
      .join("");
    if (current) Dom.studentMentorSelect.value = current;
  }

  if (Dom.studentFilter) {
    const current = Dom.studentFilter.value;
    Dom.studentFilter.innerHTML = ['<option value="">全部导师</option>']
      .concat(mentorOptions)
      .join("");
    if (current) Dom.studentFilter.value = current;
  }
}

function escapeHtml(value) {
  if (value === undefined || value === null) return "";
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function normaliseDetailValue(value) {
  if (value === undefined || value === null) return "暂无信息";
  if (typeof value === "string") {
    const trimmed = value.trim();
    return trimmed || "暂无信息";
  }
  return String(value);
}

function buildDetailSlidesFromStudent(student) {
  if (Array.isArray(student.details) && student.details.length) {
    return student.details.map((detail, index) => {
      const normalizedValue = normaliseDetailValue(detail.value);
      const verdictFlag =
        detail.verdict === "correct" ? true : detail.verdict === "incorrect" ? false : null;
      return {
        key: detail.key || `detail_${index}`,
        apiKey: detail.key || null,
        label: detail.label || `信息 ${index + 1}`,
        value: normalizedValue,
        judgeable: Boolean(detail.key),
        verdict: verdictFlag,
        revealed: Boolean(detail.revealed) || verdictFlag !== null,
        points: typeof detail.points === "number" ? detail.points : null,
      };
    });
  }

  const fallbackFields = [
    { key: "political_status", label: "政治面貌" },
    { key: "ethnicity", label: "民族" },
    { key: "grade_major", label: "年级/专业" },
    { key: "dorm", label: "宿舍" },
    { key: "hometown", label: "生源地" },
    { key: "financial_status", label: "家庭经济情况" },
    { key: "scholarship", label: "奖助情况" },
    { key: "failed_courses", label: "挂科情况" },
    { key: "psychological_record", label: "心理档案情况" },
  ];

  return fallbackFields
    .map((field, index) => {
      const value = normaliseDetailValue(student[field.key]);
      if (value === "暂无信息") {
        return null;
      }
      return {
        key: `fallback_${field.key}_${index}`,
        apiKey: null,
        label: field.label,
        value,
        judgeable: false,
        verdict: null,
        revealed: false,
        points: null,
      };
    })
    .filter(Boolean);
}

function setSelectedDetailFromStudent(mentor, student, options = {}) {
  if (!student) {
    AppState.selectedStudentDetail = null;
    return;
  }
  const mentorId = typeof mentor === "string" ? mentor : mentor ? mentor.id : null;
  const mentorName =
    typeof mentor === "string"
      ? ""
      : mentor && mentor.name
        ? mentor.name
        : "";
  const cacheKey = mentorId || "__unknown__";
  const cacheEntry = AppState.selectedDetailCache[cacheKey] || { students: {}, order: [], current: null };
  if (!Array.isArray(cacheEntry.order)) {
    cacheEntry.order = [];
  }
  if (cacheEntry.order.indexOf(student.id) === -1) {
    cacheEntry.order.push(student.id);
  }
  const cachedDetail = cacheEntry.students[student.id];
  const previousDetail =
    options.retainIndex && cachedDetail
      ? cachedDetail
      : AppState.selectedStudentDetail &&
          AppState.selectedStudentDetail.studentId === student.id &&
          AppState.selectedStudentDetail.mentorId === mentorId
        ? AppState.selectedStudentDetail
        : null;
  const previousIndex = previousDetail ? previousDetail.index || 0 : 0;
  const previousSlides = previousDetail ? previousDetail.slides : [];

  const slides = buildDetailSlidesFromStudent(student).map((slide) => {
    const snapshot = previousSlides.find((item) => item.key === slide.key);
    if (snapshot) {
      const verdict = slide.judgeable ? slide.verdict : snapshot.verdict;
      slide.verdict = verdict;
      slide.revealed = snapshot.revealed || Boolean(verdict);
    }
    return slide;
  });

  const totalPages = Math.max(1, Math.ceil(Math.max(slides.length, 1) / DETAIL_CARDS_PER_PAGE));

  const detailState = {
    mentorId,
    mentorName,
    studentId: student.id,
    name: student.name || "",
    photo: student.avatar || "",
    totalPoints: student.total_points || 0,
    slides,
    index: Math.min(previousIndex, totalPages - 1),
    totalPages,
  };
  AppState.selectedStudentDetail = detailState;
  cacheEntry.students[student.id] = cloneDetail(detailState);
  cacheEntry.current = student.id;
  AppState.selectedDetailCache[cacheKey] = cacheEntry;
}


function cloneDetail(detail) {
  if (!detail) return null;
  return {
    mentorId: detail.mentorId,
    mentorName: detail.mentorName,
    studentId: detail.studentId,
    name: detail.name,
    photo: detail.photo,
    totalPoints: detail.totalPoints,
    index: detail.index || 0,
    totalPages: detail.totalPages || 1,
    slides: (detail.slides || []).map((slide) => ({
      key: slide.key,
      apiKey: slide.apiKey || null,
      label: slide.label,
      value: slide.value,
      judgeable: Boolean(slide.judgeable),
      verdict: slide.verdict,
      revealed: Boolean(slide.revealed),
      points: slide.points,
    })),
  };
}
function syncSelectedDetailFromState() {
  const detail = AppState.selectedStudentDetail;
  if (!detail) return;
  const mentor = findMentor(detail.mentorId);
  if (!mentor) {
    AppState.selectedStudentDetail = null;
    return;
  }
  const student = (mentor.students || []).find((item) => item.id === detail.studentId);
  if (!student) {
    AppState.selectedStudentDetail = null;
    return;
  }
  setSelectedDetailFromStudent(mentor, student, { retainIndex: true });
}
        """
    ).strip(),
)

__all__ = ["HELPER_SCRIPT"]
