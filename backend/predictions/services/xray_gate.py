"""
Local X-ray gate: tries to load a binary model from XRAY_GATE_MODEL_PATH; if absent,
falls back to a lightweight heuristic/logistic gate to block obvious non–X-ray images.
"""

import threading
from pathlib import Path
from typing import Tuple, Union

import numpy as np
from PIL import Image
from django.conf import settings

_gate_model = None
_gate_lock = threading.Lock()


def _load_gate_model():
    global _gate_model
    if _gate_model is not None:
        return _gate_model
    # If gating disabled, skip
    if not getattr(settings, 'XRAY_GATE_ENABLED', True):
        return None
    model_path = getattr(settings, 'XRAY_GATE_MODEL_PATH', '') or ''
    if not model_path:
        return None
    model_file = Path(model_path)
    if not model_file.exists():
        return None
    with _gate_lock:
        if _gate_model is not None:
            return _gate_model
        try:
            from tensorflow.keras.models import load_model
            _gate_model = load_model(model_file, compile=False)
        except Exception:
            return None
    return _gate_model


def _prep(img: Image.Image, target: int = 224) -> np.ndarray:
    arr = img.convert('RGB').resize((target, target))
    arr = np.asarray(arr, dtype=np.float32) / 255.0
    return np.expand_dims(arr, 0)


def _heuristic_gate(img: Image.Image) -> Tuple[bool, float, str]:
    arr = np.asarray(img.convert('RGB'), dtype=np.float32)
    h, w, _ = arr.shape
    if min(h, w) < 256:
        return False, 0.0, "Too small"
    ar = h / float(w)
    if ar < 0.7 or ar > 2.5:
        return False, 0.0, "Odd aspect"

    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    diff = np.maximum(np.abs(r - g), np.maximum(np.abs(r - b), np.abs(g - b)))
    colorfulness = float(diff.mean())
    max_diff = float(diff.max())
    sat = (np.maximum(r, np.maximum(g, b)) - np.minimum(r, np.minimum(g, b))) / (np.maximum(r, np.maximum(g, b)) + 1e-6)
    mean_sat = float(sat.mean())
    sat_frac = float((sat > 0.1).mean())

    gray = np.asarray(img.convert('L'), dtype=np.float32)
    g = (gray - gray.min()) / max(1e-6, (gray.max() - gray.min()))
    mid = g.shape[1] // 2
    left = g[:, :mid]
    right = g[:, -mid:][:, ::-1]
    if left.shape[1] != right.shape[1]:
        m = min(left.shape[1], right.shape[1])
        left, right = left[:, :m], right[:, :m]
    l = left.flatten(); r = right.flatten()
    l = l - l.mean(); r = r - r.mean()
    symmetry = float(np.dot(l, r) / (np.linalg.norm(l) * np.linalg.norm(r) + 1e-6))

    score = 0.0
    score += -0.03 * colorfulness
    score += -0.01 * max_diff
    score += -2.0 * mean_sat
    score += -3.0 * sat_frac
    score += 1.0 * symmetry
    prob = 1 / (1 + np.exp(-score))
    threshold = getattr(settings, 'XRAY_GATE_THRESHOLD', 0.5)
    return prob >= threshold, float(prob), "heuristic"


def is_xray_local(img: Union[Image.Image, Path]) -> Tuple[bool, float, str]:
    model = _load_gate_model()
    # If no model and gating disabled, allow
    if model is None and not getattr(settings, 'XRAY_GATE_ENABLED', True):
        return True, 1.0, "Gate disabled"
    try:
        if model is not None:
            if isinstance(img, Path):
                with Image.open(img) as im:
                    x = _prep(im)
            else:
                x = _prep(img)
            preds = model.predict(x)
            prob = float(preds.flatten()[0]) if preds.size else 0.0
            threshold = getattr(settings, 'XRAY_GATE_THRESHOLD', 0.5)
            return prob >= threshold, prob, "local_model"
    except Exception:
        pass

    if isinstance(img, Path):
        with Image.open(img) as im:
            return _heuristic_gate(im)
    return _heuristic_gate(img)
