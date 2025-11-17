from __future__ import annotations

import sys
from pathlib import Path

import webview

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import data_store
from api import MentorCompetitionAPI
from ui_template import APP_HTML

FRONTEND_DIST_DIR = BASE_DIR / "frontend_dist"
FRONTEND_INDEX_FILE = FRONTEND_DIST_DIR / "index.html"


def create_api() -> MentorCompetitionAPI:
    """Initialise the database (with demo data) and expose the PyWebView bridge."""
    data_store.init_database(seed=True)
    return MentorCompetitionAPI()


def resolve_frontend_entry() -> Path | None:
    """Return the built Vue SPA entry file if it exists."""
    if FRONTEND_INDEX_FILE.is_file():
        return FRONTEND_INDEX_FILE
    return None


def build_window_kwargs(api: MentorCompetitionAPI) -> dict:
    """Prepare the window configuration, preferring the built SPA."""
    kwargs: dict = {
        "title": "十佳辅导员评优大赛",
        "width": 1200,
        "height": 820,
        "resizable": True,
        "js_api": api,
    }

    frontend_entry = resolve_frontend_entry()
    if frontend_entry:
        print(f"[webview] Loading Vue bundle from {frontend_entry}")
        kwargs["url"] = frontend_entry.as_uri()
    else:
        print("[webview] frontend_dist/index.html not found; falling back to legacy template.")
        kwargs["html"] = APP_HTML
    return kwargs


def main() -> None:
    api = create_api()
    webview.create_window(**build_window_kwargs(api))
    try:
        webview.start(debug=True, gui="edgechromium")
    except ValueError:
        webview.start(debug=True)


if __name__ == "__main__":
    main()
