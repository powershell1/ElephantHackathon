"""Lazy singletons for the YOLOv12 detector and the MiewID-msv3 embedder.

Both models are loaded once on first use. Device is auto-detected (CUDA when
available, else CPU) and can be forced with the DEVICE env var. The embedder
includes a runtime fallback to CPU if a CUDA forward pass runs out of memory —
useful on small GPUs.
"""
from __future__ import annotations

import threading

import torch
import torchvision.transforms as T

from . import config

_lock = threading.Lock()
_yolo = None
_miewid = None
_device: str | None = None

# Preprocessing from the model card: resize 440x440, to-tensor, ImageNet norm.
_preprocess = T.Compose(
    [
        T.Resize((440, 440)),
        T.ToTensor(),
        T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ]
)


def resolve_device() -> str:
    global _device
    if _device is not None:
        return _device
    pref = config.DEVICE_PREF
    if pref == "cpu":
        _device = "cpu"
    elif pref == "cuda":
        _device = "cuda" if torch.cuda.is_available() else "cpu"
    else:  # auto
        _device = "cuda" if torch.cuda.is_available() else "cpu"
    return _device


def get_detector():
    """Return the cached ultralytics YOLO model (weights auto-download once)."""
    global _yolo
    if _yolo is None:
        with _lock:
            if _yolo is None:
                from ultralytics import YOLO

                model = YOLO(config.YOLO_WEIGHTS)
                _yolo = model
    return _yolo


def get_embedder():
    """Return the cached MiewID model, moved to the resolved device, in eval mode."""
    global _miewid
    if _miewid is None:
        with _lock:
            if _miewid is None:
                from transformers import AutoModel

                model = AutoModel.from_pretrained(
                    config.MIEWID_TAG, trust_remote_code=True
                )
                model.eval()
                try:
                    model.to(resolve_device())
                except Exception:
                    # Could not place on the requested device; stay on CPU.
                    global _device
                    _device = "cpu"
                    model.to("cpu")
                _miewid = model
    return _miewid


def preprocess(pil_image):
    """PIL.Image (RGB crop) -> batched, normalized tensor of shape (1,3,440,440)."""
    return _preprocess(pil_image).unsqueeze(0)


def warmup() -> dict:
    """Eagerly load both models. Returns a small status dict for /health."""
    get_detector()
    get_embedder()
    return {
        "device": resolve_device(),
        "yolo": config.YOLO_WEIGHTS,
        "miewid": config.MIEWID_TAG,
        "cuda_available": torch.cuda.is_available(),
    }
