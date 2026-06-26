"""Persistent gallery of enrolled elephant embeddings (JSON file on disk).

Each entry stores the L2-normalized 512-d embedding, a label, and a thumbnail
data URL. Search is cosine similarity (a dot product, since vectors are
normalized) against the whole set.
"""
from __future__ import annotations

import json
import threading
import uuid
from datetime import datetime, timezone

import numpy as np

from . import config

_lock = threading.Lock()
_entries: list[dict] = []          # each: {id, label, embedding[list], thumb, created_at}
_loaded = False


def _ensure_loaded() -> None:
    global _loaded
    if _loaded:
        return
    with _lock:
        if _loaded:
            return
        if config.GALLERY_PATH.exists():
            try:
                data = json.loads(config.GALLERY_PATH.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    _entries.extend(data)
            except (json.JSONDecodeError, OSError):
                pass
        _loaded = True


def _save_locked() -> None:
    tmp = config.GALLERY_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(_entries, ensure_ascii=False), encoding="utf-8")
    tmp.replace(config.GALLERY_PATH)


def add_entry(label: str, embedding: np.ndarray, thumb: str) -> dict:
    _ensure_loaded()
    entry = {
        "id": uuid.uuid4().hex,
        "label": label.strip(),
        "embedding": [float(x) for x in embedding.tolist()],
        "thumb": thumb,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    with _lock:
        _entries.append(entry)
        _save_locked()
    return entry


def count() -> int:
    _ensure_loaded()
    return len(_entries)


def list_entries() -> list[dict]:
    """Public (thumbnail-bearing, embedding-free) view, newest first."""
    _ensure_loaded()
    with _lock:
        items = list(_entries)
    items.sort(key=lambda e: e.get("created_at", ""), reverse=True)
    return [
        {
            "id": e["id"],
            "label": e["label"],
            "thumb": e["thumb"],
            "created_at": e["created_at"],
        }
        for e in items
    ]


def delete_entry(entry_id: str) -> bool:
    _ensure_loaded()
    with _lock:
        before = len(_entries)
        kept = [e for e in _entries if e["id"] != entry_id]
        if len(kept) == before:
            return False
        _entries[:] = kept
        _save_locked()
    return True


def search(query: np.ndarray, top_k: int) -> list[dict]:
    """Return up to top_k matches [{id, label, score, thumb}] by cosine sim."""
    _ensure_loaded()
    with _lock:
        items = list(_entries)
    if not items:
        return []
    matrix = np.asarray([e["embedding"] for e in items], dtype=np.float32)  # (N,512)
    q = query.astype(np.float32)
    qn = np.linalg.norm(q)
    if qn > 0:
        q = q / qn
    scores = matrix @ q                                                     # (N,)
    # Aggregate by label: each individual appears once, at its best-matching
    # reference photo. Lets a class hold several photos without flooding the
    # results with duplicate labels.
    best: dict[str, dict] = {}
    for i, item in enumerate(items):
        s = float(scores[i])
        cur = best.get(item["label"])
        if cur is None or s > cur["score"]:
            best[item["label"]] = {
                "id": item["id"],
                "label": item["label"],
                "score": s,
                "thumb": item["thumb"],
            }
    ranked = sorted(best.values(), key=lambda m: m["score"], reverse=True)
    return ranked[:top_k]
