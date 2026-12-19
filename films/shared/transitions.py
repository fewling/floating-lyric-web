"""Reusable Cinetic Studio fx.py transitions for the Floating Lyrics film series."""

from __future__ import annotations

import sys
from functools import lru_cache

import numpy as np

from . import tokens

if str(tokens.CINETIC_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(tokens.CINETIC_SCRIPTS_DIR))

import fx  # noqa: E402


def bands_transition(
    plate_a: np.ndarray,
    plate_b: np.ndarray,
    t: float,
    *,
    cuts: tuple[int, ...] = (240, 520, 790),
    order: tuple[float, ...] = (0.35, 0.0, 0.18, 0.65),
    direction: int = -1,
    blur: int = 20,
) -> np.ndarray:
    """Horizontal band wipe where the active lyric band leads the transition."""
    return fx.bands(
        plate_a,
        plate_b,
        t,
        cuts=list(cuts),
        order=list(order),
        lag=0.38,
        blur=blur,
        direction=direction,
        axis="x",
    )


@lru_cache(maxsize=8)
def _radial_front(
    h: int,
    w: int,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cell: int,
    seed: int,
) -> fx.Front:
    """Build a rounded-rect distance field so a floating card blooms outward organically."""
    yy, xx = np.indices((h, w), dtype=np.float32)
    dx = np.maximum(np.abs(xx - cx) - rx, 0.0)
    dy = np.maximum(np.abs(yy - cy) - ry, 0.0)
    dist = np.hypot(dx, dy)
    return fx.Front(dist, cell=cell, jitter=0.035, seed=seed)


def stage_bloom_transition(
    plate_a: np.ndarray,
    plate_b: np.ndarray,
    t: float,
    *,
    cx: float = 960.0,
    cy: float = 550.0,
    rx: float = 280.0,
    ry: float = 120.0,
    invert: bool = False,
) -> np.ndarray:
    """Expand a floating card into the dark Fullscreen Lyric Stage (or contract to mark)
    with a crisp emerald-mint luminous rim riding the advancing edge."""
    if t <= 0.0:
        return plate_a
    if t >= 1.0:
        return plate_b
    h, w = plate_a.shape[:2]
    front = _radial_front(h, w, cx, cy, rx, ry, cell=9, seed=11)
    if not invert:
        cover, rim = front.at(t, softness=0.055, width=0.048)
        out = fx.matte(plate_a, plate_b, cover)
    else:
        # Contract from outer edges inward toward the center icon mark.
        cover, rim = front.at(1.0 - t, softness=0.055, width=0.045)
        out = fx.matte(plate_b, plate_a, cover)
    return fx.spill(out, rim, tokens.rgb("#4ADE80"), radius=38, gain=0.65)


def emerald_contact_spill(
    plate: np.ndarray,
    rect: tuple[int, int, int, int],
    intensity: float,
    *,
    color_hex: str = "#34D399",
    radius: float = 34.0,
) -> np.ndarray:
    """Emit a brief physical contact glow on a tight crop around a snapped UI pill or lyric bar."""
    if intensity <= 0.005:
        return plate
    h, w = plate.shape[:2]
    l, t, r, b = rect
    pad = int(round(radius * 2.5)) + 8
    cl, ct = max(0, l - pad), max(0, t - pad)
    cr, cb = min(w, r + pad), min(h, b + pad)
    if cr <= cl or cb <= ct:
        return plate
    crop = np.ascontiguousarray(plate[ct:cb, cl:cr])
    ch, cw = crop.shape[:2]
    ml, mt = max(0, l - cl), max(0, t - ct)
    mr, mb = min(cw, r - cl), min(ch, b - ct)
    mask = np.zeros((ch, cw), dtype=np.float32)
    bw = 6
    mask[mt : min(mb, mt + bw), ml:mr] = 1.0
    mask[max(mt, mb - bw) : mb, ml:mr] = 1.0
    mask[mt:mb, ml : min(mr, ml + bw)] = 1.0
    mask[mt:mb, max(ml, mr - bw) : mr] = 1.0
    lit = fx.spill(crop, mask, tokens.rgb(color_hex), radius=radius, gain=0.85 * intensity)
    out = plate.copy()
    out[ct:cb, cl:cr] = lit
    return out
