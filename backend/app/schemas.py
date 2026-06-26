"""Pydantic request/response schemas."""
from __future__ import annotations

from pydantic import BaseModel, Field


class Box(BaseModel):
    idx: int                # index within this detection result
    x: float                # left, original-image pixels
    y: float                # top
    w: float                # width
    h: float                # height
    conf: float             # detection confidence (0..1)


class DetectResponse(BaseModel):
    image_id: str
    width: int
    height: int
    boxes: list[Box]


class EnrollRequest(BaseModel):
    image_id: str
    box_idx: int
    label: str = Field(min_length=1, max_length=80)


class GalleryEntry(BaseModel):
    id: str
    label: str
    thumb: str              # data URL (base64 jpeg)
    created_at: str


class EnrollResponse(BaseModel):
    ok: bool
    count: int
    entry: GalleryEntry


class SearchRequest(BaseModel):
    image_id: str
    box_idx: int
    top_k: int = Field(default=5, ge=1, le=50)


class SearchMatch(BaseModel):
    id: str
    label: str
    score: float            # cosine similarity (-1..1)
    thumb: str


class SearchResponse(BaseModel):
    results: list[SearchMatch]
    best: SearchMatch | None
    gallery_size: int
    query_thumb: str        # the clicked crop, for display alongside matches


# --- profiles ------------------------------------------------------------
class CatalogItem(BaseModel):
    label: str
    name: str
    cover: str | None
    photo_count: int
    birth_date: str = ""
    rescue_date: str = ""
    summary: str = ""


class ProfileSections(BaseModel):
    origin_story: str = ""
    personality: str = ""
    keepers_log: str = ""


class Profile(BaseModel):
    label: str
    name: str
    birth_date: str = ""
    rescue_date: str = ""
    summary: str = ""
    sections: ProfileSections
    media: list[str] = Field(default_factory=list)   # combined: gallery + story images
    photo_count: int = 0
    updated_at: str = ""


class ProfileUpdate(BaseModel):
    name: str | None = None
    birth_date: str | None = None
    rescue_date: str | None = None
    summary: str | None = None
    sections: ProfileSections | None = None


class MediaUploadResponse(BaseModel):
    url: str
