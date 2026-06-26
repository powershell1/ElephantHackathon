# Elephant Re-ID — Backend

FastAPI service that detects elephants with **YOLOv12** and extracts re-ID
feature embeddings with **`conservationxlabs/miewid-msv3`** (512-dim). Stores
labeled embeddings in a JSON gallery and searches by cosine similarity.

## Setup

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

# 1) Install torch matching your hardware.
#    NVIDIA / CUDA (pick cu12x for your driver):
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124
#    CPU only:
# pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# 2) Everything else:
pip install -r requirements.txt
```

First run downloads `yolo12n.pt` and the MiewID weights (a few hundred MB).

## Run

```bash
uvicorn app.main:app --reload --port 8000
```

Docs at http://localhost:8000/docs

## Configuration (env vars)

| Var | Default | Notes |
|-----|---------|-------|
| `DEVICE` | `auto` | `auto` / `cpu` / `cuda`. On a small GPU (e.g. 2 GB) set `cpu` if you hit CUDA OOM. |
| `YOLO_WEIGHTS` | `yolo12n.pt` | Swap for `yolo12s.pt` / `yolo12m.pt` for more accuracy. |
| `YOLO_CONF` | `0.25` | Detection confidence threshold. |
| `MIEWID_TAG` | `conservationxlabs/miewid-msv3` | HF model id. |
| `ALLOWED_ORIGINS` | `http://localhost:3000,...` | CORS origins. |

The embedder also falls back to CPU automatically if a CUDA forward pass OOMs.

## Endpoints

- `POST /detect` (multipart `image`) → `{ image_id, width, height, boxes[] }`
- `POST /enroll` `{ image_id, box_idx, label }` → enroll a clicked elephant
- `POST /search` `{ image_id, box_idx, top_k }` → ranked cosine matches
- `GET /gallery` → enrolled entries (thumbnails + labels)
- `DELETE /gallery/{id}` → remove an entry
- `POST /enroll_image` (multipart `image`, `label`) → enroll a whole image (testing)
- `GET /health` → device + gallery size

## Smoke test

```bash
curl -F image=@elephant.jpg http://localhost:8000/detect
```
