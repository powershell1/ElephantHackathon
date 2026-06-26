"""Editable elephant profiles: bio fields, three markdown sections, extra media.

Keyed by the individual's label (the same label used by the gallery). The
gallery supplies cover photo + photo count; this store owns the human-authored
content (name, dates, narrative sections, story images).
"""
from __future__ import annotations

import json
import threading
import uuid
from datetime import datetime, timezone

from . import config

_lock = threading.Lock()
_profiles: dict[str, dict] = {}
_loaded = False

SECTION_KEYS = ("origin_story", "personality", "keepers_log")

DEFAULT_SECTIONS = {
    "origin_story": (
        "## Previous Life\n\n_Where did they come from — logging, trekking, "
        "performance?_\n\n## Arrival Day\n\n_The rescue and first steps into the "
        "sanctuary._\n\n## The Turning Point\n\n_The moment they began to heal._\n"
    ),
    "personality": (
        "## Best Friends\n\n_Bonds formed with the herd._\n\n## Favorite Foods\n\n"
        "::icon{name=\"banana\" text=\"Favorite treats\"}::\n\n_Treats and foraging "
        "habits._\n\n## Quirks & Habits\n\n_Funny, distinct routines._\n"
    ),
    "keepers_log": (
        "## Keeper Quotes\n\n_Heartwarming notes from the mahouts._\n\n"
        "## Recent Milestones\n\n_Health, social, and behavioural breakthroughs._\n"
    ),
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _ensure_loaded() -> None:
    global _loaded
    if _loaded:
        return
    with _lock:
        if _loaded:
            return
        if config.PROFILES_PATH.exists():
            try:
                data = json.loads(config.PROFILES_PATH.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    _profiles.update(data)
            except (json.JSONDecodeError, OSError):
                pass
        _loaded = True


def _save_locked() -> None:
    tmp = config.PROFILES_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(_profiles, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(config.PROFILES_PATH)


def _blank(label: str) -> dict:
    return {
        "label": label,
        "name": label,
        "birth_date": "",
        "rescue_date": "",
        "summary": "",
        "sections": dict(DEFAULT_SECTIONS),
        "media": [],
        "updated_at": _now(),
    }


def ensure(label: str) -> dict:
    """Create a default profile for a newly enrolled label if none exists."""
    _ensure_loaded()
    with _lock:
        if label not in _profiles:
            _profiles[label] = _blank(label)
            _save_locked()
        return dict(_profiles[label])


def get(label: str) -> dict | None:
    _ensure_loaded()
    with _lock:
        p = _profiles.get(label)
        return dict(p) if p else None


def get_or_blank(label: str) -> dict:
    return get(label) or _blank(label)


def upsert(label: str, fields: dict) -> dict:
    """Merge editable fields into the profile, creating it if needed."""
    _ensure_loaded()
    with _lock:
        p = _profiles.get(label) or _blank(label)
        for key in ("name", "birth_date", "rescue_date", "summary"):
            if key in fields and fields[key] is not None:
                p[key] = fields[key]
        if isinstance(fields.get("sections"), dict):
            sections = dict(p.get("sections") or {})
            for k in SECTION_KEYS:
                if k in fields["sections"] and fields["sections"][k] is not None:
                    sections[k] = fields["sections"][k]
            p["sections"] = sections
        p["label"] = label
        p["updated_at"] = _now()
        _profiles[label] = p
        _save_locked()
        return dict(p)


def add_media(label: str, url: str) -> dict:
    _ensure_loaded()
    with _lock:
        p = _profiles.get(label) or _blank(label)
        media = list(p.get("media") or [])
        media.append(url)
        p["media"] = media
        p["updated_at"] = _now()
        _profiles[label] = p
        _save_locked()
        return dict(p)


def rename(old_label: str, new_label: str) -> None:
    """Keep the profile keyed correctly if a label is ever renamed."""
    _ensure_loaded()
    with _lock:
        if old_label in _profiles and new_label not in _profiles:
            p = _profiles.pop(old_label)
            p["label"] = new_label
            _profiles[new_label] = p
            _save_locked()


def save_media_file(raw: bytes, suffix: str = ".jpg") -> str:
    """Persist an uploaded image to the media dir and return its served path."""
    name = f"{uuid.uuid4().hex}{suffix}"
    (config.MEDIA_DIR / name).write_bytes(raw)
    return f"/media/{name}"
