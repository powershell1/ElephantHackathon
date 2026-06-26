"""Central configuration and paths for the elephant re-ID backend."""
from __future__ import annotations

import os
from pathlib import Path

# --- paths ---------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent      # backend/
DATA_DIR = BASE_DIR / "data"
THUMBS_DIR = DATA_DIR / "thumbs"
GALLERY_PATH = DATA_DIR / "gallery.json"
UPLOAD_CACHE_DIR = DATA_DIR / "uploads"                 # cached originals by image_id
PROFILES_PATH = DATA_DIR / "profiles.json"              # editable elephant profiles
MEDIA_DIR = DATA_DIR / "media"                          # uploaded profile/story images

for _d in (DATA_DIR, THUMBS_DIR, UPLOAD_CACHE_DIR, MEDIA_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# --- models --------------------------------------------------------------
MIEWID_TAG = os.environ.get("MIEWID_TAG", "conservationxlabs/miewid-msv3")
YOLO_WEIGHTS = os.environ.get("YOLO_WEIGHTS", "yolo12n.pt")
ELEPHANT_CLASS_ID = 20          # COCO class id for "elephant"
YOLO_CONF = float(os.environ.get("YOLO_CONF", "0.25"))
EMBED_DIM = 512                 # miewid-msv3 fc_dim

# Device: "auto" (cuda if available, else cpu), or force "cpu" / "cuda".
# The GPU here is small (2 GB); set DEVICE=cpu to avoid CUDA OOM if needed.
DEVICE_PREF = os.environ.get("DEVICE", "auto").lower()

# --- upload cache eviction ----------------------------------------------
UPLOAD_TTL_SECONDS = int(os.environ.get("UPLOAD_TTL_SECONDS", str(60 * 60)))  # 1h
UPLOAD_CACHE_MAX = int(os.environ.get("UPLOAD_CACHE_MAX", "64"))

# --- cors ----------------------------------------------------------------
ALLOWED_ORIGINS = os.environ.get(
    "ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
).split(",")

# Also accept any LAN origin (localhost / 127.0.0.1 / a private-network IP) on
# any port, so the site works when opened from a phone or laptop via the
# server's IP address rather than localhost.
ALLOWED_ORIGIN_REGEX = os.environ.get(
    "ALLOWED_ORIGIN_REGEX",
    r"https?://(localhost|127\.0\.0\.1|(\d{1,3}\.){3}\d{1,3})(:\d+)?",
)
