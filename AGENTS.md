# Repository Guidelines

## Project Structure & Module Organization
- `main.py` boots the pywebview shell and wires the UI to `MentorCompetitionAPI`.
- `api.py` hosts all selection, scoring, and session logic for mentors and students.
- `data_store.py` manages the SQLite database (`mentors.db`) and demo seed data; keep migrations and data helpers here.
- `models.py` defines the dataclasses used across the app and photo resolution helpers.
- `ui_template.py` contains the HTML/CSS/JS template served to the desktop window; screenshots or assets live under `photos/`.
- Temporary state such as `state.json` or generated `.db` files should remain ignored or regenerated locally.

## Build, Test, and Development Commands
- `python -m venv .venv && .venv\\Scripts\\activate` – create/enter the virtual environment on Windows.
- `pip install -r requirements.txt` – install the minimal runtime (pywebview and sqlite dependencies).
- `python main.py` – launch the desktop app; the UI will seed the database if empty.
- `python -c "import data_store; data_store.init_database(seed=True)"` – reseed the database after manual deletions.
- Add lightweight scripts under `scripts/` when new automation is needed; document them here once added.

## Coding Style & Naming Conventions
- Follow PEP 8: 4-space indentation, snake_case for functions, PascalCase for classes, CONSTANTS for configuration.
- Keep docstrings on public API methods and add brief inline comments only for non-obvious control flow.
- UI JavaScript prefers camelCase helpers grouped by feature; keep template strings in `ui_template.py` dedented.
- New database columns should use lowercase_with_underscores and be mirrored in `models.py` and `data_store.py`.

## Testing Guidelines
- No automated suite ships today; when adding one, prefer `pytest` with fixtures that build an in-memory SQLite database.
- Name test modules `test_<feature>.py` and place them under a top-level `tests/` package.
- Minimum manual smoke test: `python main.py`, select mentors, award points, reset a mentor, and verify `mentors.db` updates.
- Record any reproducible test steps in PR descriptions until automated coverage exists.

## Commit & Pull Request Guidelines
- Use imperative commit subjects (e.g., `Add mentor detail filter`) and mention the scope in the body.
- Keep commits focused: API changes, UI adjustments, and data migrations should land separately when possible.
- Pull requests need a summary of changes, testing notes (commands run), and screenshots or GIFs for UI impacts.
- Reference related issues with `Fixes #ID` or `Refs #ID`; note database schema updates and provide migration guidance.
