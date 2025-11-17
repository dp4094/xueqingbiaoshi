"""Utilities for composing HTML template pieces."""

from __future__ import annotations

from dataclasses import dataclass
from textwrap import dedent, indent
from typing import Iterable, Sequence


@dataclass(frozen=True)
class HtmlSection:
    """Declarative HTML fragment (markup only)."""

    name: str
    markup: str


@dataclass(frozen=True)
class ScriptSection:
    """Declarative JavaScript fragment."""

    name: str
    code: str


def _compose_text(blocks: Iterable[str]) -> str:
    return "\n".join(block.strip() for block in blocks if block and block.strip())


def _compose_markup(sections: Sequence[HtmlSection]) -> str:
    return "\n\n".join(section.markup for section in sections if section.markup)


def _compose_scripts(sections: Sequence[ScriptSection]) -> str:
    return "\n\n".join(section.code for section in sections if section.code)


def build_html_document(
    *,
    title: str,
    styles: Sequence[str],
    sections: Sequence[HtmlSection],
    scripts: Sequence[ScriptSection],
) -> str:
    """Assemble the final HTML document."""

    style_text = _compose_text(styles)
    html_markup = _compose_markup(sections)
    script_text = _compose_scripts(scripts)

    return dedent(
        f"""
        <!DOCTYPE html>
        <html lang="zh-CN">
          <head>
            <meta charset="utf-8" />
            <title>{title}</title>
            <style>
        {indent(style_text, "      ")}
            </style>
          </head>
          <body>
            <div class="app-shell">
        {indent(html_markup, "      ")}
            </div>
            <div id="toast" class="toast"></div>
            <script>
        {indent(script_text, "      ")}
            </script>
          </body>
        </html>
        """
    ).strip()
