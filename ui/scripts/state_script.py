"""JavaScript fragment: state."""

from __future__ import annotations

from textwrap import dedent

from ..base import ScriptSection


STATE_SCRIPT = ScriptSection(
    name="state",
    code=dedent(
        """
const CAROUSEL_FLASH_INTERVAL = 220;
const DETAIL_CARDS_PER_PAGE = 3;

const AppState = {
  mentors: [],
  scoreboard: [],
  scoringRules: {},
  maxStudentsPerMentor: 0,
  selectionStage: "mentor",
  exam: {
    active: false,
    session_id: null,
    teacher_name: "",
    mode: "practice",
    last_session_id: null,
    last_total_score: null,
  },
  management: {
    editingMentor: null,
    editingStudent: null,
  },
  activeView: "landing",
  carousel: {
    mentorId: null,
    index: 0,
    playing: false,
  },
  studentFilterMentorId: "all",
  selectedStudentDetail: null,
  selectedStudentHistory: [],
  selectedDetailCache: {},
  historyView: {
    mentorId: null,
    page: 0,
  },
};

const Dom = {};
let carouselTimerId = null;
        """
    ).strip(),
)

__all__ = ["STATE_SCRIPT"]
