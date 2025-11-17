"""Collection of JavaScript fragments grouped by feature."""

from .state_script import STATE_SCRIPT
from .cache_script import CACHE_SCRIPT
from .helper_script import HELPER_SCRIPT
from .render_script import RENDER_SCRIPT
from .api_script import API_SCRIPT
from .handler_script import HANDLER_SCRIPT
from .boot_script import BOOT_SCRIPT

SCRIPT_SECTIONS = [
    STATE_SCRIPT,
    CACHE_SCRIPT,
    HELPER_SCRIPT,
    RENDER_SCRIPT,
    API_SCRIPT,
    HANDLER_SCRIPT,
    BOOT_SCRIPT,
]

__all__ = [
    "SCRIPT_SECTIONS",
    "STATE_SCRIPT",
    "CACHE_SCRIPT",
    "HELPER_SCRIPT",
    "RENDER_SCRIPT",
    "API_SCRIPT",
    "HANDLER_SCRIPT",
    "BOOT_SCRIPT",
]
