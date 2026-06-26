"""FastAPI app: detect elephants, enroll, and search by feature similarity."""
from __future__ import annotations

import io

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError

from . import config, detection, embedding, gallery, models, profiles, store
from .imaging import to_thumb_data_url
from .schemas import (
    Box,
    CatalogItem,
    DetectResponse,
    EnrollRequest,
    EnrollResponse,
    GalleryEntry,
    MediaUploadResponse,
    Profile,
    ProfileSections,
    ProfileUpdate,
    SearchMatch,
    SearchRequest,
    SearchResponse,
)

app = FastAPI(title="Elephant Re-ID", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_origin_regex=config.ALLOWED_ORIGIN_REGEX,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded profile/story images.
app.mount("/media", StaticFiles(directory=str(config.MEDIA_DIR)), name="media")


def _read_image(raw: bytes) -> Image.Image:
    try:
        return Image.open(io.BytesIO(raw)).convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise HTTPException(status_code=400, detail="Could not read image file.")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "device": models.resolve_device(), "gallery": gallery.count()}


@app.post("/detect", response_model=DetectResponse)
async def detect(image: UploadFile = File(...)) -> DetectResponse:
    raw = await image.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Empty upload.")
    pil = _read_image(raw)
    image_id = store.save_upload(pil)
    boxes = detection.detect_elephants(pil)
    store.set_boxes(image_id, boxes)
    return DetectResponse(
        image_id=image_id,
        width=pil.width,
        height=pil.height,
        boxes=[Box(**b) for b in boxes],
    )


def _crop_or_404(image_id: str, box_idx: int) -> Image.Image:
    try:
        return store.crop(image_id, box_idx)
    except KeyError:
        raise HTTPException(status_code=404, detail="Image expired or not found. Re-upload.")
    except IndexError:
        raise HTTPException(status_code=404, detail="No such detected elephant on this image.")
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid detection box.")


@app.post("/enroll", response_model=EnrollResponse)
def enroll(req: EnrollRequest) -> EnrollResponse:
    crop = _crop_or_404(req.image_id, req.box_idx)
    emb = embedding.extract_embedding(crop)
    thumb = to_thumb_data_url(crop)
    entry = gallery.add_entry(req.label, emb, thumb)
    profiles.ensure(entry["label"])
    return EnrollResponse(
        ok=True,
        count=gallery.count(),
        entry=GalleryEntry(
            id=entry["id"],
            label=entry["label"],
            thumb=entry["thumb"],
            created_at=entry["created_at"],
        ),
    )


@app.post("/search", response_model=SearchResponse)
def search(req: SearchRequest) -> SearchResponse:
    crop = _crop_or_404(req.image_id, req.box_idx)
    emb = embedding.extract_embedding(crop)
    matches = gallery.search(emb, req.top_k)
    results = [SearchMatch(**m) for m in matches]
    return SearchResponse(
        results=results,
        best=results[0] if results else None,
        gallery_size=gallery.count(),
        query_thumb=to_thumb_data_url(crop),
    )


@app.get("/gallery", response_model=list[GalleryEntry])
def list_gallery() -> list[GalleryEntry]:
    return [GalleryEntry(**e) for e in gallery.list_entries()]


@app.delete("/gallery/{entry_id}")
def delete_gallery(entry_id: str) -> dict:
    if not gallery.delete_entry(entry_id):
        raise HTTPException(status_code=404, detail="Entry not found.")
    return {"ok": True, "count": gallery.count()}


# Enrollment via direct multipart upload (no prior /detect) — handy for testing
# and for enrolling a pre-cropped image. The whole image is used as the crop.
@app.post("/enroll_image", response_model=EnrollResponse)
async def enroll_image(
    image: UploadFile = File(...), label: str = Form(...)
) -> EnrollResponse:
    raw = await image.read()
    pil = _read_image(raw)
    emb = embedding.extract_embedding(pil)
    thumb = to_thumb_data_url(pil)
    entry = gallery.add_entry(label, emb, thumb)
    profiles.ensure(entry["label"])
    return EnrollResponse(
        ok=True,
        count=gallery.count(),
        entry=GalleryEntry(
            id=entry["id"], label=entry["label"], thumb=entry["thumb"],
            created_at=entry["created_at"],
        ),
    )


# --- profiles & catalog --------------------------------------------------
def _gallery_by_label() -> dict[str, list[dict]]:
    by: dict[str, list[dict]] = {}
    for e in gallery.list_entries():            # newest first
        by.setdefault(e["label"], []).append(e)
    return by


@app.get("/catalog", response_model=list[CatalogItem])
def catalog() -> list[CatalogItem]:
    by = _gallery_by_label()
    items: list[CatalogItem] = []
    for label, entries in by.items():
        prof = profiles.get(label) or {}
        items.append(
            CatalogItem(
                label=label,
                name=prof.get("name") or label,
                cover=entries[0]["thumb"] if entries else None,
                photo_count=len(entries),
                birth_date=prof.get("birth_date", ""),
                rescue_date=prof.get("rescue_date", ""),
                summary=prof.get("summary", ""),
            )
        )
    items.sort(key=lambda c: c.name.lower())
    return items


def _build_profile(label: str, allow_blank: bool) -> Profile:
    entries = _gallery_by_label().get(label, [])
    prof = profiles.get(label)
    if prof is None:
        if not entries and not allow_blank:
            raise HTTPException(status_code=404, detail="No such elephant.")
        prof = profiles.get_or_blank(label)
    gallery_media = [e["thumb"] for e in entries]          # base64 data URLs
    media = gallery_media + list(prof.get("media") or [])  # + uploaded story images
    sections = prof.get("sections") or {}
    return Profile(
        label=label,
        name=prof.get("name") or label,
        birth_date=prof.get("birth_date", ""),
        rescue_date=prof.get("rescue_date", ""),
        summary=prof.get("summary", ""),
        sections=ProfileSections(
            origin_story=sections.get("origin_story", ""),
            personality=sections.get("personality", ""),
            keepers_log=sections.get("keepers_log", ""),
        ),
        media=media,
        photo_count=len(entries),
        updated_at=prof.get("updated_at", ""),
    )


@app.get("/profile/{label}", response_model=Profile)
def get_profile(label: str, edit: bool = False) -> Profile:
    return _build_profile(label, allow_blank=edit)


@app.put("/profile/{label}", response_model=Profile)
def put_profile(label: str, body: ProfileUpdate) -> Profile:
    fields = body.model_dump(exclude_none=True)
    if isinstance(fields.get("sections"), dict):
        fields["sections"] = body.sections.model_dump() if body.sections else None
    profiles.upsert(label, fields)
    return _build_profile(label, allow_blank=True)


@app.post("/profile/{label}/media", response_model=MediaUploadResponse)
async def upload_profile_media(
    label: str, image: UploadFile = File(...)
) -> MediaUploadResponse:
    raw = await image.read()
    pil = _read_image(raw)             # validates it's an image
    # Re-encode to a reasonably sized JPEG to keep the media dir lean.
    pil.thumbnail((1600, 1600), Image.LANCZOS)
    import io

    buf = io.BytesIO()
    pil.save(buf, format="JPEG", quality=86)
    url = profiles.save_media_file(buf.getvalue(), ".jpg")
    profiles.add_media(label, url)
    return MediaUploadResponse(url=url)
