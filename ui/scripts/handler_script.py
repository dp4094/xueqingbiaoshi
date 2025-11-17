"""JavaScript fragment: handlers."""

from __future__ import annotations

from textwrap import dedent

from ..base import ScriptSection


HANDLER_SCRIPT = ScriptSection(
    name="handlers",
    code=dedent(
        """
function bindEvents() {
  document.addEventListener("click", (event) => {
    const target = event.target.closest("[data-action]");
    if (!target) return;
    const action = target.dataset.action;
    switch (action) {
      case "goto-select":
        setView("selection");
        setSelectionStage("mentor");
        renderAll();
        break;
      case "goto-landing":
        stopCarouselAuto();
        renderCarousel();
        setView("landing");
        break;
      case "goto-management":
        stopCarouselAuto();
        renderCarousel();
        setView("management");
        break;
      case "goto-leaderboard":
        stopCarouselAuto();
        renderCarousel();
        setView("leaderboard");
        renderScoreboard();
        break;
      case "show-select":
        setView("selection");
        renderCarousel();
        break;
      case "start-carousel":
        startCarouselAuto();
        break;
      case "pause-carousel":
        stopCarouselAuto();
        renderCarousel();
        break;
      case "next-student":
        moveCarousel(1);
        break;
      case "prev-student":
        moveCarousel(-1);
        break;
      case "select-current":
        selectCurrentStudent();
        break;
      case "select-mentor":
        setCarouselMentor(target.dataset.mentorId);
        renderAll();
        break;
      case "history-mentor-tab":
        setHistoryMentorView(target.dataset.mentorId || null);
        break;
      case "select-history-student":
        showHistoryStudent(target.dataset.mentorId, target.dataset.studentId);
        break;
      case "return-mentor-list":
        setSelectionStage("mentor");
        renderAll();
        break;
      case "selected-detail-prev":
        changeSelectedDetailSlide(-1);
        break;
      case "selected-detail-next":
        changeSelectedDetailSlide(1);
        break;
      case "detail-judge":
        judgeSelectedDetail(
          Number(target.dataset.slideIndex || 0),
          target.dataset.verdict === "true"
        );
        break;
      case "edit-mentor":
        startEditMentor(target.dataset.mentorId);
        break;
      case "delete-mentor":
        if (window.confirm("确认删除该导师及其学生吗？")) {
          deleteMentor(target.dataset.mentorId);
        }
        break;
      case "reset-mentor-form":
        cancelMentorEdit();
        break;
      case "edit-student":
        startEditStudent(target.dataset.studentId, target.dataset.mentorId);
        break;
      case "delete-student":
        if (window.confirm("确认删除该学生吗？")) {
          deleteStudent(target.dataset.studentId);
        }
        break;
      case "reset-student-form":
        cancelStudentEdit();
        break;
      default:
        break;
    }
  });

  if (Dom.mentorForm) {
    Dom.mentorForm.addEventListener("submit", (event) => {
      event.preventDefault();
      submitMentorForm(event.target);
    });
  }

  if (Dom.studentForm) {
    Dom.studentForm.addEventListener("submit", (event) => {
      event.preventDefault();
      submitStudentForm(event.target);
    });
  }

  if (Dom.carouselMentorSelect) {
    Dom.carouselMentorSelect.addEventListener("change", (event) => {
      setCarouselMentor(event.target.value);
    });
  }

  if (Dom.selectionFilter) {
    Dom.selectionFilter.addEventListener("change", (event) => {
      AppState.studentFilterMentorId = event.target.value || "all";
      renderStudentRoster();
    });
  }

  if (Dom.studentFilter) {
    Dom.studentFilter.addEventListener("change", () => renderStudentManagement());
  }
}
        """
    ).strip(),
)

__all__ = ["HANDLER_SCRIPT"]
