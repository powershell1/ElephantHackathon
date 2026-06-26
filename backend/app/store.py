"""Short-lived cache of uploaded images + their detected boxes, keyed by image_id.

Originals are written to disk so crops fed to MiewID match the detected box
pixel-for-pixel. Metadata (boxes, timestamps) is kept in memory with simple
TTL + max-count eviction; this is a single-process local demo cache, not a
durable multi-user store.
"""
from __future__ import annotations

import threading
import time
import uuid
from collections import OrderedDict
from pathlib import Path

from PIL import Image

from . import config

_lock = threading.Lock()
# image_id -> {"path": Path, "boxes": list[dict], "ts": float}
_meta: "OrderedDict[str, dict]" = OrderedDict()


def _evict_locked() -> None:
    now = time.time()
    # TTL eviction
    expired = [k for k, v in _meta.items() if now - v["ts"] > config.UPLOAD_TTL_SECONDS]
    for k in expired:
        _drop_locked(k)
    # size eviction (oldest first)
    while len(_meta) > config.UPLOAD_CACHE_MAX:
        oldest, _ = next(iter(_meta.items()))
        _drop_locked(oldest)


def _drop_locked(image_id: str) -> None:
    entry = _meta.pop(image_id, None)
    if entry:
        try:
            Path(entry["path"]).unlink(missing_ok=True)
        except OSError:
            pass


def save_upload(image: Image.Image) -> str:
    """Persist an uploaded RGB image and return its image_id."""
    image_id = uuid.uuid4().hex
    path = config.UPLOAD_CACHE_DIR / f"{image_id}.png"
    image.save(path, format="PNG")
    with _lock:
        _meta[image_id] = {"path": path, "boxes": [], "ts": time.time()}
        _meta.move_to_end(image_id)
        _evict_locked()
    return image_id


def set_boxes(image_id: str, boxes: list[dict]) -> None:
    with _lock:
        if image_id in _meta:
            _meta[image_id]["boxes"] = boxes
            _meta[image_id]["ts"] = time.time()
            _meta.move_to_end(image_id)


def get_image(image_id: str) -> Image.Image:
    with _lock:
        entry = _meta.get(image_id)
        if entry is None:
            raise KeyError(image_id)
        path = entry["path"]
        entry["ts"] = time.time()
        _meta.move_to_end(image_id)
    return Image.open(path).convert("RGB")


def get_box(image_id: str, box_idx: int) -> dict:
    with _lock:
        entry = _meta.get(image_id)
        if entry is None:
            raise KeyError(image_id)
        boxes = entry["boxes"]
    if box_idx < 0 or box_idx >= len(boxes):
        raise IndexError(box_idx)
    return boxes[box_idx]


def crop(image_id: str, box_idx: int) -> Image.Image:
    """Return the RGB crop for a detected box, clamped to image bounds."""
    image = get_image(image_id)
    box = get_box(image_id, box_idx)
    w, h = image.size
    left = max(0, int(round(box["x"])))
    top = max(0, int(round(box["y"])))
    right = min(w, int(round(box["x"] + box["w"])))
    bottom = min(h, int(round(box["y"] + box["h"])))
    if right <= left or bottom <= top:
        raise ValueError("degenerate crop box")
    return image.crop((left, top, right, bottom))
