"""Small image helpers (thumbnails as data URLs)."""
from __future__ import annotations

import base64
import io

from PIL import Image


def to_thumb_data_url(image: Image.Image, max_side: int = 256, quality: int = 82) -> str:
    """Return a base64 'data:image/jpeg' URL for a thumbnail of the crop."""
    thumb = image.copy()
    thumb.thumbnail((max_side, max_side), Image.LANCZOS)
    if thumb.mode != "RGB":
        thumb = thumb.convert("RGB")
    buf = io.BytesIO()
    thumb.save(buf, format="JPEG", quality=quality)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"
