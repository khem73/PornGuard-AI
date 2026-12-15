"""Guardian detection engine.

Classifies an image (or a video frame) as explicit, suggestive or safe.
Runs fully on this device with NudeNet (ONNX). No image leaves the machine.
"""

from __future__ import annotations

import hashlib
import os
import tempfile
import threading
import time
from collections import OrderedDict

import numpy as np
from PIL import Image
from nudenet import NudeDetector

# Classes that mean visible nudity.
EXPLICIT_CLASSES = {
    "FEMALE_GENITALIA_EXPOSED",
    "MALE_GENITALIA_EXPOSED",
    "ANUS_EXPOSED",
    "FEMALE_BREAST_EXPOSED",
    "BUTTOCKS_EXPOSED",
}

# Classes that mean skin-heavy or revealing content (swimwear, lingerie, soft porn).
SUGGESTIVE_CLASSES = {
    "FEMALE_GENITALIA_COVERED",
    "FEMALE_BREAST_COVERED",
    "BUTTOCKS_COVERED",
    "BELLY_EXPOSED",
}

# Sensitivity -> (explicit threshold, suggestive threshold).
# A lower threshold means more blocking.
SENSITIVITY = {
    "low": (0.45, 0.75),
    "medium": (0.30, 0.60),
    "high": (0.18, 0.45),
}

MAX_CACHE = 2000


class Detector:
    def __init__(self) -> None:
        self._model: NudeDetector | None = None
        self._lock = threading.Lock()
        self._cache: OrderedDict[str, dict] = OrderedDict()
        self._cache_lock = threading.Lock()

    @property
    def model(self) -> NudeDetector:
        if self._model is None:
            with self._lock:
                if self._model is None:
                    self._model = NudeDetector()
        return self._model

    # ---------------------------------------------------------------- public

    def classify(self, image_bytes: bytes, sensitivity: str = "medium") -> dict:
        """Return a verdict dict for one image."""
        started = time.perf_counter()
        # The sensitivity level changes the verdict, so it is part of the key.
        key = hashlib.sha256(image_bytes + b"|" + sensitivity.encode()).hexdigest()

        cached = self._cache_get(key)
        if cached is not None:
            out = dict(cached)
            out["cached"] = True
            out["ms"] = round((time.perf_counter() - started) * 1000, 1)
            return out

        labels = self._detect(image_bytes)
        verdict = self._score(labels, sensitivity)
        verdict["labels"] = labels
        verdict["cached"] = False
        verdict["ms"] = round((time.perf_counter() - started) * 1000, 1)

        self._cache_put(key, verdict)
        return verdict

    # --------------------------------------------------------------- private

    def _detect(self, image_bytes: bytes) -> list[dict]:
        """Run the model on the bytes. NudeNet wants a file path."""
        path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as fh:
                fh.write(image_bytes)
                path = fh.name
            with self._lock:
                raw = self.model.detect(path)
        finally:
            if path and os.path.exists(path):
                try:
                    os.unlink(path)
                except OSError:
                    pass

        return [
            {
                "class": item["class"],
                "score": round(float(item["score"]), 4),
                "box": [int(v) for v in item["box"]],
            }
            for item in raw
        ]

    def _score(self, labels: list[dict], sensitivity: str) -> dict:
        explicit_th, suggestive_th = SENSITIVITY.get(sensitivity, SENSITIVITY["medium"])

        best: dict[str, float] = {}
        for item in labels:
            name = item["class"]
            if name in EXPLICIT_CLASSES or name in SUGGESTIVE_CLASSES:
                best[name] = max(best.get(name, 0.0), item["score"])

        explicit_score = max(
            (best.get(name, 0.0) for name in EXPLICIT_CLASSES), default=0.0
        )

        # Suggestive score: revealing but covered content.
        covered_breast = best.get("FEMALE_BREAST_COVERED", 0.0)
        covered_genitalia = best.get("FEMALE_GENITALIA_COVERED", 0.0)
        belly = best.get("BELLY_EXPOSED", 0.0)
        suggestive_score = max(
            min(covered_breast, covered_genitalia) * 1.2,
            covered_breast * 0.85,
            belly * 0.9,
        )
        suggestive_score = round(min(suggestive_score, 1.0), 4)

        if explicit_score >= explicit_th:
            verdict = "explicit"
            score = explicit_score
        elif suggestive_score >= suggestive_th:
            verdict = "suggestive"
            score = suggestive_score
        else:
            verdict = "safe"
            score = max(explicit_score, suggestive_score)

        reasons = [
            f"{name}={value:.2f}"
            for name, value in sorted(best.items(), key=lambda kv: -kv[1])[:4]
        ]

        return {
            "verdict": verdict,
            "score": round(float(score), 4),
            "explicit_score": round(float(explicit_score), 4),
            "suggestive_score": suggestive_score,
            "sensitivity": sensitivity,
            "reasons": reasons,
        }

    def _cache_get(self, key: str) -> dict | None:
        with self._cache_lock:
            if key in self._cache:
                self._cache.move_to_end(key)
                return self._cache[key]
        return None

    def _cache_put(self, key: str, value: dict) -> None:
        with self._cache_lock:
            self._cache[key] = value
            while len(self._cache) > MAX_CACHE:
                self._cache.popitem(last=False)


def skin_ratio(image_bytes: bytes) -> float:
    """Rough share of skin-coloured pixels. Used as an extra signal."""
    try:
        img = Image.open(__import__("io").BytesIO(image_bytes)).convert("RGB")
    except Exception:
        return 0.0
    img = img.resize((64, 64))
    a = np.asarray(img).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    y = 0.299 * r + 0.587 * g + 0.114 * b
    cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b
    cr = 128 + 0.5 * r - 0.418688 * g - 0.081312 * b
    mask = (
        (cr >= 133)
        & (cr <= 173)
        & (cb >= 77)
        & (cb <= 127)
        & (y > 60)
        & ((a.max(axis=2) - a.min(axis=2)) > 10)
    )
    return round(float(mask.mean()), 4)


detector = Detector()
