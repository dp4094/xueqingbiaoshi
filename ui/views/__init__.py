"""HTML sections grouped by functional area."""

from .landing import LANDING_SECTION
from .selection import SELECTION_SECTION
from .management import MANAGEMENT_SECTION
from .leaderboard import LEADERBOARD_SECTION

HTML_SECTIONS = [
    LANDING_SECTION,
    SELECTION_SECTION,
    MANAGEMENT_SECTION,
    LEADERBOARD_SECTION,
]

__all__ = [
    "HTML_SECTIONS",
    "LANDING_SECTION",
    "SELECTION_SECTION",
    "MANAGEMENT_SECTION",
    "LEADERBOARD_SECTION",
]
