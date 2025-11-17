"""High-level HTML template builder."""

from __future__ import annotations

from .base import build_html_document
from .styles import STYLE_BLOCKS
from .views import HTML_SECTIONS
from .scripts import SCRIPT_SECTIONS

APP_HTML = build_html_document(
    title="十佳辅导员评优大赛",
    styles=STYLE_BLOCKS,
    sections=HTML_SECTIONS,
    scripts=SCRIPT_SECTIONS,
)

__all__ = ["APP_HTML"]
