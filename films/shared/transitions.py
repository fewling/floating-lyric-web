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
    corner_radius: float = 20.0,
) -> np.ndarray:
    """Emit a soft rounded linear-light contact spill on a tight crop around a UI pill or bar."""
    if intensity <= 0.005:
        return plate
    import skia as sk

    h, w = plate.shape[:2]
    l, t, r, b = rect
    pad = int(round(radius * 2.4)) + 10
    cl, ct = max(0, l - pad), max(0, t - pad)
    cr, cb = min(w, r + pad), min(h, b + pad)
    if cr <= cl or cb <= ct:
        return plate
    crop = np.ascontiguousarray(plate[ct:cb, cl:cr])
    ch, cw = crop.shape[:2]
    ml, mt = float(l - cl), float(t - ct)
    mr, mb = float(r - cl), float(b - ct)
    # Render a true antialiased rounded-rect rim mask via Skia so glow hugs pills organically
    mbuf = np.zeros((ch, cw, 4), dtype=np.uint8)
    msurf = sk.Surface.MakeRasterDirect(
        sk.ImageInfo.Make(cw, ch, sk.ColorType.kRGBA_8888_ColorType, sk.AlphaType.kPremul_AlphaType),
        mbuf,
    )
    rr = sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(ml, mt, mr, mb), corner_radius, corner_radius)
    msurf.getCanvas().drawRRect(
        rr,
        sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=4.0, Color=0xFFFFFFFF),
    )
    mask = (mbuf[..., 3].astype(np.float32)) / 255.0
    lit = fx.spill(crop, mask, tokens.rgb(color_hex), radius=radius, gain=0.62 * intensity)
    out = plate.copy()
    out[ct:cb, cl:cr] = lit
    return out
