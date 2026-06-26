"""YOLOv12 elephant detection."""
from __future__ import annotations

from PIL import Image

from . import config
from .models import get_detector


def detect_elephants(image: Image.Image) -> list[dict]:
    """Run YOLOv12 and return elephant boxes (COCO class 20) in pixel coords.

    Each box: {idx, x, y, w, h, conf} with (x, y) the top-left corner.
    Sorted by confidence descending so idx 0 is the strongest detection.
    """
    model = get_detector()
    results = model.predict(
        source=image,
        conf=config.YOLO_CONF,
        classes=[config.ELEPHANT_CLASS_ID],
        verbose=False,
    )
    boxes: list[dict] = []
    if not results:
        return boxes
    r = results[0]
    if r.boxes is None:
        return boxes
    for b in r.boxes:
        x1, y1, x2, y2 = (float(v) for v in b.xyxy[0].tolist())
        boxes.append(
            {
                "x": x1,
                "y": y1,
                "w": x2 - x1,
                "h": y2 - y1,
                "conf": float(b.conf[0]),
            }
        )
    boxes.sort(key=lambda d: d["conf"], reverse=True)
    for i, box in enumerate(boxes):
        box["idx"] = i
    return boxes
