from __future__ import annotations

import base64
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Union

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
_PHOTO_SEARCH_DIRS = [
    BASE_DIR / "photos",
    BASE_DIR,
    PROJECT_ROOT / "photos",
    PROJECT_ROOT,
]
_PHOTO_SEARCH_DIRS = [p.resolve() for p in _PHOTO_SEARCH_DIRS]

_IMAGE_MIME_TYPES: Dict[str, str] = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".gif": "image/gif",
    ".bmp": "image/bmp",
    ".webp": "image/webp",
}


def _candidate_photo_paths(path: Union[str, Path]) -> Iterator[Path]:
    original = Path(path).expanduser()
    if original.is_absolute():
        yield original
    else:
        for root in _PHOTO_SEARCH_DIRS:
            yield root / original
        yield original


def _resolve_existing_photo_path(path: Union[str, Path]) -> Optional[Path]:
    seen: set[Path] = set()
    for candidate in _candidate_photo_paths(path):
        try:
            resolved = candidate.resolve()
        except OSError:
            continue
        if resolved in seen:
            continue
        seen.add(resolved)
        if resolved.is_file():
            return resolved
    return None


def _image_file_to_data_url(path: Union[str, Path]) -> Optional[str]:
    resolved = _resolve_existing_photo_path(path)
    if not resolved:
        return None
    mime = _IMAGE_MIME_TYPES.get(resolved.suffix.lower())
    if not mime:
        return None
    try:
        data = resolved.read_bytes()
    except OSError:
        return None
    encoded = base64.b64encode(data).decode("ascii")
    return f"data:{mime};base64,{encoded}"


@dataclass(slots=True)
class Student:
    id: str
    name: str
    political_status: str
    ethnicity: str
    grade_major: str
    dorm: str
    hometown: str
    financial_status: str
    scholarship: str
    failed_courses: str
    psychological_record: str
    avatar_color: str = "#2f80ed"
    photo_path: Optional[str] = None
    photo_data_url: Optional[str] = None

    @property
    def avatar(self) -> str:
        if self.photo_data_url:
            return self.photo_data_url
        if self.photo_path:
            data_url = _image_file_to_data_url(self.photo_path)
            if data_url:
                object.__setattr__(self, "photo_data_url", data_url)
                return data_url
            file_path = _resolve_existing_photo_path(self.photo_path)
            if file_path:
                try:
                    return file_path.as_uri()
                except ValueError:
                    return ""
        return ""


@dataclass(slots=True)
class Mentor:
    id: str
    name: str
    title: str
    description: str
    students: List[Student] = field(default_factory=list)

