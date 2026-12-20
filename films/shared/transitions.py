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


# ── V6 High-Adrenaline Cinema VFX Primitives (<2ms/frame via OpenCV) ─────────
def chromatic_edge_split(rgb: np.ndarray, shift_px: float) -> np.ndarray:
    """Subtle optical RGB chromatic aberration split (R shifts right, B shifts left) on peak impact frames."""
    px = int(round(shift_px))
    if px <= 0:
        return rgb
    out = rgb.copy()
    out[:, px:, 0] = rgb[:, :-px, 0]   # Red channel right
    out[:, :-px, 2] = rgb[:, px:, 2]   # Blue channel left
    return out


def directional_motion_blur(rgb: np.ndarray, dx: float = 0.0, dy: float = 0.0) -> np.ndarray:
    """Fast 1D directional shutter motion blur along (dx, dy) in pixels."""
    import cv2

    mag = float(np.hypot(dx, dy))
    k = int(round(mag))
    if k < 3:
        return rgb
    k = min(65, k | 1)
    ker = np.zeros((k, k), dtype=np.float32)
    c = k // 2
    ux, uy = dx / mag, dy / mag
    for i in range(-c, c + 1):
        ix = int(round(c + ux * i))
        iy = int(round(c + uy * i))
        if 0 <= ix < k and 0 <= iy < k:
            ker[iy, ix] = 1.0
    s = float(ker.sum())
    if s > 0:
        ker /= s
    return cv2.filter2D(rgb, -1, ker, borderType=cv2.BORDER_REPLICATE)


def perspective_25d_swing(
    rgb: np.ndarray,
    yaw_deg: float,
    zoom: float = 1.0,
    blur_x: float = 0.0,
) -> np.ndarray:
    """True 2.5D Y-axis perspective turntable swing + spring zoom punch for dramatic hardware entrances."""
    import cv2

    if abs(yaw_deg) < 0.15 and abs(zoom - 1.0) < 0.002 and abs(blur_x) < 2.0:
        return rgb
    h, w = rgb.shape[:2]
    rad = np.deg2rad(yaw_deg)
    # Project 4 screen corners through a subtle 3D perspective camera (f = 2.4 * w)
    f = w * 2.4
    cx, cy = w * 0.5, h * 0.5
    src = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=np.float32)
    dst = []
    cos_a, sin_a = float(np.cos(rad)), float(np.sin(rad))
    for x0, y0 in src:
        x = (x0 - cx) * zoom
        y = (y0 - cy) * zoom
        xr = x * cos_a
        zr = x * sin_a
        sc = f / max(100.0, f + zr)
        dst.append([cx + xr * sc, cy + y * sc])
    M = cv2.getPerspectiveTransform(src, np.array(dst, dtype=np.float32))
    warped = cv2.warpPerspective(rgb, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(6, 9, 9))
    if abs(blur_x) >= 3.0:
        warped = directional_motion_blur(warped, dx=blur_x, dy=0.0)
    return warped


def vertical_whip_slam(
    plate_a: np.ndarray,
    plate_b: np.ndarray,
    p: float,
) -> np.ndarray:
    """Ultra-fast 6-frame vertical whip-blur + fx.coarse_cut pixel-grid polarity slam."""
    if p <= 0.0:
        return plate_a
    if p >= 1.0:
        return plate_b
    # Coarse pixel-grid snap + vertical directional shutter whip + RGB chromatic split at midpoint!
    mid = fx.coarse_cut(plate_a, plate_b, p, cell=36, origin=(960, 540), peak=0.45)
    vel = float(np.sin(np.pi * p))
    out = directional_motion_blur(mid, dx=0.0, dy=42.0 * vel)
    if vel > 0.45:
        out = chromatic_edge_split(out, shift_px=round(7.0 * vel))
    return out


def converging_shutter_slam(
    plate_a: np.ndarray,
    plate_b: np.ndarray,
    p: float,
) -> np.ndarray:
    """High-speed converging horizontal+vertical shutter bands collapsing inward onto optical center."""
    if p <= 0.0:
        return plate_a
    if p >= 1.0:
        return plate_b
    # Outer bands slam inward first, center lockup punches through cleanly on peak
    mid = fx.bands(
        plate_a,
        plate_b,
        p,
        cuts=[420, 960, 1500],
        order=[0.0, 0.28, 0.28, 0.0],
        lag=0.30,
        blur=34,
        direction=[1, 1, -1, -1],
        axis="y",
    )
    vel = float(np.sin(np.pi * p))
    if vel > 0.55:
        mid = chromatic_edge_split(mid, shift_px=round(5.0 * vel))
    return mid


def zoom_crop_plate(rgb: np.ndarray, zoom: float, cx: float = 960.0, cy: float = 540.0) -> np.ndarray:
    """Fast optical camera punch-in / breathing zoom centered at (cx, cy) without losing 1080p crispness."""
    import cv2

    if abs(zoom - 1.0) < 0.002:
        return rgb
    h, w = rgb.shape[:2]
    M = np.array(
        [
            [zoom, 0.0, cx * (1.0 - zoom)],
            [0.0, zoom, cy * (1.0 - zoom)],
        ],
        dtype=np.float32,
    )
    return cv2.warpAffine(rgb, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
