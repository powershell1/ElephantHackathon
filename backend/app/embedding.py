"""MiewID-msv3 feature extraction -> L2-normalized 512-d embeddings."""
from __future__ import annotations

import numpy as np
import torch
from PIL import Image

from . import models


def _to_embedding_tensor(output) -> torch.Tensor:
    """Normalize the various shapes a custom HF model forward might return."""
    if isinstance(output, torch.Tensor):
        t = output
    elif isinstance(output, (list, tuple)):
        t = output[0]
    elif hasattr(output, "last_hidden_state"):
        t = output.last_hidden_state
    elif hasattr(output, "logits"):
        t = output.logits
    else:
        raise TypeError(f"Unexpected model output type: {type(output)}")
    if t.dim() > 2:
        t = t.reshape(t.shape[0], -1)
    return t


def extract_embedding(crop: Image.Image) -> np.ndarray:
    """RGB crop -> float32 (512,) L2-normalized embedding.

    Tries the resolved device; on CUDA OOM, retries on CPU so small GPUs
    degrade gracefully instead of crashing the request.
    """
    model = models.get_embedder()
    batch = models.preprocess(crop)

    def _run(device: str) -> np.ndarray:
        with torch.no_grad():
            out = model(batch.to(device))
        vec = _to_embedding_tensor(out)[0].detach().to("cpu").float().numpy()
        return vec

    device = models.resolve_device()
    try:
        vec = _run(device)
    except torch.cuda.OutOfMemoryError:
        torch.cuda.empty_cache()
        model.to("cpu")
        models._device = "cpu"
        vec = _run("cpu")

    norm = float(np.linalg.norm(vec))
    if norm > 0:
        vec = vec / norm
    return vec.astype(np.float32)
