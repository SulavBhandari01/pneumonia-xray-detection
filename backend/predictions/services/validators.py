from __future__ import annotations

from typing import Tuple
import numpy as np
from PIL import Image
from django.conf import settings


def _grayscale_colorfulness(arr: np.ndarray) -> float:
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    diff = np.maximum(np.abs(r - g), np.maximum(np.abs(r - b), np.abs(g - b)))
    return float(diff.mean())  # 0..255


def _channel_max_diff(arr: np.ndarray) -> float:
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    diff = np.maximum(np.abs(r - g), np.maximum(np.abs(r - b), np.abs(g - b)))
    return float(diff.max())


def _vertical_symmetry_score(gray: np.ndarray) -> float:
    # Normalize to 0..1
    g = (gray - gray.min()) / max(1e-6, (gray.max() - gray.min()))
    h, w = g.shape
    mid = w // 2
    left = g[:, :mid]
    right = g[:, w - mid:][:, ::-1]
    # Resize halves if odd width
    if left.shape[1] != right.shape[1]:
        m = min(left.shape[1], right.shape[1])
        left, right = left[:, :m], right[:, :m]
    # Pearson correlation between halves as a proxy for bilateral symmetry
    l = left.flatten(); r = right.flatten()
    l = l - l.mean(); r = r - r.mean()
    denom = (np.linalg.norm(l) * np.linalg.norm(r) + 1e-6)
    return float(np.dot(l, r) / denom)


def check_chest_xray_like(img: Image.Image) -> Tuple[bool, str]:
    """
    Heuristic guardrail to reject obviously non–chest X‑rays.

    Checks:
    - Minimum resolution
    - Portrait-ish aspect ratio
    - Near‑grayscale (low colorfulness)
    - Bilateral symmetry across the vertical axis
    - Reasonable dark/bright distribution
    """
    w, h = img.size
    min_dim = getattr(settings, 'XRAY_MIN_DIM', 320)
    if w < min_dim or h < min_dim:
        return False, f"Image is too small. Please upload a higher‑resolution chest X‑ray (≥{min_dim}px)."

    # Chest X‑rays are typically portrait; allow some tolerance
    ar = h / float(w)
    ar_min = getattr(settings, 'XRAY_MIN_ASPECT', 0.95)
    ar_max = getattr(settings, 'XRAY_MAX_ASPECT', 1.90)
    if ar < ar_min or ar > ar_max:
        return False, "Unexpected aspect ratio. Chest X‑rays are usually portrait oriented."

    rgb = img.convert("RGB")
    arr = np.asarray(rgb, dtype=np.float32)
    colorfulness = _grayscale_colorfulness(arr)
    max_diff = _channel_max_diff(arr)
    # Stricter than before but more forgiving than last pass
    if colorfulness > 2.0 or max_diff > 12.0:
        return False, "Image appears colorful. Chest X‑rays should be grayscale."

    # HSV saturation checks (more robust color test)
    r = arr[..., 0] / 255.0
    g = arr[..., 1] / 255.0
    b = arr[..., 2] / 255.0
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    sat = np.zeros_like(maxc)
    nz = maxc > 1e-6
    sat[nz] = (maxc[nz] - minc[nz]) / (maxc[nz] + 1e-6)
    mean_sat = float(np.mean(sat))
    sat_frac = float((sat > 0.02).mean())
    if mean_sat > 0.005 or sat_frac > 0.001:
        return False, "Image has noticeable color saturation. Chest X‑rays should be grayscale."

    # Symmetry on grayscale image
    gray = np.asarray(img.convert("L"), dtype=np.float32)
    symmetry = _vertical_symmetry_score(gray)
    if symmetry < 0.55:
        return False, "Image lacks bilateral symmetry typical of chest X‑rays."

    # Dark/bright distribution heuristic
    norm = (gray - gray.min()) / max(1e-6, (gray.max() - gray.min()))
    dark_frac = float((norm < 0.35).mean())
    if not (0.30 <= dark_frac <= 0.70):
        return False, "Unexpected brightness distribution. Ensure a proper chest X‑ray."

    # Border darkness (X‑rays often have darker margins)
    bw = max(4, int(w * 0.06))
    bh = max(4, int(h * 0.06))
    borders = [norm[:bh, :], norm[-bh:, :], norm[:, :bw], norm[:, -bw:]]
    border_mean = float(np.mean(np.concatenate([b.flatten() for b in borders])))
    if border_mean > 0.55:
        return False, "Borders are too bright; image may not be an X‑ray."

    # Center darkness: lungs typically darker than borders
    cx0, cx1 = int(w * 0.25), int(w * 0.75)
    cy0, cy1 = int(h * 0.20), int(h * 0.80)
    center = norm[cy0:cy1, cx0:cx1]
    center_mean = float(center.mean())
    if center_mean > border_mean + 0.02:
        return False, "Central region is unexpectedly bright; image may not be a chest X‑ray."

    return True, ""
