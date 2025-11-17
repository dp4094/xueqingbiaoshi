"""JavaScript fragment: render."""

from __future__ import annotations

from textwrap import dedent

from ..base import ScriptSection


RENDER_SCRIPT = ScriptSection(
    name="render",
    code=dedent(
        """
function getStudentsForMentor(mentor) {
  return mentor ? mentor.students || [] : [];
}

function getEligibleStudents(mentor) {
  if (!mentor) return [];
  const all = getStudentsForMentor(mentor);
  if (!Array.isArray(all) || !all.length) return [];
  const selectedIds = new Set(mentorSelectedStudentIds(mentor));
  return all.filter((student) => !selectedIds.has(String(student.id)));
}

function ensureCarouselState() {
  if (!AppState.mentors.length) {
    AppState.carousel.mentorId = null;
    AppState.carousel.index = 0;
    stopCarouselAuto();
    return;
  }
  if (!AppState.carousel.mentorId || !findMentor(AppState.carousel.mentorId)) {
    AppState.carousel.mentorId = AppState.mentors[0].id;
    AppState.carousel.index = 0;
  }
  const mentor = findMentor(AppState.carousel.mentorId);
  const students = getEligibleStudents(mentor);
  if (!students.length) {
    AppState.carousel.index = 0;
    stopCarouselAuto();
  } else if (AppState.carousel.index >= students.length) {
    AppState.carousel.index = 0;
  }
}

function ensureStudentFilterState() {
  if (!AppState.mentors.length) {
    AppState.studentFilterMentorId = "all";
    return;
  }
  if (
    AppState.studentFilterMentorId !== "all" &&
    !findMentor(AppState.studentFilterMentorId)
  ) {
    AppState.studentFilterMentorId = "all";
  }
}

function setSelectionStage(stage) {
  const nextStage = stage === "scoring" ? "scoring" : "mentor";
  if (AppState.selectionStage === nextStage) return;
  AppState.selectionStage = nextStage;
  renderSelectionStage();
}

function renderSelectionStage() {
  if (!Dom.selectionStageMentor || !Dom.selectionStageScoring) return;
  const stage = AppState.selectionStage === "scoring" ? "scoring" : "mentor";
  AppState.selectionStage = stage;
  const mentorActive = stage === "mentor";
  const scoringActive = !mentorActive;

  const mentorStage = Dom.selectionStageMentor;
  const scoringStage = Dom.selectionStageScoring;

  mentorStage.classList.toggle("active", mentorActive);
  scoringStage.classList.toggle("active", scoringActive);

  if (mentorActive) {
    mentorStage.removeAttribute("hidden");
    mentorStage.setAttribute("aria-hidden", "false");
    scoringStage.setAttribute("hidden", "hidden");
    scoringStage.setAttribute("aria-hidden", "true");
    AppState.studentFilterMentorId = "all";
    if (Dom.selectionFilter) {
      Dom.selectionFilter.value = "all";
    }
    stopCarouselAuto();
    AppState.carousel.mentorId = null;
  } else {
    scoringStage.removeAttribute("hidden");
    scoringStage.setAttribute("aria-hidden", "false");
    mentorStage.setAttribute("hidden", "hidden");
    mentorStage.setAttribute("aria-hidden", "true");
    syncHistoryFromCache(AppState.carousel.mentorId);
    const historyView = ensureHistoryViewState();
    if (AppState.carousel.mentorId) {
      historyView.mentorId = AppState.carousel.mentorId;
    }
    historyView.page = 0;
  }
  renderSelectedDetailHistory();
}

function currentCarouselMentor() {
  return findMentor(AppState.carousel.mentorId);
}

function currentCarouselStudents() {
  return getEligibleStudents(currentCarouselMentor());
}

function currentCarouselStudent() {
  const students = currentCarouselStudents();
  return students.length
    ? students[Math.max(0, Math.min(AppState.carousel.index, students.length - 1))]
    : null;
}

function setCarouselMentor(mentorId) {
  const sameMentor = AppState.carousel.mentorId === mentorId;
  if (sameMentor && AppState.selectionStage === "scoring") {
    return;
  }
  stopCarouselAuto();
  AppState.carousel.mentorId = mentorId || null;
  AppState.carousel.index = 0;
  ensureCarouselState();
  setSelectionStage("scoring");
  syncHistoryFromCache(AppState.carousel.mentorId);
  const historyView = ensureHistoryViewState();
  if (mentorId) {
    historyView.mentorId = mentorId;
  }
  historyView.page = 0;
  AppState.studentFilterMentorId = mentorId || "all";
  if (Dom.selectionFilter) {
    Dom.selectionFilter.value = AppState.studentFilterMentorId;
  }
  renderAll();
}

function moveCarousel(step) {
  if (AppState.carousel.playing) return;
  const students = currentCarouselStudents();
  if (!students.length) {
    AppState.carousel.index = 0;
    showToast("当前导师已无可抽取的学生", "info");
    renderCarousel();
    return;
  }
  const length = students.length;
  AppState.carousel.index = (AppState.carousel.index + step + length) % length;
  renderCarousel();
}

function startCarouselAuto() {
  ensureCarouselState();
  const mentor = currentCarouselMentor();
  const students = currentCarouselStudents();
  if (!mentor || !students.length) {
    showToast("暂无学生可供抽选，请先完善数据", "info");
    return;
  }
  if (AppState.carousel.playing) return;
  AppState.carousel.playing = true;
  if (carouselTimerId !== null) {
    clearInterval(carouselTimerId);
  }
  AppState.carousel.index = Math.floor(Math.random() * students.length);
  renderCarousel();
  carouselTimerId = window.setInterval(() => {
    const currentStudents = currentCarouselStudents();
    if (!currentStudents.length) {
      stopCarouselAuto();
      renderCarousel();
      return;
    }
    const randomIndex = Math.floor(Math.random() * currentStudents.length);
    AppState.carousel.index = randomIndex;
    renderCarousel();
  }, CAROUSEL_FLASH_INTERVAL);
}

function stopCarouselAuto() {
  if (carouselTimerId !== null) {
    clearInterval(carouselTimerId);
    carouselTimerId = null;
  }
  AppState.carousel.playing = false;
}

function selectCurrentStudent() {
  const mentor = currentCarouselMentor();
  const student = currentCarouselStudent();
  if (!mentor || !student) return;

  setSelectedDetailFromStudent(mentor, student);
  renderSelectedStudentDetail();
  const historyView = ensureHistoryViewState();
  if (mentor && mentor.id) {
    historyView.mentorId = mentor.id;
  }
  historyView.page = 0;

  const selectedIds = mentorSelectedStudentIds(mentor);
  if (selectedIds.indexOf(String(student.id)) !== -1) {
    showToast("该学生已在当前导师名单中", "info");
    stopCarouselAuto();
    renderCarousel();
    return;
  }

  stopCarouselAuto();
  renderCarousel();
  handleSelectStudent(mentor.id, student.id);
}

function renderScoreboard() {
  renderScoreboardRows(AppState.scoreboard, Dom.scoreboardBody);
  renderScoreboardRows(AppState.scoreboard, Dom.finalScoreboard);
}

function mentorSelectedStudentIds(mentor) {
  if (!mentor) return [];
  if (Array.isArray(mentor.selected_student_ids)) {
    return mentor.selected_student_ids.map((id) => String(id));
  }
  if (Array.isArray(mentor.selected_students)) {
    return mentor.selected_students.map((student) => String(student.id));
  }
  return [];
}

function ensureHistoryViewState() {
  if (!AppState.historyView || typeof AppState.historyView !== "object") {
    AppState.historyView = { mentorId: null, page: 0 };
  }
  if (typeof AppState.historyView.page !== "number") {
    AppState.historyView.page = 0;
  }
  return AppState.historyView;
}

function historyMentorIds() {
  const cache = AppState.selectedDetailCache || {};
  const result = [];
  const seen = new Set();

  const hasEntries = (key) => {
    if (!key || key === "__unknown__") return false;
    const entry = cache[key];
    if (!entry || typeof entry !== "object") return false;
    const students = entry.students || {};
    return Object.keys(students).some((studentId) => Boolean(students[studentId]));
  };

  (AppState.mentors || []).forEach((mentor) => {
    if (!mentor || seen.has(mentor.id)) return;
    if (hasEntries(mentor.id)) {
      result.push(mentor.id);
      seen.add(mentor.id);
    }
  });

  Object.keys(cache).forEach((key) => {
    if (seen.has(key)) return;
    if (hasEntries(key)) {
      result.push(key);
      seen.add(key);
    }
  });

  return result;
}

function getHistoryForMentor(mentorId) {
  if (!mentorId) return [];
  const key = mentorId || "__unknown__";
  const entry = AppState.selectedDetailCache[key];
  if (!entry) return [];
  return buildHistoryFromCache(entry, mentorId);
}

function setHistoryMentorView(mentorId) {
  const view = ensureHistoryViewState();
  const ids = historyMentorIds();
  if (!ids.length) {
    view.mentorId = null;
    view.page = 0;
    AppState.selectedStudentDetail = null;
    renderSelectedStudentDetail();
    return;
  }
  const resolvedId =
    mentorId && ids.indexOf(mentorId) !== -1
      ? mentorId
      : ids.indexOf(view.mentorId) !== -1
        ? view.mentorId
        : ids[0];
  if (view.mentorId !== resolvedId) {
    view.mentorId = resolvedId;
    view.page = 0;
  }
  if (resolvedId) {
    const key = resolvedId || "__unknown__";
    const entry = AppState.selectedDetailCache[key];
    if (entry && entry.students) {
      let targetId = entry.current;
      const order =
        Array.isArray(entry.order) && entry.order.length ? entry.order : Object.keys(entry.students);
      if (!targetId || !entry.students[targetId]) {
        targetId = order.length ? order[order.length - 1] : null;
      }
      if (targetId && entry.students[targetId]) {
        AppState.selectedStudentDetail = cloneDetailState(entry.students[targetId]);
        entry.current = targetId;
        AppState.selectedDetailCache[key] = entry;
      }
    }
  }
  if (resolvedId && AppState.carousel.mentorId !== resolvedId) {
    AppState.carousel.mentorId = resolvedId;
    ensureCarouselState();
    renderScoringOverview();
    renderCarousel();
  }
  renderSelectedStudentDetail();
}

function mentorSelectionStats(mentor) {
  const selectedIds = mentorSelectedStudentIds(mentor);
  const selectedCount = selectedIds.length;
  const totalSlots = AppState.maxStudentsPerMentor
    ? AppState.maxStudentsPerMentor
    : mentor.remaining_slots != null
      ? selectedCount + mentor.remaining_slots
      : selectedCount;

  let label = "未开始";
  let className = "";
  if (mentor.completed || (totalSlots && selectedCount >= totalSlots)) {
    label = "已完成";
    className = "success";
  } else if (selectedCount > 0) {
    label = "进行中";
    className = "progress";
  }

  return {
    label,
    className,
    selectedCount,
    totalSlots: totalSlots || selectedCount,
  };
}

function cloneDetailState(detail) {
  return detail ? JSON.parse(JSON.stringify(detail)) : null;
}

function anonymizeStudentLabel(detail, studentId, index) {
  if (detail && detail.anonymizedLabel) {
    return detail.anonymizedLabel;
  }
  const source = studentId !== undefined && studentId !== null ? String(studentId) : "";
  const digits = source.replace(/\\D+/g, "");
  const suffix = digits.slice(-4) || source.slice(-3) || String(index + 1).padStart(3, "0");
  const label = `Candidate-${suffix}`;
  if (detail) {
    detail.anonymizedLabel = label;
  }
  return label;
}

function buildHistoryFromCache(entry, mentorId) {
  if (!entry) return [];
  const students = entry.students || {};
  const orderList =
    Array.isArray(entry.order) && entry.order.length ? entry.order.slice() : Object.keys(students);
  const seen = new Set();
  return orderList
    .filter((studentId) => {
      if (!students[studentId]) return false;
      if (seen.has(studentId)) return false;
      seen.add(studentId);
      return true;
    })
    .map((studentId, index) => {
      const detail = students[studentId];
      const alias = anonymizeStudentLabel(detail, studentId, index);
      return { mentorId, studentId, displayName: alias };
    });
}

function syncHistoryFromCache(mentorId) {
  const key = mentorId || "__unknown__";
  const view = ensureHistoryViewState();
  if (!view.mentorId && mentorId) {
    view.mentorId = mentorId;
  }
  const entry = AppState.selectedDetailCache[key];
  if (!entry) {
    AppState.selectedStudentHistory = [];
    return;
  }
  if (!Array.isArray(entry.order)) {
    entry.order = Object.keys(entry.students || {});
  }
  if (!entry.students) {
    entry.students = {};
  }
  AppState.selectedStudentHistory = buildHistoryFromCache(entry, mentorId);
  entry.order = AppState.selectedStudentHistory.map((item) => item.studentId);
  if (!AppState.selectedStudentHistory.length) {
    entry.current = null;
    AppState.selectedStudentDetail = null;
    AppState.selectedDetailCache[key] = entry;
    return;
  }
  const fallbackId =
    AppState.selectedStudentHistory[AppState.selectedStudentHistory.length - 1].studentId;
  let currentId = entry.current;
  if (!currentId || !entry.students[currentId]) {
    currentId = fallbackId;
  }
  if (currentId && entry.students[currentId]) {
    if (
      !AppState.selectedStudentDetail ||
      AppState.selectedStudentDetail.studentId !== currentId
    ) {
      AppState.selectedStudentDetail = cloneDetailState(entry.students[currentId]);
    }
    entry.current = currentId;
  } else {
    entry.current = null;
    AppState.selectedStudentDetail = null;
  }
  AppState.selectedDetailCache[key] = entry;
}


function renderSelectedDetailHistory() {
  if (!Dom.selectedDetailHistory) return;
  if (AppState.selectionStage !== "scoring") {
    Dom.selectedDetailHistory.innerHTML = "";
    return;
  }

  const view = ensureHistoryViewState();
  const mentorIds = historyMentorIds();
  const mentors = mentorIds
    .map((id) => findMentor(id) || { id, name: `导师${id}` })
    .filter((mentor) => Boolean(mentor));

  const currentMentorFromDetail =
    (AppState.selectedStudentDetail && AppState.selectedStudentDetail.mentorId) ||
    AppState.carousel.mentorId ||
    null;

  let activeMentorId = view.mentorId;
  if (currentMentorFromDetail && mentorIds.indexOf(currentMentorFromDetail) !== -1) {
    if (!activeMentorId || activeMentorId === currentMentorFromDetail) {
      activeMentorId = currentMentorFromDetail;
    }
  }
  if (!activeMentorId || mentorIds.indexOf(activeMentorId) === -1) {
    activeMentorId = mentors.length ? mentors[0].id : null;
  }
  view.mentorId = activeMentorId || null;

  if (!activeMentorId) {
    Dom.selectedDetailHistory.innerHTML =
      '<span class="selected-detail__history-empty">暂无历史记录</span>';
    return;
  }

  const history = getHistoryForMentor(activeMentorId);
  if (!history.length) {
    Dom.selectedDetailHistory.innerHTML =
      '<span class="selected-detail__history-empty">暂无历史记录</span>';
    return;
  }

  const navHtml = mentors.length > 1
    ? `<div class="selected-detail__history-tabs">${mentors
        .map((mentor) => {
          const isActive = mentor.id === activeMentorId;
          const tabClass = isActive ? "btn btn-primary history-tab" : "btn btn-secondary history-tab";
          return `<button type="button" class="${tabClass}" data-action="history-mentor-tab" data-mentor-id="${mentor.id}">${escapeHtml(
            mentor.name || "导师"
          )}</button>`;
        })
        .join("")}</div>`
    : "";

  const currentId = AppState.selectedStudentDetail
    ? AppState.selectedStudentDetail.studentId
    : null;

  const buttonsHtml = history
    .map((item) => {
      const activeClass = item.studentId === currentId ? "active" : "";
      return `<button type="button" class="${activeClass}" data-action="select-history-student" data-mentor-id="${
        item.mentorId || ""
      }" data-student-id="${item.studentId}">${escapeHtml(
        item.displayName || "Student"
      )}</button>`;
    })
    .join("");

  const listHtml = buttonsHtml || '<span class="selected-detail__history-empty">暂无候选学生</span>';

  Dom.selectedDetailHistory.innerHTML = (
    `${navHtml}
    <div class="selected-detail__history-buttons">
      ${listHtml}
    </div>`
  ).trim();
}

function showHistoryStudent(mentorId, studentId) {
  const key = mentorId || "__unknown__";
  const entry = AppState.selectedDetailCache[key];
  if (!entry || !entry.students || !entry.students[studentId]) return;
  entry.current = studentId;
  AppState.selectedDetailCache[key] = entry;
  const historyView = ensureHistoryViewState();
  if (mentorId) {
    historyView.mentorId = mentorId;
  }
  historyView.page = 0;
  AppState.carousel.mentorId = mentorId || AppState.carousel.mentorId;
  AppState.selectionStage = "scoring";
  AppState.selectedStudentDetail = cloneDetailState(entry.students[studentId]);
  renderAll();
}

function renderMentorCards() {
  if (!Dom.mentorGrid) return;
  if (!AppState.mentors.length) {
    Dom.mentorGrid.innerHTML = '<div class="mentor-grid__empty">暂无导师数据</div>';
    return;
  }

  const cards = AppState.mentors
    .map((mentor) => {
      const stats = mentorSelectionStats(mentor);
      const cardClass =
        mentor.id === AppState.carousel.mentorId ? "mentor-card active" : "mentor-card";
      const statusClass = stats.className
        ? `mentor-card__status ${stats.className}`
        : "mentor-card__status";
      const title = mentor.title ? escapeHtml(mentor.title) : "暂无职务信息";
      const description = mentor.description
        ? escapeHtml(mentor.description)
        : "暂无导师简介";
      const totalScore = mentor.total_score || 0;
      const totalSlots = stats.totalSlots || AppState.maxStudentsPerMentor || 0;
      const slotsText = totalSlots
        ? `${stats.selectedCount}/${totalSlots}`
        : `${stats.selectedCount}`;

      return `
        <button type="button" class="${cardClass}" data-action="select-mentor" data-mentor-id="${mentor.id}">
          <div class="mentor-card__title">
            <span class="mentor-card__name">${escapeHtml(mentor.name || "未命名导师")}</span>
            <span class="${statusClass}">${stats.label}</span>
          </div>
          <div class="mentor-card__meta">
            <span>${title}</span>
            <span>${description}</span>
          </div>
          <div class="mentor-card__footer">
            <span>已选学生 ${escapeHtml(slotsText)}</span>
            <span>当前得分 ${totalScore} 分</span>
          </div>
        </button>
      `;
    })
    .join("");

  Dom.mentorGrid.innerHTML = cards;
}

function renderScoringOverview() {
  if (!Dom.mentorOverview) return;
  const inScoring = AppState.selectionStage === "scoring";
  const mentor = inScoring ? currentCarouselMentor() : null;
  if (!mentor) {
    if (Dom.mentorOverviewName) Dom.mentorOverviewName.textContent = "��ѡ��ʦ";
    if (Dom.mentorOverviewTitle) Dom.mentorOverviewTitle.textContent = "";
    if (Dom.mentorOverviewDescription) {
      Dom.mentorOverviewDescription.textContent = "�ӵ�ʦ�б���ѡ��һλ��ʦ��ʼ�������̡�";
    }
    if (Dom.mentorOverviewSlots) Dom.mentorOverviewSlots.textContent = "0/0";
    if (Dom.mentorOverviewScore) Dom.mentorOverviewScore.textContent = "0";
    return;
  }

  const stats = mentorSelectionStats(mentor);
  if (Dom.mentorOverviewName) Dom.mentorOverviewName.textContent = mentor.name || "δ������ʦ";
  if (Dom.mentorOverviewTitle) Dom.mentorOverviewTitle.textContent = mentor.title || "����ְ����Ϣ";
  if (Dom.mentorOverviewDescription) {
    Dom.mentorOverviewDescription.textContent = mentor.description || "���޵�ʦ���";
  }
  const totalSlots = stats.totalSlots || AppState.maxStudentsPerMentor || 0;
  const slotsText = totalSlots ? `${stats.selectedCount}/${totalSlots}` : `${stats.selectedCount}`;
  if (Dom.mentorOverviewSlots) Dom.mentorOverviewSlots.textContent = slotsText;
  if (Dom.mentorOverviewScore) Dom.mentorOverviewScore.textContent = mentor.total_score || 0;
}

function renderCarousel() {
  ensureCarouselState();
  if (AppState.selectionStage !== "scoring") {
    if (Dom.carouselImage) {
      Dom.carouselImage.src = "";
      Dom.carouselImage.style.visibility = "hidden";
    }
    if (Dom.carouselStart) Dom.carouselStart.disabled = true;
    if (Dom.carouselPause) Dom.carouselPause.disabled = true;
    if (Dom.carouselPrev) Dom.carouselPrev.disabled = true;
    if (Dom.carouselNext) Dom.carouselNext.disabled = true;
    if (Dom.carouselSelect) Dom.carouselSelect.disabled = true;
    return;
  }
  const mentor = currentCarouselMentor();
  const students = currentCarouselStudents();
  const student = currentCarouselStudent();
  const isFlashing = AppState.carousel.playing;

  if (Dom.carouselMentorSelect) {
    Dom.carouselMentorSelect.innerHTML = AppState.mentors
      .map((item) => `<option value="${item.id}">${item.name}</option>`)
      .join("");
    Dom.carouselMentorSelect.disabled = !AppState.mentors.length;
    Dom.carouselMentorSelect.value = mentor ? mentor.id : "";
  }

  const startBtn = Dom.carouselStart;
  const pauseBtn = Dom.carouselPause;
  const prevBtn = Dom.carouselPrev;
  const nextBtn = Dom.carouselNext;
  const selectBtn = Dom.carouselSelect;

  if (!mentor || !students.length || !student) {
    if (Dom.carouselImage) {
      Dom.carouselImage.src = "";
      Dom.carouselImage.style.visibility = "hidden";
    }
    if (startBtn) startBtn.disabled = !mentor || !students.length;
    if (pauseBtn) pauseBtn.disabled = true;
    if (prevBtn) prevBtn.disabled = true;
    if (nextBtn) nextBtn.disabled = true;
    if (selectBtn) selectBtn.disabled = true;
    return;
  }

  if (Dom.carouselImage) {
    const photoSrc = student.avatar || "";
    Dom.carouselImage.src = photoSrc;
    Dom.carouselImage.style.visibility = photoSrc ? "visible" : "hidden";
    Dom.carouselImage.alt = `${student.name || "学生"} 照片`;
  }

  if (startBtn) startBtn.disabled = isFlashing;
  if (pauseBtn) pauseBtn.disabled = !isFlashing;

  const manualDisabled = isFlashing || students.length <= 1;
  if (prevBtn) prevBtn.disabled = manualDisabled;
  if (nextBtn) nextBtn.disabled = manualDisabled;
  if (selectBtn) selectBtn.disabled = isFlashing;
}

function renderSelectedStudentDetail() {
  if (!Dom.selectedStudentDetail) return;
  if (AppState.selectionStage !== "scoring") {
    Dom.selectedStudentDetail.innerHTML =
      '<div class="selected-detail__empty">请选择导师并进入评审流程。</div>';
    if (Dom.selectedDetailHistory) {
      Dom.selectedDetailHistory.innerHTML = "";
    }
    return;
  }

  const mentorId =
    AppState.selectedStudentDetail && AppState.selectedStudentDetail.mentorId
      ? AppState.selectedStudentDetail.mentorId
      : AppState.carousel.mentorId;

  if (mentorId) {
    syncHistoryFromCache(mentorId);
  } else {
    AppState.selectedStudentHistory = [];
  }

  renderSelectedDetailHistory();
  syncSelectedDetailFromState();
  const detail = AppState.selectedStudentDetail;
  if (!detail) {
    Dom.selectedStudentDetail.innerHTML =
      '<div class="selected-detail__empty">当前还没有选中的学生，点击“开始抽取”并暂停后再挑选学生。</div>';
    return;
  }

  const slides = (detail.slides || []).map((slide, index) => ({ ...slide, _index: index }));
  if (!slides.length) {
    Dom.selectedStudentDetail.innerHTML =
      '<div class="selected-detail__empty">该学生暂无可判定的信息。</div>';
    return;
  }

  const pageSize = DETAIL_CARDS_PER_PAGE || 3;
  const totalPages = Math.max(1, Math.ceil(slides.length / pageSize));
  if (typeof detail.index !== "number" || detail.index < 0) {
    detail.index = 0;
  }
  if (detail.index >= totalPages) {
    detail.index = totalPages - 1;
  }
  const startIndex = detail.index * pageSize;
  const subset = slides.slice(startIndex, startIndex + pageSize);

  const photo = detail.photo
    ? `<img src="${detail.photo}" alt="学生照片" />`
    : `<span class="student-admin__avatar-fallback">${(detail.name || "学").charAt(0)}</span>`;

  const cards = subset
    .map((slide) => {
      const statusClass =
        slide.verdict === true
          ? "status--correct"
          : slide.verdict === false
            ? "status--incorrect"
            : "status--pending";
      const statusText =
        slide.verdict === true
          ? "已判定：正确"
          : slide.verdict === false
            ? "已判定：不符"
            : "待判定";
      const points = typeof slide.points === "number" ? slide.points : 0;
      const currentScore = slide.verdict === true ? points : 0;
      const disableJudge = !slide.judgeable;
      const disableCorrect = disableJudge || slide.verdict === true;
      const disableIncorrect = disableJudge || slide.verdict === false;
      const isRevealed = slide.revealed === true || slide.verdict !== null;
      const rawValue = isRevealed
        ? slide.value
        : "信息已隐藏，点击下方按钮判断真伪";
      const valueHtml = escapeHtml(rawValue).replace(/\\n/g, "<br>");
      const valueClass = isRevealed
        ? "selected-card__value"
        : "selected-card__value masked";
      return `
        <article class="selected-card">
          <header class="selected-card__header">
            <span class="selected-card__title">${slide.label}</span>
            <span class="selected-card__points">得分：${currentScore}分 / 总分：${points}分</span>
          </header>
          <p class="${valueClass}">${valueHtml}</p>
          <div class="selected-card__status ${statusClass}">${statusText}</div>
          <div class="selected-card__actions">
            <button class="selected-card__btn success" type="button" data-action="detail-judge" data-slide-index="${slide._index}" data-verdict="true" data-detail-key="${slide.apiKey || ""}" ${disableCorrect ? "disabled" : ""}>✓ 对</button>
            <button class="selected-card__btn danger" type="button" data-action="detail-judge" data-slide-index="${slide._index}" data-verdict="false" data-detail-key="${slide.apiKey || ""}" ${disableIncorrect ? "disabled" : ""}>✕ 错</button>
          </div>
        </article>
      `;
    })
    .join("");

  Dom.selectedStudentDetail.innerHTML = `
    <div class="selected-detail__head">
      <div class="selected-detail__photo">
        ${photo}
      </div>
      <div class="selected-detail__summary">
        <p>导师：${detail.mentorName || "未知导师"}</p>
        <p>累计得分：<strong>${detail.totalPoints || 0}</strong> 分</p>
      </div>
    </div>
    <div class="selected-detail__grid">
      ${cards}
    </div>
    <div class="selected-detail__nav">
      <button class="btn btn-secondary" type="button" data-action="selected-detail-prev" ${detail.index <= 0 ? "disabled" : ""}>上一组</button>
      <span>${detail.index + 1}/${totalPages}</span>
      <button class="btn btn-secondary" type="button" data-action="selected-detail-next" ${detail.index >= totalPages - 1 ? "disabled" : ""}>下一组</button>
    </div>
  `;
}

function renderStudentRoster() {
  ensureStudentFilterState();
  if (Dom.selectionFilter) {
    const current = AppState.studentFilterMentorId;
    Dom.selectionFilter.innerHTML = ['<option value="all">全部导师</option>']
      .concat(AppState.mentors.map((mentor) => `<option value="${mentor.id}">${mentor.name}</option>`))
      .join("");
    Dom.selectionFilter.value = current;
    Dom.selectionFilter.disabled = !AppState.mentors.length;
  }
  if (!Dom.selectionTableBody) return;
  const rows = mentorStudentsFlat().filter(({ mentor }) =>
    AppState.studentFilterMentorId === "all" || mentor.id === AppState.studentFilterMentorId
  );
  if (!rows.length) {
    Dom.selectionTableBody.innerHTML =
      '<tr><td colspan="6" class="muted">暂无学生</td></tr>';
    return;
  }
  Dom.selectionTableBody.innerHTML = rows
    .map(({ mentor, student }) => {
      const name = student.name || "未命名学生";
      const initial = name.charAt(0) || "学";
      const avatar = student.avatar
        ? `<span class="student-admin__avatar"><img src="${student.avatar}" alt="${name}" /></span>`
        : `<span class="student-admin__avatar" style="background:${student.avatar_color || "#2563eb"}"><span class="student-admin__avatar-fallback">${initial}</span></span>`;
      return `
        <tr>
          <td data-label="学生">
            <span class="student-admin__name">
              ${avatar}
              ${name}
            </span>
          </td>
          <td data-label="导师">${mentor.name}</td>
          <td data-label="政治面貌">${student.political_status || "--"}</td>
          <td data-label="年级/专业">${student.grade_major || "--"}</td>
          <td data-label="民族">${student.ethnicity || "--"}</td>
          <td data-label="经济情况">${student.financial_status || "--"}</td>
          <td data-label="奖学金">${student.scholarship || "--"}</td>
          <td data-label="挂科情况">${student.failed_courses || "--"}</td>
          <td data-label="心理备注">${student.psychological_record || "--"}</td>
          <td data-label="宿舍">${student.dorm || "--"}</td>
          <td data-label="生源地">${student.hometown || "--"}</td>
        </tr>      `;
    })
    .join("");
}

function renderMentorManagement() {
  if (!Dom.mentorListTable) return;
  Dom.mentorListTable.innerHTML =
    AppState.mentors
      .map(
        (mentor) => `
          <tr>
            <td>${mentor.id}</td>
            <td>${mentor.name}</td>
            <td>${mentor.title || ""}</td>
            <td class="actions-inline">
              <button data-action="edit-mentor" data-mentor-id="${mentor.id}">编辑</button>
              <button class="delete" data-action="delete-mentor" data-mentor-id="${mentor.id}">删除</button>
            </td>
          </tr>
        `
      )
      .join("") ||
    '<tr><td colspan="4" style="text-align:center; color:var(--text-muted);">暂无导师</td></tr>';
}

function renderStudentManagement() {
  if (!Dom.studentListTable) return;
  const filterMentor = Dom.studentFilter ? Dom.studentFilter.value : "";
  const students = mentorStudentsFlat().filter(({ mentor }) => !filterMentor || mentor.id === filterMentor);
  Dom.studentListTable.innerHTML =
    students
      .map(({ mentor, student }) => `
        <tr>
          <td>${student.id}</td>
          <td>${student.name}</td>
          <td>${student.grade_major || "-"}</td>
          <td>${student.political_status || "-"}</td>
          <td class="actions-inline">
            <button data-action="edit-student" data-student-id="${student.id}" data-mentor-id="${mentor.id}">编辑</button>
            <button class="delete" data-action="delete-student" data-student-id="${student.id}">删除</button>
          </td>
        </tr>
      `)
      .join("") ||
    '<tr><td colspan="5" style="text-align:center; color:var(--text-muted);">暂无学生</td></tr>';
}

function renderAll() {
  ensureCarouselState();
  ensureStudentFilterState();
  renderSelectionStage();
  renderMentorCards();
  renderScoringOverview();
  renderScoreboard();
  renderCarousel();
  renderSelectedStudentDetail();
  renderStudentRoster();
  renderMentorManagement();
  renderStudentManagement();
  syncMentorOptions();
}

function changeSelectedDetailSlide(step) {
  const detail = AppState.selectedStudentDetail;
  if (!detail || !detail.slides.length) return;
  const pageSize = DETAIL_CARDS_PER_PAGE || 3;
  const totalPages = Math.max(1, Math.ceil(detail.slides.length / pageSize));
  const nextPage = Math.max(0, Math.min((detail.index || 0) + step, totalPages - 1));
  if (nextPage === detail.index) return;
  detail.index = nextPage;
  const cacheKey = detail.mentorId || "__unknown__";
  const entry = AppState.selectedDetailCache[cacheKey];
  if (entry && entry.students && entry.students[detail.studentId]) {
    entry.students[detail.studentId] = cloneDetailState(detail);
    entry.current = detail.studentId;
    AppState.selectedDetailCache[cacheKey] = entry;
  }
  renderSelectedStudentDetail();
}

function judgeSelectedDetail(index, verdict) {
  const detail = AppState.selectedStudentDetail;
  if (!detail) return;
  const slides = detail.slides || [];
  const slide = slides[index];
  if (!slide || slide.verdict !== null) return;
  slide.verdict = verdict;
  slide.revealed = true;

  if (typeof slide.points === "number") {
    const total = slides.reduce((sum, item, idx) => {
      if (idx === index) {
        return sum + (verdict ? (item.points || 0) : 0);
      }
      return sum + (item.verdict === true ? (item.points || 0) : 0);
    }, 0);
    detail.totalPoints = total;
  }

  const mentorKey = detail.mentorId || "__unknown__";
  const cacheEntry = AppState.selectedDetailCache[mentorKey] || {
    students: {},
    order: [],
    current: null,
  };
  if (!Array.isArray(cacheEntry.order)) {
    cacheEntry.order = [];
  }
  if (cacheEntry.order.indexOf(detail.studentId) === -1) {
    cacheEntry.order.push(detail.studentId);
  }
  cacheEntry.students = cacheEntry.students || {};
  cacheEntry.students[detail.studentId] = cloneDetail(detail);
  cacheEntry.current = detail.studentId;
  AppState.selectedDetailCache[mentorKey] = cacheEntry;

  renderSelectedStudentDetail();
  if (slide.judgeable && slide.apiKey) {
    handleJudgeDetail(detail.mentorId, detail.studentId, slide.apiKey, verdict);
  }
}
        """
    ).strip(),
)

__all__ = ["RENDER_SCRIPT"]
