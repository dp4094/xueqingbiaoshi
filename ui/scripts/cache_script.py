"""JavaScript fragment: cache."""

from __future__ import annotations

from textwrap import dedent

from ..base import ScriptSection


CACHE_SCRIPT = ScriptSection(
    name="cache",
    code=dedent(
        """
function cacheDom() {
  Dom.views = {
    landing: document.querySelector('[data-view="landing"]'),
    selection: document.querySelector('[data-view="selection"]'),
    management: document.querySelector('[data-view="management"]'),
    leaderboard: document.querySelector('[data-view="leaderboard"]'),
  };

  Dom.carouselMentorSelect = document.getElementById("carousel-mentor-select");
  Dom.carouselImage = document.getElementById("carousel-photo");

  Dom.carouselStart = document.querySelector('[data-action="start-carousel"]');
  Dom.carouselPause = document.querySelector('[data-action="pause-carousel"]');
  Dom.carouselPrev = document.querySelector('[data-action="prev-student"]');
  Dom.carouselNext = document.querySelector('[data-action="next-student"]');
  Dom.carouselSelect = document.querySelector('[data-action="select-current"]');

  Dom.selectionTableBody = document.getElementById("selection-student-body");
  Dom.selectionFilter = document.getElementById("student-filter-select");
  Dom.mentorGrid = document.getElementById("mentor-grid");
  Dom.scoreboardBody = document.getElementById("scoreboard-body");
  const finalScoreboardEl = document.getElementById("final-scoreboard");
  Dom.finalScoreboard = finalScoreboardEl
    ? finalScoreboardEl.querySelector("tbody")
    : null;
  Dom.selectedStudentDetail = document.getElementById("selected-student-detail");

  Dom.toast = document.getElementById("toast");

  Dom.mentorForm = document.getElementById("mentor-form");
  Dom.studentForm = document.getElementById("student-form");
  Dom.studentFilter = document.getElementById("student-filter");
  Dom.studentMentorSelect = document.getElementById("student-mentor-select");
  Dom.mentorListTable = document.querySelector("#mentor-list-table tbody");
  Dom.studentListTable = document.querySelector("#student-list-table tbody");
  Dom.selectionStageMentor = document.getElementById("mentor-stage");
  Dom.selectionStageScoring = document.getElementById("scoring-stage");
  Dom.mentorOverview = document.getElementById("mentor-overview");
  Dom.mentorOverviewName = document.getElementById("mentor-overview-name");
  Dom.mentorOverviewTitle = document.getElementById("mentor-overview-title");
  Dom.mentorOverviewDescription = document.getElementById("mentor-overview-description");
  Dom.mentorOverviewSlots = document.getElementById("mentor-overview-slots");
  Dom.mentorOverviewScore = document.getElementById("mentor-overview-score");
  Dom.selectedDetailHistory = document.getElementById("selected-detail-history");
  Dom.returnMentorList = document.querySelector('[data-action="return-mentor-list"]');
}
        """
    ).strip(),
)

__all__ = ["CACHE_SCRIPT"]
