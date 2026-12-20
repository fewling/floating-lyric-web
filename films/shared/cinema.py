"""V2 Cinema-Grade Full-Bleed Visual Engine for Floating Lyrics Launch Film.

Built around real Cinetic Studio v3 compositor operations (fx.py & kinetic.py):
- Zero PowerPoint slide containers, zero pinned top captions, zero toy phones.
- Full-bleed dark obsidian / warm architectural studio / nocturnal concert stage worlds.
- Real optical depth-of-field blur, multi-depth parallax tiles (fx.stamp),
  glyph ink transfers (fx.Transfer), linear-light syllable bloom (fx.spill),
  and cellular advancing mattes (fx.Front.from_mask).
"""

from __future__ import annotations

import math
import sys
from functools import lru_cache

import cv2
import numpy as np
import skia as sk

from . import surfaces, tokens, typography

if str(tokens.CINETIC_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(tokens.CINETIC_SCRIPTS_DIR))

import fx  # noqa: E402
import kinetic as kt  # noqa: E402
import lettering as lt  # noqa: E402
import stage as st  # noqa: E402


# ── Pre-baked Full-Bleed Cinema Backdrops (480x270 -> 1920x1080 in ~1.2ms) ───
_MESH_BUF = np.zeros((270, 480, 4), dtype=np.uint8)
_MESH_SURF = sk.Surface.MakeRasterDirect(
    sk.ImageInfo.Make(480, 270, sk.ColorType.kRGBA_8888_ColorType, sk.AlphaType.kPremul_AlphaType),
    _MESH_BUF,
)

# Subtle animated film grain pool (8 precomputed fast uint8 masks so grain feels organic & costs <1ms)
_GRAIN_RNG = np.random.default_rng(777)
_GRAIN_UP = []
_GRAIN_DN = []
for _ in range(8):
    g = _GRAIN_RNG.integers(0, 7, size=(tokens.HEIGHT, tokens.WIDTH, 1), dtype=np.uint8)
    _GRAIN_UP.append(np.broadcast_to((g >= 5).astype(np.uint8) * 2, (tokens.HEIGHT, tokens.WIDTH, 3)).copy())
    _GRAIN_DN.append(np.broadcast_to((g <= 1).astype(np.uint8) * 2, (tokens.HEIGHT, tokens.WIDTH, 3)).copy())


def apply_cinema_grain(rgb: np.ndarray, frame: int, *, strength: int = 1) -> np.ndarray:
    """Apply subtle organic animated film grain to eliminate 8-bit banding on dark meshes."""
    idx = (frame // 2) % len(_GRAIN_UP)
    if strength <= 1:
        return cv2.subtract(cv2.add(rgb, _GRAIN_UP[idx]), _GRAIN_DN[idx])
    return cv2.subtract(cv2.add(rgb, _GRAIN_UP[idx] * strength), _GRAIN_DN[idx] * strength)


def fill_ambient_mesh(
    target: surfaces.DirectSurface,
    t: float,
    *,
    base_top: str,
    base_bot: str,
    orbs: list[tuple[float, float, float, str, float]],
) -> None:
    """Render full-bleed atmospheric lighting mesh at 480x270 and upscale smoothly to 1920x1080."""
    c = _MESH_SURF.getCanvas()
    bg = sk.GradientShader.MakeLinear(
        points=[(0.0, 0.0), (0.0, 270.0)],
        colors=[tokens.argb(base_top), tokens.argb(base_bot)],
        positions=[0.0, 1.0],
    )
    c.drawRect(sk.Rect.MakeXYWH(0, 0, 480, 270), sk.Paint(Shader=bg))
    for cx, cy, rad, col_hex, alpha in orbs:
        sh = sk.GradientShader.MakeRadial(
            center=(cx * 0.25, cy * 0.25),
            radius=rad * 0.25,
            colors=[tokens.argb(col_hex, alpha), tokens.argb(col_hex, 0.0)],
            positions=[0.0, 1.0],
        )
        c.drawRect(sk.Rect.MakeXYWH(0, 0, 480, 270), sk.Paint(Shader=sh))
    cv2.resize(_MESH_BUF, (tokens.WIDTH, tokens.HEIGHT), dst=target.buf, interpolation=cv2.INTER_LINEAR)


@lru_cache(maxsize=4)
def _studio_paper_rgba(warmth: int = 0) -> np.ndarray:
    """Pre-bake radiant full-bleed architectural warm paper studio backdrop."""
    ds = surfaces.make_surface()
    c = ds.canvas
    c.clear(tokens.argb("#F6F6F2", 1.0))
    # Sculptural skylight key from upper center-left
    key = sk.GradientShader.MakeRadial(
        center=(760.0, 180.0),
        radius=1420.0,
        colors=[tokens.argb("#FFFFFF", 0.96), tokens.argb("#F4F5F2", 0.12), tokens.argb("#E6EAE7", 0.45)],
        positions=[0.0, 0.55, 1.0],
    )
    c.drawRect(sk.Rect.MakeXYWH(0, 0, tokens.WIDTH, tokens.HEIGHT), sk.Paint(Shader=key))
    # Subtle soft sage-emerald floor bounce at lower-right
    bounce = sk.GradientShader.MakeRadial(
        center=(1580.0, 960.0),
        radius=820.0,
        colors=[tokens.argb("#DCEBE4", 0.52), tokens.argb("#DCEBE4", 0.0)],
        positions=[0.0, 1.0],
    )
    c.drawRect(sk.Rect.MakeXYWH(0, 0, tokens.WIDTH, tokens.HEIGHT), sk.Paint(Shader=bounce))
    return ds.buf.copy()


def fill_studio_paper(target: surfaces.DirectSurface) -> None:
    """Blit full-bleed architectural warm studio paper in <1ms."""
    np.copyto(target.buf, _studio_paper_rgba(0))


def draw_checkmark(canvas: sk.Canvas, cx: float, cy: float, size: float, color: int, stroke: float = 2.6) -> None:
    """Draw a crisp vector checkmark (avoids missing Unicode glyphs in system fonts)."""
    p = sk.Path()
    p.moveTo(cx - size * 0.42, cy + size * 0.02)
    p.lineTo(cx - size * 0.10, cy + size * 0.34)
    p.lineTo(cx + size * 0.46, cy - size * 0.30)
    paint = sk.Paint(
        AntiAlias=True,
        Style=sk.Paint.kStroke_Style,
        StrokeWidth=stroke,
        StrokeCap=sk.Paint.kRound_Cap,
        StrokeJoin=sk.Paint.kRound_Join,
        Color=color,
    )
    canvas.drawPath(p, paint)


@lru_cache(maxsize=16)
def _cached_soft_shadow(w_i: int, h_i: int, rad_i: int, color_hex: str, sigma_i: int, alpha_q: int) -> sk.Image:
    """Pre-render a true Gaussian photographic drop shadow once via OpenCV (~2ms once, 0.4ms blit)."""
    pad = int(math.ceil(sigma_i * 3.2)) + 8
    sw, sh = w_i + pad * 2, h_i + pad * 2
    buf = np.zeros((sh, sw, 4), dtype=np.uint8)
    surf = sk.Surface.MakeRasterDirect(
        sk.ImageInfo.Make(sw, sh, sk.ColorType.kRGBA_8888_ColorType, sk.AlphaType.kPremul_AlphaType),
        buf,
    )
    rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(pad, pad, w_i, h_i), float(rad_i), float(rad_i))
    surf.getCanvas().drawRRect(rr, sk.Paint(AntiAlias=True, Color=0xFFFFFFFF))
    alpha_f = cv2.GaussianBlur(buf[..., 3].astype(np.float32) / 255.0, (0, 0), float(sigma_i))
    alpha_f = np.clip(alpha_f * (alpha_q / 1000.0), 0.0, 1.0)
    r, g, b = tokens.rgb(color_hex)
    out = np.zeros((sh, sw, 4), dtype=np.uint8)
    # Premultiplied RGBA
    out[..., 0] = np.rint(r * alpha_f).astype(np.uint8)
    out[..., 1] = np.rint(g * alpha_f).astype(np.uint8)
    out[..., 2] = np.rint(b * alpha_f).astype(np.uint8)
    out[..., 3] = np.rint(255.0 * alpha_f).astype(np.uint8)
    return sk.Image.fromarray(out, colorType=sk.ColorType.kRGBA_8888_ColorType)


def draw_soft_shadow(
    canvas: sk.Canvas,
    x: float,
    y: float,
    w: float,
    h: float,
    radius: float,
    *,
    dy: float = 28.0,
    sigma: float = 34.0,
    color_hex: str = "#09120F",
    alpha: float = 0.28,
) -> None:
    """Draw a true silky Gaussian studio shadow (zero hard stepped rings)."""
    wi, hi, ri, si = round(w), round(h), round(radius), round(sigma)
    pad = int(math.ceil(si * 3.2)) + 8
    img = _cached_soft_shadow(wi, hi, ri, color_hex, si, round(alpha * 1000))
    canvas.drawImage(img, x - pad, y + dy - pad)


def draw_glass_card(
    canvas: sk.Canvas,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    radius: float = 34.0,
    dark: bool = True,
    alpha: float = 1.0,
    shadow_strength: float = 1.0,
    emerald_rim: float = 0.0,
) -> sk.RRect:
    """Draw an Apple/Linear sculpted frosted-glass surface with silky Gaussian shadow & specular rim."""
    rect = sk.Rect.MakeXYWH(x, y, w, h)
    rrect = sk.RRect.MakeRectXY(rect, radius, radius)

    # Silky two-layer studio shadow (ambient soft spread + tight contact grounding)
    if shadow_strength > 0.01:
        draw_soft_shadow(canvas, x, y, w, h, radius, dy=34.0, sigma=36.0, color_hex="#07100D", alpha=0.28 * shadow_strength * alpha)
        draw_soft_shadow(canvas, x, y, w, h, radius, dy=10.0, sigma=12.0, color_hex="#07100D", alpha=0.18 * shadow_strength * alpha)

    # Glass body fill
    if dark:
        fill_col = tokens.argb("#111B18", 0.94 * alpha)
    else:
        fill_col = tokens.argb("#FFFFFF", 0.94 * alpha)
    canvas.drawRRect(rrect, sk.Paint(AntiAlias=True, Color=fill_col))

    # Subtle internal skylight sheen at top of glass
    canvas.save()
    canvas.clipRRect(rrect, doAntiAlias=True)
    sheen = sk.GradientShader.MakeLinear(
        points=[(x, y), (x, y + h * 0.48)],
        colors=[tokens.argb("#FFFFFF", (0.09 if dark else 0.30) * alpha), tokens.argb("#FFFFFF", 0.0)],
        positions=[0.0, 1.0],
    )
    canvas.drawRect(rect, sk.Paint(Shader=sheen))
    canvas.restore()

    # Beveled edge rim (brighter along top edge, optional emerald charge glow)
    rim_grad = sk.GradientShader.MakeLinear(
        points=[(x, y), (x, y + h)],
        colors=[
            tokens.argb("#6EE7B7" if emerald_rim > 0.2 else "#FFFFFF", (0.26 + 0.55 * emerald_rim) * alpha),
            tokens.argb("#34D399" if emerald_rim > 0.2 else "#FFFFFF", (0.08 + 0.25 * emerald_rim) * alpha),
        ],
        positions=[0.0, 1.0],
    )
    canvas.drawRRect(
        rrect,
        sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8, Shader=rim_grad),
    )
    return rrect


# ── Beat 2: Stylized Full-Bleed App Surface Tiles (Premultiplied RGBA for fx.stamp) ──
def _make_tile_surface(w: int, h: int) -> tuple[sk.Surface, np.ndarray]:
    buf = np.zeros((h, w, 4), dtype=np.uint8)
    info = sk.ImageInfo.Make(w, h, sk.ColorType.kRGBA_8888_ColorType, sk.AlphaType.kPremul_AlphaType)
    return sk.Surface.MakeRasterDirect(info, buf), buf


@lru_cache(maxsize=1)
def build_parallax_app_tiles() -> dict[str, np.ndarray]:
    """Pre-render 4 crisp, modern, stylized full-bleed Android app tiles (premultiplied RGBA)
    for Beat 2's multi-depth fx.stamp parallax pass (zero cartoon wireframes!)."""
    tiles: dict[str, np.ndarray] = {}

    # 1. Dark Streaming Music Player Surface (760x500)
    w, h = 760, 500
    s, buf = _make_tile_surface(w, h)
    c = s.getCanvas()
    rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(0, 0, w, h), 32, 32)
    c.save()
    c.clipRRect(rr, doAntiAlias=True)
    bg = sk.GradientShader.MakeLinear(
        points=[(0, 0), (w, h)],
        colors=[tokens.argb("#121A2A"), tokens.argb("#0E1719"), tokens.argb("#152522")],
        positions=[0.0, 0.55, 1.0],
    )
    c.drawRect(sk.Rect.MakeXYWH(0, 0, w, h), sk.Paint(Shader=bg))
    # Abstract architectural album art square (deep emerald & amber bokeh spheres)
    art = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(44, 48, 250, 250), 22, 22)
    c.save()
    c.clipRRect(art, doAntiAlias=True)
    ag = sk.GradientShader.MakeLinear(
        points=[(44, 48), (294, 298)],
        colors=[tokens.argb("#1E3A5F"), tokens.argb("#0F4C3A"), tokens.argb("#0A171C")],
        positions=[0.0, 0.55, 1.0],
    )
    c.drawRect(sk.Rect.MakeXYWH(44, 48, 250, 250), sk.Paint(Shader=ag))
    c.drawCircle(210, 124, 92, sk.Paint(AntiAlias=True, Color=tokens.argb("#34D399", 0.34)))
    c.drawCircle(116, 232, 86, sk.Paint(AntiAlias=True, Color=tokens.argb("#60A5FA", 0.30)))
    c.restore()
    typography.draw_text(c, "NOW STREAMING", 328, 102, 15, tokens.argb("#6EE7B7", 0.85), tokens.FONT_SEMIBOLD, tracking=0.10)
    typography.draw_text(c, "Midnight Drive", 328, 154, 40, tokens.argb("#FFFFFF", 0.96), tokens.FONT_BOLD, tracking=-0.03)
    typography.draw_text(c, "Hana & The Drift  ·  Studio Master", 328, 194, 19, tokens.argb("#9CB4B0", 0.85), tokens.FONT_REGULAR)
    # Spectrum waveform bars
    heights = [18, 34, 52, 28, 64, 46, 32, 58, 70, 42, 26, 48, 60, 36, 22, 40, 50, 30]
    for i, bh in enumerate(heights):
        col = "#34D399" if i < 11 else "#384B4D"
        c.drawRRect(
            sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(328 + i * 20, 296 - bh, 11, bh), 5.5, 5.5),
            sk.Paint(AntiAlias=True, Color=tokens.argb(col, 0.88)),
        )
    # Bottom progress rail
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(44, 368, w - 88, 6), 3, 3), sk.Paint(Color=tokens.argb("#FFFFFF", 0.14)))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(44, 368, (w - 88) * 0.62, 6), 3, 3), sk.Paint(Color=tokens.argb("#34D399", 0.92)))
    c.drawCircle(w / 2.0, 430, 30, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF", 0.94)))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(w / 2.0 - 8, 419, 5.5, 22), 2, 2), sk.Paint(Color=tokens.argb("#0E1719")))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(w / 2.0 + 2.5, 419, 5.5, 22), 2, 2), sk.Paint(Color=tokens.argb("#0E1719")))
    c.restore()
    c.drawRRect(rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.5, Color=tokens.argb("#FFFFFF", 0.15)))
    tiles["player"] = buf.copy()

    # 2. Dark Architectural Turn-by-Turn Navigation Surface (740x520)
    w, h = 740, 520
    s, buf = _make_tile_surface(w, h)
    c = s.getCanvas()
    rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(0, 0, w, h), 32, 32)
    c.save()
    c.clipRRect(rr, doAntiAlias=True)
    c.drawRect(sk.Rect.MakeXYWH(0, 0, w, h), sk.Paint(Color=tokens.argb("#111722")))
    # Subtle urban street blocks
    block_p = sk.Paint(AntiAlias=True, Color=tokens.argb("#1A2332"))
    for bx, by, bw, bh in (
        (30, 140, 150, 120), (210, 140, 190, 120), (430, 140, 270, 110),
        (30, 290, 150, 180), (210, 290, 170, 170), (420, 280, 280, 190),
    ):
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bx, by, bw, bh), 14, 14), block_p)
    # Glowing teal navigation route
    route = sk.Path()
    route.moveTo(195, 510)
    route.lineTo(195, 276)
    route.lineTo(410, 276)
    route.lineTo(410, 120)
    c.drawPath(route, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=18, StrokeCap=sk.Paint.kRound_Cap, StrokeJoin=sk.Paint.kRound_Join, Color=tokens.argb("#38BDF8", 0.28)))
    c.drawPath(route, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=8, StrokeCap=sk.Paint.kRound_Cap, StrokeJoin=sk.Paint.kRound_Join, Color=tokens.argb("#38BDF8", 0.95)))
    c.drawCircle(195, 368, 14, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF")))
    c.drawCircle(195, 368, 8, sk.Paint(AntiAlias=True, Color=tokens.argb("#0EA5E9")))
    # Top navigation banner
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(28, 26, w - 56, 86), 22, 22), sk.Paint(AntiAlias=True, Color=tokens.argb("#0E5A42", 0.96)))
    typography.draw_text(c, "300 m", 58, 60, 26, tokens.argb("#FFFFFF"), tokens.FONT_BOLD, tnum=True)
    typography.draw_text(c, "Turn right onto Harbor Blvd", 58, 92, 18, tokens.argb("#C6F6D5"), tokens.FONT_SEMIBOLD)
    typography.draw_text(c, "12 min", w - 56, 72, 20, tokens.argb("#A7F3D0"), tokens.FONT_SEMIBOLD, align=1.0, center_y=True)
    c.restore()
    c.drawRRect(rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.5, Color=tokens.argb("#FFFFFF", 0.15)))
    tiles["maps"] = buf.copy()

    # 3. Crisp Editorial Reading Article Surface (720x500)
    w, h = 720, 500
    s, buf = _make_tile_surface(w, h)
    c = s.getCanvas()
    rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(0, 0, w, h), 32, 32)
    c.save()
    c.clipRRect(rr, doAntiAlias=True)
    c.drawRect(sk.Rect.MakeXYWH(0, 0, w, h), sk.Paint(Color=tokens.argb("#FAF9F5")))
    typography.draw_text(c, "ESSAY  ·  DESIGN & SOUND", 54, 72, 14, tokens.argb(tokens.BRAND_GREEN), tokens.FONT_SEMIBOLD, tracking=0.09)
    typography.draw_text(c, "Listening without", 54, 130, 44, tokens.argb("#18181B"), tokens.FONT_BOLD, tracking=-0.035)
    typography.draw_text(c, "losing your place.", 54, 178, 44, tokens.argb("#63636A"), tokens.FONT_BOLD, tracking=-0.035)
    # Accent pull-quote bar
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(54, 214, 5, 64), 2.5, 2.5), sk.Paint(Color=tokens.argb(tokens.BRAND_GREEN)))
    typography.draw_text(c, "Great utilities stay quietly present over the work", 76, 238, 19, tokens.argb("#27272A"), tokens.FONT_SEMIBOLD)
    typography.draw_text(c, "you are already doing, never demanding a tab switch.", 76, 266, 19, tokens.argb("#52525B"), tokens.FONT_REGULAR)
    # Clean editorial body columns
    for r_i in range(4):
        ry = 316 + r_i * 36
        rw = 590 if r_i != 3 else 410
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(54, ry, rw, 12), 6, 6), sk.Paint(Color=tokens.argb("#E4E4DF")))
    c.restore()
    c.drawRRect(rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.5, Color=tokens.argb("#000000", 0.08)))
    tiles["reader"] = buf.copy()

    # 4. Sleek Modern Messaging / Chat Surface (700x480)
    w, h = 700, 480
    s, buf = _make_tile_surface(w, h)
    c = s.getCanvas()
    rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(0, 0, w, h), 32, 32)
    c.save()
    c.clipRRect(rr, doAntiAlias=True)
    c.drawRect(sk.Rect.MakeXYWH(0, 0, w, h), sk.Paint(Color=tokens.argb("#15191C")))
    # Header bar
    c.drawRect(sk.Rect.MakeXYWH(0, 0, w, 78), sk.Paint(Color=tokens.argb("#1C2226")))
    c.drawCircle(56, 39, 18, sk.Paint(AntiAlias=True, Color=tokens.argb("#087C59")))
    typography.draw_text(c, "S", 56, 39, 18, tokens.argb("#FFFFFF"), tokens.FONT_BOLD, align=0.5, center_y=True)
    typography.draw_text(c, "Studio Group", 90, 34, 19, tokens.argb("#FFFFFF"), tokens.FONT_SEMIBOLD, center_y=True)
    typography.draw_text(c, "3 online", 90, 56, 13, tokens.argb("#6EE7B7"), tokens.FONT_REGULAR, center_y=True)
    # Incoming bubble
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(40, 110, 430, 74), 22, 22), sk.Paint(AntiAlias=True, Color=tokens.argb("#222B30")))
    typography.draw_text(c, "Wait, what is the chorus line in that", 64, 138, 17.5, tokens.argb("#E6EDF0"), tokens.FONT_REGULAR)
    typography.draw_text(c, "Korean track you sent earlier?", 64, 164, 17.5, tokens.argb("#E6EDF0"), tokens.FONT_REGULAR)
    # Outgoing emerald bubble
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(220, 212, 440, 74), 22, 22), sk.Paint(AntiAlias=True, Color=tokens.argb("#0D5C43")))
    typography.draw_text(c, "Sending it now — lyrics are floating", 244, 240, 17.5, tokens.argb("#FFFFFF"), tokens.FONT_SEMIBOLD)
    typography.draw_text(c, "right over my chat with romaja on.", 244, 266, 17.5, tokens.argb("#D1FAE5"), tokens.FONT_REGULAR)
    # Second incoming bubble
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(40, 314, 340, 58), 22, 22), sk.Paint(AntiAlias=True, Color=tokens.argb("#222B30")))
    typography.draw_text(c, "No way, installing right now.", 64, 343, 17.5, tokens.argb("#E6EDF0"), tokens.FONT_REGULAR, center_y=True)
    c.restore()
    c.drawRRect(rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.5, Color=tokens.argb("#FFFFFF", 0.14)))
    tiles["chat"] = buf.copy()

    return tiles


def draw_hero_floating_pill(
    canvas: sk.Canvas,
    cx: float,
    cy: float,
    w: float,
    h: float,
    *,
    track_label: str,
    prev_line: str,
    active_line: str,
    next_line: str,
    line_slide_dy: float = 0.0,
    progress: float = 0.42,
    t: float = 0.0,
    emerald_rim: float = 0.15,
    alpha: float = 1.0,
) -> tuple[float, float, float, float]:
    """Draw the signature sculpted Floating Lyrics glass pill centered at (cx, cy)."""
    x, y = cx - w / 2.0, cy - h / 2.0
    rrect = draw_glass_card(canvas, x, y, w, h, radius=32.0, dark=True, alpha=alpha, shadow_strength=1.25, emerald_rim=emerald_rim)

    canvas.save()
    canvas.clipRRect(rrect, doAntiAlias=True)

    # Top chrome row
    surfaces.draw_app_icon(canvas, x + 28, y + 22, 34, shadow=False)
    typography.draw_text(canvas, track_label, x + 76, y + 39, 19.0, tokens.argb("#C2D4CC", 0.92 * alpha), tokens.FONT_SEMIBOLD, center_y=True)
    # Live equalizer bars top-right
    for i in range(4):
        bh = 8 + 11 * abs(math.sin(t * (6.2 + i * 1.3) + i * 0.9))
        canvas.drawRRect(
            sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + w - 58 + i * 8, y + 48 - bh, 4.5, bh), 2.25, 2.25),
            sk.Paint(AntiAlias=True, Color=tokens.argb("#34D399", 0.92 * alpha)),
        )
    canvas.drawLine(x + 26, y + 72, x + w - 26, y + 72, sk.Paint(Color=tokens.argb("#FFFFFF", 0.09 * alpha), StrokeWidth=1.0))

    # Lyric body (clipped cleanly for crisp vertical line advance)
    body_rect = sk.Rect.MakeLTRB(x + 24, y + 78, x + w - 24, y + h - 42)
    canvas.save()
    canvas.clipRect(body_rect)
    mid_y = y + 78 + (h - 120) * 0.5 + line_slide_dy

    # Active emerald highlight pill behind current lyric
    band_l, band_t, band_r, band_b = x + 28, mid_y - 38, x + w - 28, mid_y + 38
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(band_l, band_t, band_r, band_b), 18, 18),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#34D399", 0.13 * alpha)),
    )
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(band_l + 4, band_t + 12, band_l + 10, band_b - 12), 3, 3),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.96 * alpha)),
    )

    if prev_line:
        typography.draw_text(canvas, prev_line, x + 56, mid_y - 68, 22.0, tokens.argb("#9CB2A8", 0.44 * alpha), tokens.FONT_REGULAR, center_y=True)
    typography.draw_text(canvas, active_line, x + 56, mid_y, 41.0, tokens.argb("#E6FFF3", alpha), tokens.FONT_BOLD, tracking=-0.025, center_y=True)
    if next_line:
        typography.draw_text(canvas, next_line, x + 56, mid_y + 68, 23.0, tokens.argb("#B6C8C0", 0.64 * alpha), tokens.FONT_REGULAR, center_y=True)
    canvas.restore()

    # Ultra-clean bottom progress hairline
    bar_x, bar_y, bar_w = x + 28, y + h - 22, w - 56
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bar_x, bar_y, bar_w, 4.5), 2.25, 2.25), sk.Paint(Color=tokens.argb("#FFFFFF", 0.14 * alpha)))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bar_x, bar_y, bar_w * max(0.05, min(1.0, progress)), 4.5), 2.25, 2.25), sk.Paint(Color=tokens.argb("#6EE7B7", 0.94 * alpha)))

    canvas.restore()
    return (band_l, band_t, band_r, band_b)


# ── Beat 3: Dirty-Title Cleaning via kinetic.SharedText ───────────────────────
@lru_cache(maxsize=1)
def get_dirty_title_shared() -> kt.SharedText:
    """Build kinetic.SharedText morphing noisy player title -> clean title on the exact baseline."""
    dirty = lt.shape(tokens.FONT_SEMIBOLD, "Midnight Drive (Official MV) [4K]", tracking=-0.02).place(
        40.0, 960.0, 334.8, align=0.5, center_ink=True
    )
    clean = lt.shape(tokens.FONT_SEMIBOLD, "Midnight Drive", tracking=-0.02).place(
        40.0, 960.0, dirty.baseline, align=0.5, center_ink=False
    )
    return kt.SharedText(dirty, clean, "Midnight Drive")


# ── Beat 4: fx.Transfer Ink Particles (Hangul -> Offline Pronunciation & AI Translation) ──
def _rasterize_text_alpha(
    text: str,
    size: float,
    font_path: str,
    crop_w: int,
    crop_h: int,
    x_pos: float,
    y_pos: float,
    *,
    align: float = 0.5,
    tracking: float = -0.015,
) -> np.ndarray:
    """Render a crisp single-line glyph coverage mask in [0, 1] float32 inside (crop_h, crop_w)."""
    buf = np.zeros((crop_h, crop_w, 4), dtype=np.uint8)
    info = sk.ImageInfo.Make(crop_w, crop_h, sk.ColorType.kRGBA_8888_ColorType, sk.AlphaType.kPremul_AlphaType)
    surf = sk.Surface.MakeRasterDirect(info, buf)
    typography.draw_text(
        surf.getCanvas(),
        text,
        x_pos,
        y_pos,
        size,
        tokens.argb("#FFFFFF", 1.0),
        font_path,
        align=align,
        tracking=tracking,
        center_y=True,
    )
    return (buf[..., 3].astype(np.float32)) / 255.0


@lru_cache(maxsize=1)
def build_ink_transfers() -> dict:
    """Precompute tight-crop fx.Transfer ink particle engines for Beat 4."""
    # Crop covers centered foreign lyric stack: x in [260, 1660] (w=1400), y in [250, 720] (h=470)
    cw, ch = 1400, 470
    ox, oy = 260, 250
    hangul_text = "밤하늘 아래 불빛이 번져"
    pron_text = "bam-ha-neul a-rae bul-bi-chi beon-jyeo"
    trans_text = "Beneath the night sky, city lights bloom"

    m_hangul = _rasterize_text_alpha(hangul_text, 82.0, tokens.FONT_KR_BOLD, cw, ch, cw / 2.0, 118.0, tracking=-0.02)
    m_pron = _rasterize_text_alpha(pron_text, 38.0, tokens.FONT_SEMIBOLD, cw, ch, cw / 2.0, 232.0, tracking=-0.01)
    m_trans = _rasterize_text_alpha(trans_text, 44.0, tokens.FONT_ITALIC, cw, ch, cw / 2.0, 326.0, tracking=-0.01)

    t_pron = fx.Transfer(m_hangul, m_pron, count=4200, seed=19, stagger=0.28, bend=(0, 36), spread=8)
    t_trans = fx.Transfer(m_pron, m_trans, count=3800, seed=31, stagger=0.26, bend=(0, 32), spread=7)
    return {
        "origin": (ox, oy),
        "size": (cw, ch),
        "m_hangul": m_hangul,
        "m_pron": m_pron,
        "m_trans": m_trans,
        "t_pron": t_pron,
        "t_trans": t_trans,
    }


def composite_ink_mask(
    rgb: np.ndarray,
    mask: np.ndarray,
    origin: tuple[int, int],
    color_hex: str,
    alpha: float = 1.0,
) -> np.ndarray:
    """Fast linear alpha-composite of a float32 [0,1] glyph/particle coverage mask onto RGB."""
    if alpha <= 0.005:
        return rgb
    ox, oy = origin
    ch, cw = mask.shape
    cov = (mask * alpha)[..., None]
    col = np.array(tokens.rgb(color_hex), dtype=np.float32)[None, None, :]
    patch = rgb[oy : oy + ch, ox : ox + cw].astype(np.float32)
    blended = patch * (1.0 - cov) + col * cov
    out = rgb.copy()
    out[oy : oy + ch, ox : ox + cw] = np.rint(blended).clip(0, 255).astype(np.uint8)
    return out


# ── Beat 4 & Beat 2: fx.rack Focus-Arrival Premultiplied Patches ─────────────
@lru_cache(maxsize=16)
def build_glass_pill_patch(
    label: str,
    bg_hex: str,
    text_hex: str,
    border_hex: str,
    dot_hex: str | None = None,
    size: float = 20.0,
    height: float = 52.0,
    pad_x: float = 24.0,
) -> np.ndarray:
    """Pre-render a padded premultiplied RGBA glass pill ready for fx.rack focus arrivals."""
    adv, _ = typography.measure_text(label, size, tokens.FONT_SEMIBOLD)
    dot_extra = 18.0 if dot_hex else 0.0
    pw = int(math.ceil(adv + pad_x * 2 + dot_extra))
    ph = int(math.ceil(height))
    pad = 44  # generous padding for fx.rack shift & Gaussian blur
    w, h = pw + pad * 2, ph + pad * 2
    s, buf = _make_tile_surface(w, h)
    c = s.getCanvas()
    rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(pad, pad, pw, ph), ph / 2.0, ph / 2.0)
    c.drawRRect(rr, sk.Paint(AntiAlias=True, Color=tokens.argb(bg_hex, 0.92)))
    c.drawRRect(rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.6, Color=tokens.argb(border_hex, 0.65)))
    tx = pad + pad_x
    if dot_hex:
        c.drawCircle(tx + 5, pad + ph / 2.0, 5.0, sk.Paint(AntiAlias=True, Color=tokens.argb(dot_hex, 1.0)))
        tx += 18.0
    typography.draw_text(c, label, tx, pad + ph / 2.0, size, tokens.argb(text_hex, 1.0), tokens.FONT_SEMIBOLD, center_y=True)
    return buf.copy()


@lru_cache(maxsize=8)
def build_text_patch(
    text: str,
    size: float,
    color_hex: str,
    font_path: str = tokens.FONT_BOLD,
    tracking: float = -0.03,
) -> np.ndarray:
    """Pre-render a centered, padded premultiplied RGBA text patch for fx.rack focus arrivals."""
    adv, (_, top, _, bot) = typography.measure_text(text, size, font_path, tracking=tracking)
    pad = 54
    w = int(math.ceil(adv)) + pad * 2
    h = int(math.ceil(bot - top)) + pad * 2
    s, buf = _make_tile_surface(w, h)
    typography.draw_text(
        s.getCanvas(),
        text,
        w / 2.0,
        h / 2.0,
        size,
        tokens.argb(color_hex, 1.0),
        font_path,
        align=0.5,
        tracking=tracking,
        center_y=True,
    )
    return buf.copy()


# ── Beat 5: Cellular fx.Front.from_mask Advancing Matte ──────────────────────
@lru_cache(maxsize=1)
def build_stage_eruption_front() -> fx.Front:
    """Create a refined micro-cellular fx.Front seeded directly from the active emerald bar."""
    mask = np.zeros((tokens.HEIGHT, tokens.WIDTH), dtype=np.float32)
    mask[402:442, 320:1600] = 1.0
    return fx.Front.from_mask(mask, cell=7, jitter=0.05, seed=17)


# ── Beat 6: Apple Music Sing-Grade Fullscreen Karaoke Stage with DOF + fx.spill ──
def draw_cinema_karaoke_stage(
    target: surfaces.DirectSurface,
    t: float,
    stage_t: float,
    frame: int,
    *,
    lines: list[dict],
    track_title: str = "Small Hours",
    artist: str = "Floating Lyrics · Studio",
    stage_duration: float = 7.45,
) -> np.ndarray:
    """Render ZERO-caption full-bleed concert Karaoke Stage with optical DOF blur,
    subtle 3% cinematic push-in, KaraokeInterludeDots, and fx.spill syllable linear bloom."""
    # Deep nocturnal ambient light mesh (drifting emerald, midnight teal, subtle indigo)
    orbs = [
        (460.0 + 130.0 * math.sin(stage_t * 0.42), 280.0 + 70.0 * math.cos(stage_t * 0.34), 760.0, "#105844", 0.72),
        (1460.0 - 110.0 * math.cos(stage_t * 0.38), 790.0 - 65.0 * math.sin(stage_t * 0.36), 700.0, "#172A58", 0.64),
        (980.0 + 90.0 * math.sin(stage_t * 0.55 + 1.2), 540.0 + 45.0 * math.cos(stage_t * 0.48), 540.0, "#0E4B49", 0.44),
    ]
    fill_ambient_mesh(target, t, base_top="#0A1916", base_bot="#060A0C", orbs=orbs)
    canvas = target.canvas

    # Minimal authentic /stage top chrome (ZERO PowerPoint headline!)
    surfaces.draw_app_icon(canvas, 76, 48, 44, shadow=False)
    typography.draw_text(canvas, track_title, 136, 62, 22, tokens.argb("#FFFFFF", 0.94), tokens.FONT_SEMIBOLD, center_y=True)
    typography.draw_text(canvas, artist, 136, 86, 15, tokens.argb("#9CB5AA", 0.76), tokens.FONT_REGULAR, center_y=True)

    # Top-right Pro Karaoke pill symmetrically aligned to WIDTH - 76
    mode_label = "Karaoke Mode"
    mode_adv, _ = typography.measure_text(mode_label, 15.5, tokens.FONT_SEMIBOLD)
    mode_w = mode_adv + 32.0 + 14.0
    surfaces.draw_pill(
        canvas,
        tokens.WIDTH - 76.0 - mode_w,
        52,
        mode_label,
        bg_color=tokens.argb("#113429", 0.92),
        text_color=tokens.argb("#6EE7B7", 1.0),
        border_color=tokens.argb("#34D399", 0.52),
        size=15.5,
        height=38.0,
        pad_x=16.0,
        dot_color=tokens.argb("#34D399", 1.0),
    )

    # Determine active line & smooth spring-like scroll
    active_idx = 0
    for idx, item in enumerate(lines):
        if stage_t >= item["start"]:
            active_idx = idx
    scroll_pos = float(active_idx)
    if active_idx > 0:
        dt = stage_t - lines[active_idx]["start"]
        if dt < 0.40:
            e = 1.0 - (1.0 - max(0.0, dt / 0.40)) ** 3
            scroll_pos = (active_idx - 1) + e

    # Subtle 3.2% cinematic push-in across the chorus
    cam_scale = 1.0 + 0.032 * max(0.0, min(1.0, stage_t / stage_duration))
    focal_y = 538.0
    row_gap = 158.0

    # Animated KaraokeInterludeDots lead-in cue (first 0.58s of stage before lyric 1 sweeps)
    if stage_t < 0.68:
        dot_alpha = (1.0 - st.travel(stage_t, 0.45, 0.68)) * st.arrive(stage_t, 0.0, 0.16)
        if dot_alpha > 0.02:
            for d_i in range(3):
                pulse = 0.55 + 0.45 * math.sin(stage_t * 14.0 - d_i * 0.95)
                dx = tokens.WIDTH / 2.0 + (d_i - 1) * 26.0
                r = 6.5 + 2.2 * pulse
                canvas.drawCircle(
                    dx,
                    focal_y - 122.0,
                    r,
                    sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", (0.45 + 0.55 * pulse) * dot_alpha)),
                )

    canvas.save()
    canvas.clipRect(sk.Rect.MakeLTRB(0, 125, tokens.WIDTH, 945))
    canvas.translate(tokens.WIDTH / 2.0, focal_y)
    canvas.scale(cam_scale, cam_scale)
    canvas.translate(-tokens.WIDTH / 2.0, -focal_y)

    # Track the active syllable sweep frontier in screen coordinates for real fx.spill linear bloom!
    bloom_pt: tuple[float, float] | None = None

    for idx, item in enumerate(lines):
        rel = idx - scroll_pos
        y = focal_y + rel * row_gap
        if y < 90 or y > 990:
            continue
        dist = abs(rel)
        if dist < 0.52:
            scale_t = max(0.0, 1.0 - dist * 1.2)
            sz = 76.0 + 12.0 * scale_t  # Monumental 88px active display lyric!
            typography.draw_karaoke_line(
                canvas,
                item["words"],
                stage_t,
                tokens.WIDTH / 2.0,
                y,
                sz,
                font_path=tokens.FONT_BOLD,
                unswept_alpha=0.28,
                line_alpha=1.0,
            )
            # Locate exact active syllable frontier for real fx.spill linear-light bloom
            words_tuple = tuple(w for w, _, _ in item["words"])
            _, _, segs = typography._karaoke_line_cache(tokens.FONT_BOLD, words_tuple, round(sz * 2) * 5)
            for (_, w_start, w_end), (_, (wl, wt, wr, wb)) in zip(item["words"], segs):
                if w_start <= stage_t <= w_end:
                    p = (stage_t - w_start) / max(1e-4, w_end - w_start)
                    sx = tokens.WIDTH / 2.0 + (wl + (wr - wl) * p) * cam_scale
                    sy = focal_y + (y - focal_y + (wt + wb) * 0.5) * cam_scale
                    bloom_pt = (sx, sy)
                    break
        else:
            # TRUE optical depth-of-field Gaussian blur on adjacent/far rows!
            dof_sigma = 3.2 if dist < 1.35 else 6.8
            alpha = max(0.14, 0.44 - 0.16 * (dist - 1.0)) if rel < 0 else max(0.14, 0.34 - 0.12 * (dist - 1.0))
            full_text = " ".join(w for w, _, _ in item["words"])
            typography.draw_text(
                canvas,
                full_text,
                tokens.WIDTH / 2.0,
                y,
                58.0,
                tokens.argb("#D6ECE3" if rel < 0 else "#C5DDD4", alpha),
                tokens.FONT_SEMIBOLD,
                align=0.5,
                tracking=-0.025,
                blur_sigma=dof_sigma,
            )

    canvas.restore()

    # Ultra-minimal bottom stage playback rail
    bar_w = 880.0
    bar_x = (tokens.WIDTH - bar_w) / 2.0
    bar_y = 988.0
    prog = max(0.0, min(1.0, (stage_t + 1.4) / (stage_duration + 2.4)))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bar_x, bar_y, bar_w, 4.0), 2.0, 2.0), sk.Paint(Color=tokens.argb("#FFFFFF", 0.14)))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bar_x, bar_y, bar_w * prog, 4.0), 2.0, 2.0), sk.Paint(Color=tokens.argb("#6EE7B7", 0.92)))
    canvas.drawCircle(bar_x + bar_w * prog, bar_y + 2.0, 6.5, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF")))
    sec_cur = int(15 + stage_t)
    typography.draw_text(canvas, f"0:{sec_cur:02d}", bar_x - 20, bar_y + 2.0, 14.5, tokens.argb("#9CB5AA", 0.80), tokens.FONT_SEMIBOLD, align=1.0, center_y=True, tnum=True)
    typography.draw_text(canvas, "1:08", bar_x + bar_w + 20, bar_y + 2.0, 14.5, tokens.argb("#9CB5AA", 0.65), tokens.FONT_SEMIBOLD, align=0.0, center_y=True, tnum=True)

    rgb = target.to_rgb()

    # Real fx.spill linear-light anamorphic halation gliding subtly across the active syllable!
    if bloom_pt is not None:
        bx, by = int(round(bloom_pt[0])), int(round(bloom_pt[1]))
        rx, ry = 280, 190  # > 3.5 * radius so Gaussian tail decays cleanly to 0 before crop edge
        cl, ct = max(0, bx - rx), max(0, by - ry)
        cr, cb = min(tokens.WIDTH, bx + rx), min(tokens.HEIGHT, by + ry)
        if cr > cl + 20 and cb > ct + 20:
            crop = np.ascontiguousarray(rgb[ct:cb, cl:cr])
            ch, cw = crop.shape[:2]
            yy, xx = np.indices((ch, cw), dtype=np.float32)
            dx = (xx - (bx - cl)) / 44.0
            dy = (yy - (by - ct)) / 24.0
            emitter = np.exp(-0.5 * (dx * dx + dy * dy)).astype(np.float32)
            lit = fx.spill(crop, emitter, tokens.rgb("#B9F6DE"), radius=46.0, gain=0.34)
            rgb = rgb.copy()
            rgb[ct:cb, cl:cr] = lit

    return apply_cinema_grain(rgb, frame, strength=1)


# ── Beat 7: Sculptural Brand Finale (168px Icon + Specular Sweep + Optical Center) ──
def draw_sculptural_finale(
    target: surfaces.DirectSurface,
    t: float,
    t_land: float,
    t_settled: float,
    *,
    tagline: str = "Any player. Any app. Never in your way.",
) -> np.ndarray:
    """Render the luminous studio paper finale: 168px official app mark with gentle specular
    sweep + tight-tracked 84px Floating Lyrics + Android/Google Play/web pill, 100% static after t_settled."""
    fill_studio_paper(target)
    canvas = target.canvas

    is_static = t >= t_settled
    p_icon = 1.0 if is_static else st.arrive(t, t_land, t_land + 0.42)
    p_word = 1.0 if is_static else st.arrive(t, t_land + 0.10, t_land + 0.56)
    p_pill = 1.0 if is_static else st.arrive(t, t_land + 0.22, t_land + 0.68)

    icon_sz = 168.0
    # Total visual stack height ~ 168 + 42 + 78 + 26 + 34 + 38 + 48 = 434px -> optically centered at Y=540
    top_y = (tokens.HEIGHT - 434.0) / 2.0 - 4.0
    cx = tokens.WIDTH / 2.0

    # Sculptural 168px official icon with crisp elastic spring overshoot (0.72 -> 1.07 -> 1.00) on shutter punch!
    if is_static:
        ic_scale = 1.0
        ic_dy = 0.0
    else:
        u_ic = max(0.0, min(1.0, (t - t_land) / 0.42))
        # Damped underdamped spring curve hitting ~1.07x peak around u=0.45 then settling dead-on 1.00x
        overshoot = 1.0 - math.exp(-7.5 * u_ic) * math.cos(u_ic * math.pi * 2.1)
        ic_scale = 0.72 + 0.28 * overshoot
        ic_dy = 22.0 * (1.0 - p_icon)
    ic_cy = top_y + icon_sz / 2.0 + ic_dy

    canvas.save()
    canvas.translate(cx, ic_cy)
    canvas.scale(ic_scale, ic_scale)
    # Silky Gaussian two-layer studio shadow beneath official squircle (zero hard edges!)
    rad = icon_sz * 0.235
    draw_soft_shadow(canvas, -icon_sz / 2.0, -icon_sz / 2.0, icon_sz, icon_sz, rad, dy=22.0, sigma=24.0, color_hex="#1E3A5F", alpha=0.26 * p_icon)
    draw_soft_shadow(canvas, -icon_sz / 2.0, -icon_sz / 2.0, icon_sz, icon_sz, rad, dy=7.0, sigma=8.0, color_hex="#0F172A", alpha=0.14 * p_icon)
    surfaces.draw_app_icon(canvas, -icon_sz / 2.0, -icon_sz / 2.0, icon_sz, shadow=False)

    # Gentle diagonal specular light sheen sweeping across icon BEFORE t_settled (strictly 0 once static!)
    if not is_static and t_land + 0.18 < t < t_settled - 0.05:
        sw_p = st.travel(t, t_land + 0.18, t_settled - 0.05, power=1.8)
        rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(-icon_sz / 2.0, -icon_sz / 2.0, icon_sz, icon_sz), rad, rad)
        canvas.save()
        canvas.clipRRect(rr, doAntiAlias=True)
        sx = -icon_sz * 1.1 + sw_p * icon_sz * 2.2
        sh = sk.GradientShader.MakeLinear(
            points=[(sx - 44, -icon_sz / 2), (sx + 44, icon_sz / 2)],
            colors=[tokens.argb("#FFFFFF", 0.0), tokens.argb("#FFFFFF", 0.38 * math.sin(math.pi * sw_p)), tokens.argb("#FFFFFF", 0.0)],
            positions=[0.0, 0.5, 1.0],
        )
        canvas.drawRect(sk.Rect.MakeXYWH(-icon_sz / 2.0, -icon_sz / 2.0, icon_sz, icon_sz), sk.Paint(Shader=sh))
        canvas.restore()
    canvas.restore()

    # Tight-tracked 84px "Floating Lyrics" wordmark
    if p_word > 0.01:
        blur_w = 0.0 if is_static else 4.5 * (1.0 - p_word)
        typography.draw_text(
            canvas,
            "Floating Lyrics",
            cx,
            top_y + icon_sz + 76.0 + 16.0 * (1.0 - p_word),
            84.0,
            tokens.argb(tokens.INK, p_word),
            tokens.FONT_BOLD,
            align=0.5,
            tracking=-0.038,
            center_y=True,
            blur_sigma=blur_w,
        )
        typography.draw_text(
            canvas,
            tagline,
            cx,
            top_y + icon_sz + 148.0 + 14.0 * (1.0 - p_word),
            33.0,
            tokens.argb(tokens.MUTED, 0.94 * p_word),
            tokens.FONT_REGULAR,
            align=0.5,
            tracking=-0.016,
            center_y=True,
        )

    # Clean unified Android · Google Play · floating-lyrics.web.app pill
    if p_pill > 0.01:
        pill_label = "Android  ·  Google Play  ·  floating-lyrics.web.app"
        adv, _ = typography.measure_text(pill_label, 19.0, tokens.FONT_SEMIBOLD)
        pw = adv + 52.0 + 16.0
        px = cx - pw / 2.0
        py = top_y + icon_sz + 206.0 + 12.0 * (1.0 - p_pill)
        surfaces.draw_pill(
            canvas,
            px,
            py,
            pill_label,
            bg_color=tokens.argb(tokens.INK, p_pill),
            text_color=tokens.argb(tokens.WHITE, p_pill),
            size=19.0,
            pad_x=26.0,
            height=48.0,
            dot_color=tokens.argb(tokens.ICON_NOTE_GREEN, p_pill),
        )

    return target.to_rgb()


# ── V3 Beat 1: Recognizable Music Player Ecosystem Pills ─────────────────────
PLAYER_ECOSYSTEM = [
    ("Spotify", "#1DB954", "bars"),
    ("YouTube Music", "#FF2D46", "play"),
    ("Apple Music", "#FA4D6C", "note"),
    ("SoundCloud", "#FF6B1A", "wave"),
    ("Tidal", "#F1F5F9", "diamond"),
    ("Local FLAC / MP3", "#2DD4BF", "disc"),
]


def _draw_player_glyph(canvas: sk.Canvas, cx: float, cy: float, kind: str, color_hex: str, alpha: float) -> None:
    """Draw a clean geometric music-app color glyph (distinct, crisp, zero copyrighted bitmaps)."""
    col = tokens.argb(color_hex, alpha)
    if kind == "bars":
        # 3 gentle curved acoustic arcs inside emerald disc
        canvas.drawCircle(cx, cy, 13.0, sk.Paint(AntiAlias=True, Color=col))
        p = sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.0, StrokeCap=sk.Paint.kRound_Cap, Color=tokens.argb("#07150C", alpha))
        for dy, r_w in ((-3.5, 7.0), (0.5, 5.5), (4.2, 4.0)):
            arc = sk.Path()
            arc.moveTo(cx - r_w, cy + dy + 1.0)
            arc.quadTo(cx, cy + dy - 2.2, cx + r_w, cy + dy + 1.0)
            canvas.drawPath(arc, p)
    elif kind == "play":
        canvas.drawCircle(cx, cy, 13.0, sk.Paint(AntiAlias=True, Color=col))
        canvas.drawCircle(cx, cy, 8.8, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.4, Color=tokens.argb("#FFFFFF", 0.85 * alpha)))
        tri = sk.Path()
        tri.moveTo(cx - 2.8, cy - 4.4)
        tri.lineTo(cx + 4.8, cy)
        tri.lineTo(cx - 2.8, cy + 4.4)
        tri.close()
        canvas.drawPath(tri, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF", alpha)))
    elif kind == "note":
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(cx - 12.5, cy - 12.5, 25.0, 25.0), 6.5, 6.5), sk.Paint(AntiAlias=True, Color=col))
        wp = sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF", alpha))
        canvas.drawCircle(cx - 3.2, cy + 4.8, 3.0, wp)
        canvas.drawCircle(cx + 4.4, cy + 3.4, 3.0, wp)
        canvas.drawRect(sk.Rect.MakeXYWH(cx - 1.2, cy - 6.0, 2.0, 10.8), wp)
        canvas.drawRect(sk.Rect.MakeXYWH(cx + 6.4, cy - 7.4, 2.0, 10.8), wp)
        canvas.drawRect(sk.Rect.MakeXYWH(cx - 1.2, cy - 7.4, 9.6, 2.6), wp)
    elif kind == "wave":
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(cx - 12.5, cy - 12.5, 25.0, 25.0), 6.5, 6.5), sk.Paint(AntiAlias=True, Color=col))
        wp = sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF", alpha))
        for i, bh in enumerate((6, 11, 14, 10, 7)):
            canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(cx - 8.5 + i * 3.8, cy + 6.5 - bh, 2.3, bh), 1.1, 1.1), wp)
    elif kind == "diamond":
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(cx - 12.5, cy - 12.5, 25.0, 25.0), 6.5, 6.5), sk.Paint(AntiAlias=True, Color=tokens.argb("#1E242B", alpha)))
        wp = sk.Paint(AntiAlias=True, Color=col)
        for dx, dy in ((-5.5, -2.5), (0.0, -2.5), (5.5, -2.5), (0.0, 3.2)):
            d = sk.Path()
            d.moveTo(cx + dx, cy + dy - 2.6)
            d.lineTo(cx + dx + 2.6, cy + dy)
            d.lineTo(cx + dx, cy + dy + 2.6)
            d.lineTo(cx + dx - 2.6, cy + dy)
            d.close()
            canvas.drawPath(d, wp)
    else:
        canvas.drawCircle(cx, cy, 13.0, sk.Paint(AntiAlias=True, Color=col))
        canvas.drawCircle(cx, cy, 4.2, sk.Paint(AntiAlias=True, Color=tokens.argb("#071917", alpha)))


def draw_player_ecosystem_row(
    canvas: sk.Canvas,
    t: float,
    y_center: float,
    *,
    start_t: float = 0.20,
    step_s: float = 0.2325,  # exact 129 BPM eighth/half-beat rhythmic snap!
) -> None:
    """Render two crisp centered rows of recognizable Android music player pills snapping on beat."""
    rows = [PLAYER_ECOSYSTEM[:3], PLAYER_ECOSYSTEM[3:]]
    pill_h = 54.0
    gap_x = 18.0
    gap_y = 18.0
    global_idx = 0

    for r_i, row in enumerate(rows):
        widths = []
        for name, _, _ in row:
            adv, _ = typography.measure_text(name, 22.0, tokens.FONT_SEMIBOLD)
            widths.append(adv + 76.0)
        total_w = sum(widths) + gap_x * (len(row) - 1)
        cur_x = (tokens.WIDTH - total_w) / 2.0
        ry = y_center + (r_i - 0.5) * (pill_h + gap_y)

        for (name, accent_hex, kind), pw in zip(row, widths):
            t_in = start_t + global_idx * step_s
            global_idx += 1
            if t < t_in - 0.01:
                cur_x += pw + gap_x
                continue
            p = st.arrive(t, t_in, t_in + 0.18)
            dy = 16.0 * (1.0 - p)
            # Brief bright highlight flash right when each player snaps on beat
            hit_glow = max(0.0, 1.0 - (t - t_in) / 0.28) if t >= t_in else 0.0
            rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(cur_x, ry - pill_h / 2.0 + dy, pw, pill_h), pill_h / 2.0, pill_h / 2.0)
            canvas.drawRRect(rr, sk.Paint(AntiAlias=True, Color=tokens.argb("#121D1A", 0.94 * p)))
            canvas.drawRRect(
                rr,
                sk.Paint(
                    AntiAlias=True,
                    Style=sk.Paint.kStroke_Style,
                    StrokeWidth=1.6 + 1.0 * hit_glow,
                    Color=tokens.argb(accent_hex, (0.42 + 0.55 * hit_glow) * p),
                ),
            )
            _draw_player_glyph(canvas, cur_x + 28.0, ry + dy, kind, accent_hex, p)
            typography.draw_text(
                canvas,
                name,
                cur_x + 52.0,
                ry + dy,
                22.0,
                tokens.argb("#F3FAF6", p),
                tokens.FONT_SEMIBOLD,
                center_y=True,
            )
            cur_x += pw + gap_x


# ── V3 Beat 2: Photoreal Obsidian-Titanium Android Hardware + Live Mobile Apps ──
def _draw_mobile_chat_app(canvas: sk.Canvas, x: float, y: float, w: float, h: float, local_t: float) -> None:
    """Real dark-mode Android messaging app with active live scrolling + typing composer."""
    canvas.drawRect(sk.Rect.MakeXYWH(x, y, w, h), sk.Paint(Color=tokens.argb("#0E1316")))

    # Chat app top bar (below status bar at y+46)
    canvas.drawRect(sk.Rect.MakeXYWH(x, y + 44, w, 58), sk.Paint(Color=tokens.argb("#151C21")))
    canvas.drawCircle(x + 36, y + 73, 17, sk.Paint(AntiAlias=True, Color=tokens.argb("#0D7A58")))
    typography.draw_text(canvas, "M", x + 36, y + 73, 16, tokens.argb("#FFFFFF"), tokens.FONT_BOLD, align=0.5, center_y=True)
    typography.draw_text(canvas, "Maya", x + 64, y + 66, 17, tokens.argb("#F4F8F6"), tokens.FONT_SEMIBOLD, center_y=True)
    typography.draw_text(canvas, "Active now", x + 64, y + 85, 12, tokens.argb("#6EE7B7"), tokens.FONT_REGULAR, center_y=True)
    canvas.drawLine(x, y + 102, x + w, y + 102, sk.Paint(Color=tokens.argb("#FFFFFF", 0.06), StrokeWidth=1.0))

    # Scrolling message thread (scrolls gently upward as user reads/types)
    scroll_dy = -34.0 * st.travel(local_t, 0.35, 2.05, power=1.6)
    canvas.save()
    canvas.clipRect(sk.Rect.MakeLTRB(x, y + 104, x + w, y + h - 252))
    canvas.translate(0.0, scroll_dy)

    msgs = [
        (False, 224, "Are we still on for tonight?", "9:38"),
        (True, 260, "Yes! Just finished the mix.", "9:39"),
        (False, 286, "Send me that track you played", "9:39"),
        (False, 250, "the chorus was stuck in my head", "9:40"),
        (True, 294, "Listening right now on Spotify", "9:40"),
        (False, 236, "Wait how do you remember all", "9:41"),
        (False, 194, "the words already haha", "9:41"),
    ]
    my = y + 230.0  # Starts cleanly below the compact slim floating lyric strip!
    for is_me, bw, text, ts in msgs:
        bx = (x + w - bw - 16) if is_me else (x + 16)
        bg = "#0C5A41" if is_me else "#1C242A"
        fg = "#FFFFFF" if is_me else "#E4ECEF"
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bx, my, bw, 46), 18, 18), sk.Paint(AntiAlias=True, Color=tokens.argb(bg)))
        typography.draw_text(canvas, text, bx + 16, my + 23, 14.5, tokens.argb(fg), tokens.FONT_REGULAR, center_y=True)
        my += 56.0
    canvas.restore()

    # Active reply composer bar + sleek dark Android keyboard (proving real live phone usage!)
    comp_y = y + h - 248
    canvas.drawRect(sk.Rect.MakeXYWH(x, comp_y, w, 248), sk.Paint(Color=tokens.argb("#11171B")))
    canvas.drawLine(x, comp_y, x + w, comp_y, sk.Paint(Color=tokens.argb("#FFFFFF", 0.08), StrokeWidth=1.0))
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 14, comp_y + 10, w - 74, 42), 21, 21),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#1B2329")),
    )
    full_reply = "Floating Lyrics! Zero app switching"
    n_chars = min(len(full_reply), max(4, int(local_t * 16.5)))
    typed = full_reply[:n_chars]
    adv, _ = typography.measure_text(typed, 14.5, tokens.FONT_REGULAR)
    typography.draw_text(canvas, typed, x + 30, comp_y + 31, 14.5, tokens.argb("#F0F6F3"), tokens.FONT_REGULAR, center_y=True)
    # Crisp blinking text caret
    if int(local_t * 4) % 2 == 0:
        canvas.drawRect(sk.Rect.MakeXYWH(x + 32 + adv, comp_y + 21, 2.0, 20.0), sk.Paint(Color=tokens.argb("#34D399")))
    # Send button circle
    canvas.drawCircle(x + w - 34, comp_y + 31, 18, sk.Paint(AntiAlias=True, Color=tokens.argb("#10A37F")))
    send_tri = sk.Path()
    send_tri.moveTo(x + w - 39, comp_y + 25)
    send_tri.lineTo(x + w - 26, comp_y + 31)
    send_tri.lineTo(x + w - 39, comp_y + 37)
    send_tri.close()
    canvas.drawPath(send_tri, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF")))

    # Minimalist dark Gboard-style key grid (4 clean rows, highlighting tapped key rhythmically!)
    rows_keys = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
    active_key_idx = n_chars % 10
    ky = comp_y + 66
    for r_i, keys_str in enumerate(rows_keys):
        nk = len(keys_str)
        kw = (w - 24 - (nk - 1) * 5) / nk
        start_x = x + 12 + (r_i * 12)
        if r_i == 2:
            start_x = x + 46
            kw = (w - 92 - (nk - 1) * 5) / nk
        for k_i, ch in enumerate(keys_str):
            kx = start_x + k_i * (kw + 5)
            pressed = (r_i == (n_chars % 3)) and (k_i == active_key_idx % nk)
            kcol = "#2E463F" if pressed else "#1E262C"
            canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(kx, ky, kw, 34), 6, 6), sk.Paint(AntiAlias=True, Color=tokens.argb(kcol)))
            typography.draw_text(canvas, ch, kx + kw / 2.0, ky + 17, 14, tokens.argb("#DCE5E8"), tokens.FONT_REGULAR, align=0.5, center_y=True)
        ky += 42
    # Space bar row
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 92, ky, w - 184, 34), 8, 8), sk.Paint(AntiAlias=True, Color=tokens.argb("#1E262C")))


def _draw_mobile_maps_app(canvas: sk.Canvas, x: float, y: float, w: float, h: float, local_t: float) -> None:
    """Real dark-mode Android turn-by-turn navigation screen with green top turn banner."""
    canvas.drawRect(sk.Rect.MakeXYWH(x, y, w, h), sk.Paint(Color=tokens.argb("#101720")))

    # Subtle scrolling urban map blocks & avenues
    map_drift = local_t * 36.0
    canvas.save()
    canvas.clipRect(sk.Rect.MakeXYWH(x, y, w, h))
    blk = sk.Paint(AntiAlias=True, Color=tokens.argb("#182230"))
    for row_i in range(-1, 8):
        by = y + row_i * 145.0 + (map_drift % 145.0)
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 14, by, 140, 110), 12, 12), blk)
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 196, by + 18, 192, 102), 12, 12), blk)
    # Cross avenue highlight
    canvas.drawRect(sk.Rect.MakeXYWH(x, y + 412 + (map_drift % 145.0) * 0.25, w, 26), sk.Paint(Color=tokens.argb("#202D3E")))

    # Glowing blue-teal GPS navigation route
    route = sk.Path()
    route.moveTo(x + 174, y + h - 80)
    route.lineTo(x + 174, y + 425)
    route.lineTo(x + w - 20, y + 425)
    canvas.drawPath(route, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=20, StrokeCap=sk.Paint.kRound_Cap, StrokeJoin=sk.Paint.kRound_Join, Color=tokens.argb("#38BDF8", 0.25)))
    canvas.drawPath(route, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=9, StrokeCap=sk.Paint.kRound_Cap, StrokeJoin=sk.Paint.kRound_Join, Color=tokens.argb("#38BDF8", 0.96)))

    # Live GPS navigation chevron puck moving smoothly along route
    puck_y = y + 610 - local_t * 32.0
    canvas.drawCircle(x + 174, puck_y, 24, sk.Paint(AntiAlias=True, Color=tokens.argb("#38BDF8", 0.22)))
    canvas.drawCircle(x + 174, puck_y, 13, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF")))
    canvas.drawCircle(x + 174, puck_y, 8, sk.Paint(AntiAlias=True, Color=tokens.argb("#0284C7")))

    # Green top turn-by-turn navigation banner (y+52..y+148 — why the lyric bar glides neatly below it!)
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 14, y + 52, w - 28, 92), 20, 20),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#0B6347", 0.97)),
    )
    # Turn-right arrow icon
    ap = sk.Path()
    ap.moveTo(x + 42, y + 118)
    ap.lineTo(x + 42, y + 86)
    ap.lineTo(x + 64, y + 86)
    canvas.drawPath(ap, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=4.5, StrokeCap=sk.Paint.kRound_Cap, StrokeJoin=sk.Paint.kRound_Join, Color=tokens.argb("#FFFFFF")))
    typography.draw_text(canvas, "200 m", x + 84, y + 84, 24, tokens.argb("#FFFFFF"), tokens.FONT_BOLD, center_y=True, tnum=True)
    typography.draw_text(canvas, "Turn right on Harbor Blvd", x + 84, y + 116, 15.5, tokens.argb("#C6F6D5"), tokens.FONT_SEMIBOLD, center_y=True)

    # Bottom ETA navigation sheet
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 14, y + h - 116, w - 28, 86), 24, 24),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#151E28", 0.96)),
    )
    typography.draw_text(canvas, "11 min", x + 36, y + h - 82, 23, tokens.argb("#6EE7B7"), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(canvas, "4.2 km  ·  9:52 arrival", x + 36, y + h - 52, 13.5, tokens.argb("#9CB0C0"), tokens.FONT_REGULAR, center_y=True)
    surfaces.draw_pill(canvas, x + w - 102, y + h - 92, "Exit", bg_color=tokens.argb("#991B1B"), text_color=tokens.argb("#FEE2E2"), size=14.0, height=36.0, pad_x=18.0)
    canvas.restore()


def _draw_mobile_article_app(canvas: sk.Canvas, x: float, y: float, w: float, h: float, local_t: float) -> None:
    """Bright editorial article app actively scrolling smoothly underneath the compact dark lyric bar."""
    canvas.drawRect(sk.Rect.MakeXYWH(x, y, w, h), sk.Paint(Color=tokens.argb("#FAF9F5")))

    scroll_dy = -110.0 * st.travel(local_t, 0.15, 2.0, power=1.4)
    canvas.save()
    canvas.clipRect(sk.Rect.MakeLTRB(x, y + 48, x + w, y + h - 20))
    canvas.translate(0.0, scroll_dy)

    ay = y + 178.0  # Starts cleanly below the compact top floating strip!
    typography.draw_text(canvas, "DESIGN  ·  5 MIN READ", x + 26, ay, 11.5, tokens.argb(tokens.BRAND_GREEN), tokens.FONT_SEMIBOLD, tracking=0.09)
    typography.draw_text(canvas, "Staying in flow", x + 26, ay + 40, 32, tokens.argb("#18181B"), tokens.FONT_BOLD, tracking=-0.035)
    typography.draw_text(canvas, "while the music plays.", x + 26, ay + 76, 32, tokens.argb("#63636A"), tokens.FONT_BOLD, tracking=-0.035)

    # Subtle editorial banner card
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 26, ay + 106, w - 52, 132), 18, 18), sk.Paint(AntiAlias=True, Color=tokens.argb("#E4ECE7")))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 44, ay + 128, 4, 88), 2, 2), sk.Paint(Color=tokens.argb(tokens.BRAND_GREEN)))
    typography.draw_text(canvas, "The best mobile tools stay", x + 62, ay + 150, 17, tokens.argb("#1E2924"), tokens.FONT_SEMIBOLD)
    typography.draw_text(canvas, "lightweight, calm, and out", x + 62, ay + 176, 17, tokens.argb("#1E2924"), tokens.FONT_SEMIBOLD)
    typography.draw_text(canvas, "of the way of your hands.", x + 62, ay + 202, 17, tokens.argb("#475650"), tokens.FONT_REGULAR)

    # Real readable article paragraphs + clean rhythm lines
    paras = [
        "Switching back and forth between your",
        "music player and your messages breaks",
        "concentration every single chorus.",
        "",
        "A translucent lyric strip anchored cleanly",
        "to your playback keeps every verse close",
        "without stealing screen space from maps,",
        "notes, or the conversation in front of you.",
    ]
    py = ay + 274.0
    for line in paras:
        if line:
            typography.draw_text(canvas, line, x + 26, py, 15.5, tokens.argb("#343438"), tokens.FONT_REGULAR)
        py += 26.0
    for extra in range(5):
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 26, py + extra * 28, w - 52 - (extra % 2) * 44, 10), 5, 5), sk.Paint(Color=tokens.argb("#E5E5DF")))
    canvas.restore()


def draw_compact_mobile_lyric_strip(
    canvas: sk.Canvas,
    x: float,
    y: float,
    w: float,
    *,
    source_name: str = "Spotify",
    source_color: str = "#1DB954",
    active_line: str = "A little light comes drifting through",
    next_line: str = "We take the long way home tonight",
    line_slide_dy: float = 0.0,
    t: float = 0.0,
    drag_touch_p: float = 0.0,
    alpha: float = 1.0,
) -> tuple[float, float, float, float]:
    """Ultra-slim, low-profile translucent Floating Lyrics strip (~98px tall) proving minimal disruption."""
    h = 98.0
    rect = sk.Rect.MakeXYWH(x, y, w, h)
    rrect = sk.RRect.MakeRectXY(rect, 20.0, 20.0)

    # Crisp elevation shadow so it clearly FLOATS over the Android app underneath
    draw_soft_shadow(canvas, x, y, w, h, 20.0, dy=12.0, sigma=14.0, color_hex="#050A08", alpha=0.34 * alpha)

    # Translucent frosted dark-glass pill
    canvas.drawRRect(rrect, sk.Paint(AntiAlias=True, Color=tokens.argb("#0E1A17", 0.90 * alpha)))
    rim_col = "#6EE7B7" if drag_touch_p > 0.1 else "#FFFFFF"
    canvas.drawRRect(
        rrect,
        sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.4, Color=tokens.argb(rim_col, (0.22 + 0.50 * drag_touch_p) * alpha)),
    )

    canvas.save()
    canvas.clipRRect(rrect, doAntiAlias=True)

    # Ultra-slim source bar (16px icon + player badge + Small Hours + tiny EQ bars)
    surfaces.draw_app_icon(canvas, x + 12, y + 10, 18, shadow=False)
    canvas.drawCircle(x + 40, y + 19, 3.8, sk.Paint(AntiAlias=True, Color=tokens.argb(source_color, alpha)))
    typography.draw_text(canvas, f"{source_name}  ·  Small Hours", x + 50, y + 19, 11.5, tokens.argb("#B8CEC4", 0.92 * alpha), tokens.FONT_SEMIBOLD, center_y=True)
    # Mini drag handle center-top + 3 micro audio bars right
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + w / 2.0 - 16, y + 5, 32, 3), 1.5, 1.5), sk.Paint(Color=tokens.argb("#FFFFFF", (0.25 + 0.45 * drag_touch_p) * alpha)))
    for i in range(3):
        bh = 4 + 6 * abs(math.sin(t * (6.5 + i * 1.4) + i))
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + w - 28 + i * 5.5, y + 23 - bh, 3.0, bh), 1.5, 1.5), sk.Paint(Color=tokens.argb("#34D399", 0.92 * alpha)))

    # Active lyric line + subtle next preview (clipped cleanly)
    canvas.save()
    canvas.clipRect(sk.Rect.MakeLTRB(x + 10, y + 32, x + w - 10, y + h - 6))
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 12, y + 40 + line_slide_dy, 3.5, 24), 1.75, 1.75),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", alpha)),
    )
    typography.draw_text(canvas, active_line, x + 24, y + 52 + line_slide_dy, 18.5, tokens.argb("#EAFFF5", alpha), tokens.FONT_BOLD, tracking=-0.02, center_y=True)
    typography.draw_text(canvas, next_line, x + 24, y + 78 + line_slide_dy, 12.5, tokens.argb("#A5BDB3", 0.62 * alpha), tokens.FONT_REGULAR, center_y=True)
    canvas.restore()
    canvas.restore()

    # Delicate translucent fingertip touch-ripple while gliding aside in Maps!
    if drag_touch_p > 0.02:
        tx, ty = x + w * 0.78, y + h * 0.52
        canvas.drawCircle(tx, ty, 24.0 + 10.0 * (1.0 - drag_touch_p), sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF", 0.22 * drag_touch_p)))
        canvas.drawCircle(tx, ty, 14.0, sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.35 * drag_touch_p)))
        canvas.drawCircle(
            tx, ty, 24.0 + 10.0 * (1.0 - drag_touch_p),
            sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.5, Color=tokens.argb("#FFFFFF", 0.55 * drag_touch_p)),
        )

    return (x, y, x + w, y + h)


def draw_sculptural_android_phone(
    canvas: sk.Canvas,
    cx: float,
    cy: float,
    *,
    w: float = 424.0,
    h: float = 906.0,
    app_from: int = 0,
    app_to: int = 0,
    swipe_p: float = 0.0,
    app_local_t: float = 0.0,
    overlay_y_rel: float = 112.0,
    overlay_alpha: float = 1.0,
    overlay_source: tuple[str, str] = ("Spotify", "#1DB954"),
    active_line: str = "A little light comes drifting through",
    next_line: str = "We take the long way home tonight",
    line_slide_dy: float = 0.0,
    drag_touch_p: float = 0.0,
    t: float = 0.0,
) -> tuple[float, float, float, float]:
    """Render an Apple-keynote-grade obsidian-titanium Android phone with live app UI
    and an unobtrusive compact Floating Lyrics strip floating smoothly over top."""
    x, y = cx - w / 2.0, cy - h / 2.0
    outer_r = 56.0
    outer_rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x, y, w, h), outer_r, outer_r)

    # Grounded silky two-layer studio shadow
    draw_soft_shadow(canvas, x, y, w, h, outer_r, dy=36.0, sigma=42.0, color_hex="#020605", alpha=0.58)
    draw_soft_shadow(canvas, x, y, w, h, outer_r, dy=12.0, sigma=14.0, color_hex="#020605", alpha=0.40)

    # Physical titanium side hardware buttons (volume rocker + power button on right rail)
    btn_p = sk.Paint(AntiAlias=True, Color=tokens.argb("#444C4A"))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + w - 1, y + 190, 4.5, 92), 2.2, 2.2), btn_p)
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + w - 1, y + 312, 4.5, 56), 2.2, 2.2), btn_p)

    # Brushed dark obsidian-titanium metallic chassis gradient
    frame_grad = sk.GradientShader.MakeLinear(
        points=[(x, y), (x + w, y + h)],
        colors=[tokens.argb("#57615E"), tokens.argb("#232928"), tokens.argb("#3E4745"), tokens.argb("#181D1C"), tokens.argb("#5E6865")],
        positions=[0.0, 0.24, 0.52, 0.78, 1.0],
    )
    canvas.drawRRect(outer_rr, sk.Paint(AntiAlias=True, Shader=frame_grad))

    # Crisp metallic outer specular rim highlight
    rim_grad = sk.GradientShader.MakeLinear(
        points=[(x, y), (x + w * 0.8, y + h)],
        colors=[tokens.argb("#FFFFFF", 0.34), tokens.argb("#FFFFFF", 0.08), tokens.argb("#6EE7B7", 0.16)],
        positions=[0.0, 0.55, 1.0],
    )
    canvas.drawRRect(outer_rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8, Shader=rim_grad))

    # Recessed matte-black glass bezel
    bezel_pad = 5.0
    bz_rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + bezel_pad, y + bezel_pad, w - 2 * bezel_pad, h - 2 * bezel_pad), 51.0, 51.0)
    canvas.drawRRect(bz_rr, sk.Paint(AntiAlias=True, Color=tokens.argb("#080B0B")))

    # Live OLED screen area
    spad = 12.0
    sx, sy, sw, sh = x + spad, y + spad, w - 2 * spad, h - 2 * spad
    scr_rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx, sy, sw, sh), 44.0, 44.0)

    def _draw_app(mode: int, ax: float, lt_s: float) -> None:
        if mode == 0:
            _draw_mobile_chat_app(canvas, ax, sy, sw, sh, lt_s)
        elif mode == 1:
            _draw_mobile_maps_app(canvas, ax, sy, sw, sh, lt_s)
        else:
            _draw_mobile_article_app(canvas, ax, sy, sw, sh, lt_s)

    canvas.save()
    canvas.clipRRect(scr_rr, doAntiAlias=True)

    # Render live app UI + inertial horizontal Android gesture swipe!
    if app_from == app_to or swipe_p <= 0.0:
        _draw_app(app_from, sx, app_local_t)
        light_status = (app_from == 2)
    elif swipe_p >= 1.0:
        _draw_app(app_to, sx, app_local_t)
        light_status = (app_to == 2)
    else:
        dx = -sw * swipe_p
        _draw_app(app_from, sx + dx, 1.8)
        _draw_app(app_to, sx + sw + dx, 0.0)
        light_status = (app_to == 2 and swipe_p > 0.5)

    # Authentic Android status bar (9:41 left, 5G + signal + battery right, auto-contrast!)
    sb_col = "#18181B" if light_status else "#F4F8F6"
    typography.draw_text(canvas, "9:41", sx + 28, sy + 24, 14.0, tokens.argb(sb_col, 0.94), tokens.FONT_SEMIBOLD, center_y=True, tnum=True)
    # Top-center punch-hole selfie camera with subtle optical lens glint
    canvas.drawCircle(sx + sw / 2.0, sy + 22, 7.5, sk.Paint(AntiAlias=True, Color=tokens.argb("#050707")))
    canvas.drawCircle(sx + sw / 2.0 - 2.0, sy + 20, 2.0, sk.Paint(AntiAlias=True, Color=tokens.argb("#3B82F6", 0.35)))
    # 5G + signal bars + battery pill
    typography.draw_text(canvas, "5G", sx + sw - 74, sy + 24, 12.0, tokens.argb(sb_col, 0.88), tokens.FONT_SEMIBOLD, align=1.0, center_y=True)
    for bi in range(4):
        bh = 4.0 + bi * 2.4
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw - 68 + bi * 4.2, sy + 29 - bh, 2.6, bh), 1, 1), sk.Paint(Color=tokens.argb(sb_col, 0.90)))
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw - 46, sy + 18, 22, 11.5), 3.0, 3.0),
        sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.4, Color=tokens.argb(sb_col, 0.82)),
    )
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw - 43.5, sy + 20.5, 16, 6.5), 1.5, 1.5), sk.Paint(Color=tokens.argb(sb_col, 0.90)))

    # Bottom Android gesture nav pill (slides right visibly during app switch!)
    pill_dx = 44.0 * math.sin(math.pi * swipe_p) if 0.0 < swipe_p < 1.0 else 0.0
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw / 2.0 - 54 + pill_dx, sy + sh - 13, 108, 4.5), 2.25, 2.25),
        sk.Paint(AntiAlias=True, Color=tokens.argb(sb_col, 0.65)),
    )

    # Compact, ultra-slim translucent Floating Lyrics strip floating over the live app!
    strip_rect = (sx + 14, sy + overlay_y_rel, sx + sw - 14, sy + overlay_y_rel + 98.0)
    if overlay_alpha > 0.02:
        strip_rect = draw_compact_mobile_lyric_strip(
            canvas,
            sx + 14.0,
            sy + overlay_y_rel,
            sw - 28.0,
            source_name=overlay_source[0],
            source_color=overlay_source[1],
            active_line=active_line,
            next_line=next_line,
            line_slide_dy=line_slide_dy,
            t=t,
            drag_touch_p=drag_touch_p,
            alpha=overlay_alpha,
        )

    canvas.restore()

    # Subtle recessed OLED glass inner rim
    canvas.drawRRect(scr_rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.2, Color=tokens.argb("#FFFFFF", 0.10)))
    return strip_rect


# ── V5 Beat 4: Multi-Script Light-Prism AI Translation (Japanese -> Korean fx.Transfer, Accuracy-Fixed!) ──
@lru_cache(maxsize=1)
def build_multiscript_ink_transfers() -> dict:
    """Precompute tight-crop masks & fx.Transfer glyph particle morphs for V5 Beat 4:
    Japanese ('夜風が窓を叩く') -> Korean ('밤하늘 아래 불빛이 번져') + Built-in AI English translation
    on the exact optical baseline (NO dropped Offline Pronunciation / romaji / BYOK)."""
    cw, ch = 1480, 400
    ox, oy = 220, 294

    jp_lyric = "夜風が窓を叩く"
    jp_trans = "A night breeze taps the glass"

    kr_lyric = "밤하늘 아래 불빛이 번져"
    kr_trans = "Beneath the night sky, city lights bloom"

    m_jp = _rasterize_text_alpha(jp_lyric, 94.0, tokens.FONT_JP_BOLD, cw, ch, cw / 2.0, 114.0, tracking=0.02)
    m_jp_trans = _rasterize_text_alpha(jp_trans, 48.0, tokens.FONT_ITALIC, cw, ch, cw / 2.0, 276.0, tracking=-0.01)

    m_kr = _rasterize_text_alpha(kr_lyric, 88.0, tokens.FONT_KR_BOLD, cw, ch, cw / 2.0, 114.0, tracking=-0.02)
    m_kr_trans = _rasterize_text_alpha(kr_trans, 48.0, tokens.FONT_ITALIC, cw, ch, cw / 2.0, 276.0, tracking=-0.01)

    t_jp_to_kr = fx.Transfer(m_jp, m_kr, count=5000, seed=23, stagger=0.25, bend=(0, -28), spread=9)
    t_trans_morph = fx.Transfer(m_jp_trans, m_kr_trans, count=3400, seed=53, stagger=0.22, bend=(0, 18), spread=6)

    return {
        "origin": (ox, oy),
        "size": (cw, ch),
        "m_jp": m_jp,
        "m_jp_trans": m_jp_trans,
        "m_kr": m_kr,
        "m_kr_trans": m_kr_trans,
        "t_jp_to_kr": t_jp_to_kr,
        "t_trans_morph": t_trans_morph,
    }


def apply_glass_prism_beam(
    rgb: np.ndarray,
    beam_x: float,
    y_top: int,
    y_bot: int,
    intensity: float,
) -> np.ndarray:
    """Apply a luminous vertical emerald-cyan glass-prism scan beam with real fx.spill linear light."""
    if intensity <= 0.01:
        return rgb
    h, w = rgb.shape[:2]
    bx = int(round(beam_x))
    rx = 180  # > 3.5 * radius so Gaussian bloom decays cleanly to zero inside crop
    cl, cr = max(0, bx - rx), min(w, bx + rx)
    ct, cb = max(0, y_top - 90), min(h, y_bot + 90)
    if cr <= cl + 10 or cb <= ct + 10:
        return rgb

    crop = np.ascontiguousarray(rgb[ct:cb, cl:cr])
    ch, cw = crop.shape[:2]
    yy, xx = np.indices((ch, cw), dtype=np.float32)

    # Vertical soft fade at top & bottom ends of the glass prism blade (full-bleed if y_top <= 4)
    if y_top <= 4 and y_bot >= h - 4:
        vy = np.ones((ch, cw), dtype=np.float32)
    else:
        vy = np.clip(np.minimum((yy - (y_top - ct)) / 48.0, ((y_bot - ct) - yy) / 48.0), 0.0, 1.0)
    dx = xx - (beam_x - cl)
    # Razor core + subtle asymmetric refractive trailing tail behind beam
    core = np.exp(-0.5 * (dx / 3.2) ** 2) * vy
    trail = np.where(dx <= 0.0, np.exp(-0.5 * (dx / 26.0) ** 2), np.exp(-0.5 * (dx / 9.0) ** 2)) * vy * 0.42
    emitter = np.clip(core + trail, 0.0, 1.0).astype(np.float32)

    # Real linear-light emerald prism spill
    lit = fx.spill(crop, emitter, tokens.rgb("#4ADE80"), radius=42.0, gain=0.72 * intensity)
    # Crisp bright white-mint specular core filament
    filament = (core * 0.92 * intensity)[..., None]
    core_col = np.array([232.0, 255.0, 246.0], dtype=np.float32)[None, None, :]
    lit = np.rint(lit.astype(np.float32) * (1.0 - filament) + core_col * filament).clip(0, 255).astype(np.uint8)

    out = rgb.copy()
    out[ct:cb, cl:cr] = lit
    return out


# ── V4 Beat 5: Dynamic-Palette Multi-Angle Karaoke Stage + Landscape Standby Phone ──
def _lerp_hex(hex_a: str, hex_b: str, u: float) -> str:
    u = max(0.0, min(1.0, u))
    ra, ga, ba = tokens.rgb(hex_a)
    rb, gb, bb = tokens.rgb(hex_b)
    r = round(ra + (rb - ra) * u)
    g = round(ga + (gb - ga) * u)
    b = round(ba + (bb - ba) * u)
    return f"#{r:02X}{g:02X}{b:02X}"


def draw_v4_karaoke_stage(
    target: surfaces.DirectSurface,
    t: float,
    stage_t: float,
    frame: int,
    *,
    lines: list[dict],
    track_title: str = "Small Hours",
    artist: str = "Floating Lyrics  ·  Studio",
    stage_duration: float = 5.4,
    palette_shift: float = 0.0,
    flat_line_mode: bool = False,
    compare_pill_alpha: float = 0.0,
    compare_is_karaoke: bool = False,
    compare_flip_glow: float = 0.0,
    show_beat_dots: bool = False,
    punch_zoom: float = 1.0,
) -> np.ndarray:
    """Render V4 full-bleed Karaoke Stage:
    - Zero persistent 'Word-synced' / 'AI synced' status pills in stage top bar (PR #394).
    - Dynamic concert palette shifting from deep emerald -> midnight indigo + violet/amber rim!
    - 1.05x active-word optical scale lift + fx.spill halation + optional Beat 5A Line->Word Aha! toggle."""
    # Dynamic concert lighting mesh (breaks monochrome green into vibrant concert indigo/violet/amber!)
    top_bg = _lerp_hex("#0A1916", "#0D1022", palette_shift)
    bot_bg = _lerp_hex("#060A0C", "#070710", palette_shift)
    orb1_col = _lerp_hex("#105E47", "#3B267D", palette_shift)
    orb2_col = _lerp_hex("#172C5C", "#8C3B74", palette_shift)
    orb3_col = _lerp_hex("#0E504E", "#B45309", palette_shift)
    orb3_a = 0.42 + 0.14 * palette_shift

    orbs = [
        (430.0 + 140.0 * math.sin(stage_t * 0.65), 270.0 + 75.0 * math.cos(stage_t * 0.52), 820.0, orb1_col, 0.76),
        (1490.0 - 125.0 * math.cos(stage_t * 0.58), 780.0 - 70.0 * math.sin(stage_t * 0.54), 760.0, orb2_col, 0.68),
        (1040.0 + 130.0 * math.sin(stage_t * 0.80 + 1.0), 500.0 + 60.0 * math.cos(stage_t * 0.72), 620.0, orb3_col, orb3_a),
    ]
    fill_ambient_mesh(target, t, base_top=top_bg, base_bot=bot_bg, orbs=orbs)
    canvas = target.canvas

    # Clean authentic /stage top chrome (strictly NO persistent Word-synced / AI synced pills!)
    surfaces.draw_app_icon(canvas, 76, 48, 44, shadow=False)
    typography.draw_text(canvas, track_title, 136, 62, 22, tokens.argb("#FFFFFF", 0.95), tokens.FONT_SEMIBOLD, center_y=True)
    typography.draw_text(canvas, artist, 136, 86, 15, tokens.argb("#A9BDB5", 0.78), tokens.FONT_REGULAR, center_y=True)

    mode_label = "Karaoke Mode"
    mode_adv, _ = typography.measure_text(mode_label, 15.5, tokens.FONT_SEMIBOLD)
    mode_w = mode_adv + 32.0 + 14.0
    surfaces.draw_pill(
        canvas,
        tokens.WIDTH - 76.0 - mode_w,
        52,
        mode_label,
        bg_color=tokens.argb(_lerp_hex("#113429", "#24193E", palette_shift), 0.92),
        text_color=tokens.argb(_lerp_hex("#6EE7B7", "#E9D5FF", palette_shift * 0.55), 1.0),
        border_color=tokens.argb(_lerp_hex("#34D399", "#A78BFA", palette_shift * 0.65), 0.55),
        size=15.5,
        height=38.0,
        pad_x=16.0,
        dot_color=tokens.argb(_lerp_hex("#34D399", "#F59E0B", palette_shift * 0.45), 1.0),
    )

    # Beat 5A temporary editorial A/B comparison toggle pill (dissolves cleanly before Beat 5B!)
    cmp_rect = None
    if compare_pill_alpha > 0.02:
        c_lbl = "Word-by-word Karaoke" if compare_is_karaoke else "Standard line sync"
        c_adv, _ = typography.measure_text(c_lbl, 21.0, tokens.FONT_SEMIBOLD)
        cw = c_adv + 68.0
        cx_l = (tokens.WIDTH - cw) / 2.0
        cy_t = 178.0
        c_bg = "#114433" if compare_is_karaoke else "#222A2D"
        c_fg = "#A7F3D0" if compare_is_karaoke else "#A1B0B5"
        c_bd = "#34D399" if compare_is_karaoke else "#FFFFFF"
        c_dot = "#34D399" if compare_is_karaoke else "#64748B"
        cmp_rect = surfaces.draw_pill(
            canvas,
            cx_l,
            cy_t,
            c_lbl,
            bg_color=tokens.argb(c_bg, 0.95 * compare_pill_alpha),
            text_color=tokens.argb(c_fg, compare_pill_alpha),
            border_color=tokens.argb(c_bd, (0.78 if compare_is_karaoke else 0.18) * compare_pill_alpha),
            size=21.0,
            height=50.0,
            pad_x=26.0,
            dot_color=tokens.argb(c_dot, compare_pill_alpha),
        )

    # Determine active line & crisp spring scroll
    active_idx = 0
    for idx, item in enumerate(lines):
        if stage_t >= item["start"]:
            active_idx = idx
    scroll_pos = float(active_idx)
    if active_idx > 0:
        dt = stage_t - lines[active_idx]["start"]
        if dt < 0.34:
            e = 1.0 - (1.0 - max(0.0, dt / 0.34)) ** 3
            scroll_pos = (active_idx - 1) + e

    cam_scale = (1.0 + 0.038 * max(0.0, min(1.0, stage_t / max(0.1, stage_duration)))) * punch_zoom
    focal_y = 542.0
    row_gap = 160.0

    canvas.save()
    canvas.clipRect(sk.Rect.MakeLTRB(0, 130, tokens.WIDTH, 945))
    canvas.translate(tokens.WIDTH / 2.0, focal_y)
    canvas.scale(cam_scale, cam_scale)
    canvas.translate(-tokens.WIDTH / 2.0, -focal_y)

    bloom_pt: tuple[float, float] | None = None
    active_word_box: tuple[float, float, float] | None = None

    for idx, item in enumerate(lines):
        rel = idx - scroll_pos
        y = focal_y + rel * row_gap
        if y < 90 or y > 990:
            continue
        dist = abs(rel)
        if dist < 0.52:
            scale_t = max(0.0, 1.0 - dist * 1.2)
            sz = 78.0 + 12.0 * scale_t  # Monumental 90px display lyric!
            use_flat = flat_line_mode and (idx == 0)
            typography.draw_karaoke_line(
                canvas,
                item["words"],
                stage_t,
                tokens.WIDTH / 2.0,
                y,
                sz,
                font_path=tokens.FONT_BOLD,
                unswept_alpha=0.28,
                line_alpha=1.0,
                word_scale_lift=0.065,
                flat_line_mode=use_flat,
            )
            if not use_flat:
                words_tuple = tuple(w for w, _, _ in item["words"])
                _, _, segs = typography._karaoke_line_cache(tokens.FONT_BOLD, words_tuple, round(sz * 2) * 5)
                for (_, w_start, w_end), (_, (wl, wt, wr, wb)) in zip(item["words"], segs):
                    if w_start <= stage_t <= w_end:
                        p = (stage_t - w_start) / max(1e-4, w_end - w_start)
                        sx = tokens.WIDTH / 2.0 + (wl + (wr - wl) * p) * cam_scale
                        sy = focal_y + (y - focal_y + (wt + wb) * 0.5) * cam_scale
                        bloom_pt = (sx, sy)
                        active_word_box = (tokens.WIDTH / 2.0 + (wl + wr) * 0.5, y + wb + 34.0, p)
                        break
        else:
            dof_sigma = 3.2 if dist < 1.35 else 6.8
            alpha = max(0.14, 0.42 - 0.16 * (dist - 1.0)) if rel < 0 else max(0.14, 0.32 - 0.12 * (dist - 1.0))
            full_text = " ".join(w for w, _, _ in item["words"])
            typography.draw_text(
                canvas,
                full_text,
                tokens.WIDTH / 2.0,
                y,
                58.0,
                tokens.argb("#DCE8F2" if palette_shift > 0.4 else "#D6ECE3", alpha),
                tokens.FONT_SEMIBOLD,
                align=0.5,
                tracking=-0.025,
                blur_sigma=dof_sigma,
            )

    # Beat 5A live rhythmic syllable/beat pulse dots right beneath the currently sung word!
    if show_beat_dots and active_word_box is not None:
        wcx, wy, wp = active_word_box
        for d_i in range(3):
            pulse = 0.45 + 0.55 * math.sin(wp * math.pi * 2.0 - d_i * 0.9)
            rad = 5.5 + 3.0 * max(0.0, pulse)
            canvas.drawCircle(
                wcx + (d_i - 1) * 22.0,
                wy,
                rad,
                sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.55 + 0.45 * max(0.0, pulse))),
            )

    canvas.restore()

    # Minimal bottom playback rail
    bar_w = 880.0
    bar_x = (tokens.WIDTH - bar_w) / 2.0
    bar_y = 988.0
    prog = max(0.0, min(1.0, (stage_t + 1.2) / (stage_duration + 2.0)))
    rail_col = _lerp_hex("#6EE7B7", "#C084FC", palette_shift * 0.55)
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bar_x, bar_y, bar_w, 4.0), 2.0, 2.0), sk.Paint(Color=tokens.argb("#FFFFFF", 0.14)))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bar_x, bar_y, bar_w * prog, 4.0), 2.0, 2.0), sk.Paint(Color=tokens.argb(rail_col, 0.94)))
    canvas.drawCircle(bar_x + bar_w * prog, bar_y + 2.0, 6.5, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF")))
    sec_cur = int(15 + stage_t)
    typography.draw_text(canvas, f"0:{sec_cur:02d}", bar_x - 20, bar_y + 2.0, 14.5, tokens.argb("#A9BDB5", 0.80), tokens.FONT_SEMIBOLD, align=1.0, center_y=True, tnum=True)
    typography.draw_text(canvas, "1:08", bar_x + bar_w + 20, bar_y + 2.0, 14.5, tokens.argb("#A9BDB5", 0.65), tokens.FONT_SEMIBOLD, align=0.0, center_y=True, tnum=True)

    rgb = target.to_rgb()

    # Real fx.spill linear-light anamorphic halation gliding across the active sung syllable!
    if bloom_pt is not None:
        bx, by = int(round(bloom_pt[0])), int(round(bloom_pt[1]))
        rx, ry = 280, 190
        cl, ct = max(0, bx - rx), max(0, by - ry)
        cr, cb = min(tokens.WIDTH, bx + rx), min(tokens.HEIGHT, by + ry)
        if cr > cl + 20 and cb > ct + 20:
            crop = np.ascontiguousarray(rgb[ct:cb, cl:cr])
            ch, cw = crop.shape[:2]
            yy, xx = np.indices((ch, cw), dtype=np.float32)
            dx = (xx - (bx - cl)) / 44.0
            dy = (yy - (by - ct)) / 24.0
            emitter = np.exp(-0.5 * (dx * dx + dy * dy)).astype(np.float32)
            bloom_hex = _lerp_hex("#B9F6DE", "#FDE68A", palette_shift * 0.48)
            lit = fx.spill(crop, emitter, tokens.rgb(bloom_hex), radius=46.0, gain=0.38)
            rgb = rgb.copy()
            rgb[ct:cb, cl:cr] = lit

    # Crisp emerald fx.spill flash on Beat 5A Line -> Word toggle flip!
    if cmp_rect is not None and compare_flip_glow > 0.02:
        from . import transitions as _tr
        rgb = _tr.emerald_contact_spill(rgb, tuple(round(v) for v in cmp_rect), compare_flip_glow, radius=32.0, corner_radius=25.0)

    return apply_cinema_grain(rgb, frame, strength=1)


def draw_landscape_android_phone_stage(
    target: surfaces.DirectSurface,
    t: float,
    stage_t: float,
    frame: int,
    *,
    lines: list[dict],
    pull_p: float = 1.0,
    text_p: float = 1.0,
) -> np.ndarray:
    """Render V4 Beat 5C: Dramatic pull-back framing the live vibrant Karaoke Stage inside
    the sculptural obsidian-titanium Android phone rotated horizontally in Landscape Standby / Desk Mode,
    with real colored screen-light reflection spilling onto the dark studio desk surface below!"""
    # Deep atmospheric nocturnal studio backdrop with indigo + emerald + warm concert rim orbs
    orbs = [
        (560.0 + 70.0 * math.sin(stage_t * 0.6), 440.0, 760.0, "#2E236C", 0.62),
        (1360.0 - 65.0 * math.cos(stage_t * 0.55), 500.0, 740.0, "#0F5947", 0.56),
        (960.0, 620.0, 640.0, "#7C2D63", 0.42),
    ]
    fill_ambient_mesh(target, t, base_top="#080A14", base_bot="#05060A", orbs=orbs)
    c = target.canvas

    # Sleek reflective dark studio desk surface horizon (y = 852..1080)
    desk_y = 846.0
    desk_grad = sk.GradientShader.MakeLinear(
        points=[(0.0, desk_y), (0.0, tokens.HEIGHT)],
        colors=[tokens.argb("#141926", 0.96), tokens.argb("#07090F", 1.0)],
        positions=[0.0, 1.0],
    )
    c.drawRect(sk.Rect.MakeLTRB(0.0, desk_y, tokens.WIDTH, tokens.HEIGHT), sk.Paint(Shader=desk_grad))
    c.drawLine(0.0, desk_y, tokens.WIDTH, desk_y, sk.Paint(Color=tokens.argb("#FFFFFF", 0.08), StrokeWidth=1.2))

    # Colored ambient screen light spilling & reflecting realistically onto the desk surface!
    ref_a = max(0.0, min(1.0, pull_p))
    if ref_a > 0.05:
        for rx, rrad, rcol, ra in (
            (690.0, 420.0, "#6366F1", 0.44),
            (960.0, 480.0, "#34D399", 0.40),
            (1240.0, 400.0, "#C084FC", 0.36),
            (1160.0, 260.0, "#F59E0B", 0.24),
        ):
            rsh = sk.GradientShader.MakeRadial(
                center=(rx, desk_y + 24.0),
                radius=rrad,
                colors=[tokens.argb(rcol, ra * ref_a), tokens.argb(rcol, 0.0)],
                positions=[0.0, 1.0],
            )
            c.save()
            c.clipRect(sk.Rect.MakeLTRB(0.0, desk_y, tokens.WIDTH, tokens.HEIGHT))
            c.scale(1.0, 0.36)
            c.drawCircle(rx, (desk_y + 24.0) / 0.36, rrad, sk.Paint(Shader=rsh))
            c.restore()
        # Subtle luminous specular reflection of the horizontal phone's bottom rim on the desk
        edge_sh = sk.GradientShader.MakeLinear(
            points=[(420.0, desk_y + 4.0), (1500.0, desk_y + 4.0)],
            colors=[
                tokens.argb("#6366F1", 0.0),
                tokens.argb("#818CF8", 0.38 * ref_a),
                tokens.argb("#6EE7B7", 0.48 * ref_a),
                tokens.argb("#C084FC", 0.34 * ref_a),
                tokens.argb("#C084FC", 0.0),
            ],
            positions=[0.0, 0.22, 0.50, 0.78, 1.0],
        )
        c.drawRect(sk.Rect.MakeXYWH(420.0, desk_y + 1.0, 1080.0, 5.0), sk.Paint(Shader=edge_sh))

    # Smooth cinematic camera pull-back transform (1.72x full-screen zoom -> 1.0x sculptural desk framing!)
    pw, ph = 1152.0, 540.0
    pcx, pcy = tokens.WIDTH / 2.0, 576.0
    cam_zoom = st.mix(1.72, 1.0, pull_p)
    cam_cy = st.mix(540.0, pcy, pull_p)

    c.save()
    c.translate(pcx, cam_cy)
    c.scale(cam_zoom, cam_zoom)
    c.translate(-pcx, -pcy)

    px, py = pcx - pw / 2.0, pcy - ph / 2.0
    outer_r = 58.0
    outer_rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(px, py, pw, ph), outer_r, outer_r)

    # Grounded desk contact shadow beneath the horizontal titanium phone
    draw_soft_shadow(c, px, py, pw, ph, outer_r, dy=26.0, sigma=32.0, color_hex="#020308", alpha=0.68 * ref_a)
    draw_soft_shadow(c, px, py, pw, ph, outer_r, dy=8.0, sigma=10.0, color_hex="#020308", alpha=0.55 * ref_a)

    # Physical titanium side buttons along top edge of horizontal chassis
    btn_p = sk.Paint(AntiAlias=True, Color=tokens.argb("#4C555B"))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(px + 220, py - 3.5, 96, 4.5), 2.2, 2.2), btn_p)
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(px + 344, py - 3.5, 58, 4.5), 2.2, 2.2), btn_p)

    # Brushed obsidian-titanium metallic horizontal frame
    frame_grad = sk.GradientShader.MakeLinear(
        points=[(px, py), (px + pw, py + ph)],
        colors=[tokens.argb("#646E75"), tokens.argb("#252B31"), tokens.argb("#454E56"), tokens.argb("#191E23"), tokens.argb("#67727A")],
        positions=[0.0, 0.25, 0.52, 0.78, 1.0],
    )
    c.drawRRect(outer_rr, sk.Paint(AntiAlias=True, Shader=frame_grad))
    rim_grad = sk.GradientShader.MakeLinear(
        points=[(px, py), (px + pw, py + ph)],
        colors=[tokens.argb("#FFFFFF", 0.38), tokens.argb("#A78BFA", 0.16), tokens.argb("#6EE7B7", 0.24)],
        positions=[0.0, 0.5, 1.0],
    )
    c.drawRRect(outer_rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8, Shader=rim_grad))

    # Recessed matte-black bezel + crisp rounded landscape OLED screen
    bz_rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(px + 5, py + 5, pw - 10, ph - 10), 53.0, 53.0)
    c.drawRRect(bz_rr, sk.Paint(AntiAlias=True, Color=tokens.argb("#07090D")))

    spad = 13.0
    sx, sy, sw, sh = px + spad, py + spad, pw - 2 * spad, ph - 2 * spad
    scr_rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx, sy, sw, sh), 45.0, 45.0)

    c.save()
    c.clipRRect(scr_rr, doAntiAlias=True)

    # Vibrant multi-color concert OLED gradient mesh inside the horizontal phone
    scr_bg = sk.GradientShader.MakeLinear(
        points=[(sx, sy), (sx + sw, sy + sh)],
        colors=[tokens.argb("#121633"), tokens.argb("#0B1A20"), tokens.argb("#1C132D")],
        positions=[0.0, 0.52, 1.0],
    )
    c.drawRect(sk.Rect.MakeXYWH(sx, sy, sw, sh), sk.Paint(Shader=scr_bg))
    for ox, oy, orad, ocol, oa in (
        (sx + sw * 0.26 + 50 * math.sin(stage_t * 0.8), sy + sh * 0.30, 380.0, "#4F46E5", 0.42),
        (sx + sw * 0.76 - 45 * math.cos(stage_t * 0.7), sy + sh * 0.72, 360.0, "#10B981", 0.36),
        (sx + sw * 0.54, sy + sh * 0.48, 300.0, "#C026D3", 0.24),
        (sx + sw * 0.82, sy + sh * 0.24, 240.0, "#D97706", 0.24),
    ):
        osh = sk.GradientShader.MakeRadial(center=(ox, oy), radius=orad, colors=[tokens.argb(ocol, oa), tokens.argb(ocol, 0.0)], positions=[0.0, 1.0])
        c.drawRect(sk.Rect.MakeXYWH(sx, sy, sw, sh), sk.Paint(Shader=osh))

    # Clean minimal stage chrome inside Landscape Standby Phone (NO Word-synced / AI synced pills!)
    surfaces.draw_app_icon(c, sx + 48, sy + 28, 34, shadow=False)
    typography.draw_text(c, "Small Hours", sx + 94, sy + 39, 17.5, tokens.argb("#FFFFFF", 0.94), tokens.FONT_SEMIBOLD, center_y=True)
    typography.draw_text(c, "Floating Lyrics  ·  Standby Stage", sx + 94, sy + 59, 12.0, tokens.argb("#B9CED0", 0.76), tokens.FONT_REGULAR, center_y=True)

    # Subtle clock on right (Standby / Desk Mode visual cue!)
    typography.draw_text(c, "9:41", sx + sw - 38, sy + 44, 18.0, tokens.argb("#E2E8F0", 0.86), tokens.FONT_SEMIBOLD, align=1.0, center_y=True, tnum=True)

    # Live sweeping Karaoke lyrics inside horizontal phone (centered cleanly with DOF rows!)
    active_idx = 0
    for idx, item in enumerate(lines):
        if stage_t >= item["start"]:
            active_idx = idx
    scroll_pos = float(active_idx)
    if active_idx > 0:
        dt = stage_t - lines[active_idx]["start"]
        if dt < 0.34:
            e = 1.0 - (1.0 - max(0.0, dt / 0.34)) ** 3
            scroll_pos = (active_idx - 1) + e

    ly_mid = sy + sh * 0.54
    ly_gap = 104.0
    bloom_pt: tuple[float, float] | None = None

    for idx, item in enumerate(lines):
        rel = idx - scroll_pos
        y = ly_mid + rel * ly_gap
        if y < sy + 95 or y > sy + sh - 55:
            continue
        dist = abs(rel)
        if dist < 0.52:
            sz = 58.0
            typography.draw_karaoke_line(
                c,
                item["words"],
                stage_t,
                sx + sw / 2.0,
                y,
                sz,
                font_path=tokens.FONT_BOLD,
                unswept_alpha=0.30,
                line_alpha=1.0,
                word_scale_lift=0.055,
            )
            words_tuple = tuple(w for w, _, _ in item["words"])
            _, _, segs = typography._karaoke_line_cache(tokens.FONT_BOLD, words_tuple, round(sz * 2) * 5)
            for (_, w_start, w_end), (_, (wl, wt, wr, wb)) in zip(item["words"], segs):
                if w_start <= stage_t <= w_end:
                    p = (stage_t - w_start) / max(1e-4, w_end - w_start)
                    # Convert screen-local point to canvas coords under cam_zoom
                    lx = sx + sw / 2.0 + (wl + (wr - wl) * p)
                    ly = y + (wt + wb) * 0.5
                    bloom_pt = (pcx + (lx - pcx) * cam_zoom, cam_cy + (ly - pcy) * cam_zoom)
                    break
        else:
            full_text = " ".join(w for w, _, _ in item["words"])
            typography.draw_text(
                c,
                full_text,
                sx + sw / 2.0,
                y,
                36.0,
                tokens.argb("#DCE8F5", 0.34 if rel < 0 else 0.28),
                tokens.FONT_SEMIBOLD,
                align=0.5,
                tracking=-0.02,
                blur_sigma=2.6,
            )

    # Crisp left-edge punch-hole camera (authentic horizontal Android hardware!)
    c.drawCircle(sx + 22, sy + sh / 2.0, 8.0, sk.Paint(AntiAlias=True, Color=tokens.argb("#04060A")))
    c.drawCircle(sx + 20, sy + sh / 2.0 - 2.0, 2.2, sk.Paint(AntiAlias=True, Color=tokens.argb("#60A5FA", 0.42)))

    # Ultra-clean bottom playback rail & landscape gesture pill
    rail_w = sw * 0.54
    rx_l = sx + (sw - rail_w) / 2.0
    ry_b = sy + sh - 46.0
    prog = max(0.0, min(1.0, (stage_t + 0.8) / 6.2))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx_l, ry_b, rail_w, 3.5), 1.75, 1.75), sk.Paint(Color=tokens.argb("#FFFFFF", 0.16)))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx_l, ry_b, rail_w * prog, 3.5), 1.75, 1.75), sk.Paint(Color=tokens.argb("#6EE7B7", 0.94)))
    c.drawCircle(rx_l + rail_w * prog, ry_b + 1.75, 5.2, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF")))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw / 2.0 - 74, sy + sh - 13, 148, 4.0), 2.0, 2.0), sk.Paint(Color=tokens.argb("#FFFFFF", 0.42)))

    c.restore()  # end screen clip

    # Subtle glass specular edge & reflection highlight on horizontal OLED
    c.drawRRect(scr_rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.2, Color=tokens.argb("#FFFFFF", 0.14)))
    c.restore()  # end pull-back transform

    # Crisp minimal negative-space editorial copy cleanly above the horizontal phone (ZERO clutter!)
    if text_p > 0.01:
        ty_off = 18.0 * (1.0 - text_p)
        typography.draw_two_tone_headline(
            c,
            "Fullscreen",
            "Karaoke Stage.",
            tokens.WIDTH / 2.0,
            118.0 + ty_off,
            60.0,
            tokens.argb("#FFFFFF", text_p),
            tokens.argb("#6EE7B7", text_p),
            tokens.FONT_BOLD,
            tracking=-0.036,
            blur_sigma=3.5 * (1.0 - text_p),
        )
        typography.draw_text(c, "Every word. Right on the beat.", tokens.WIDTH / 2.0, 184.0 + ty_off * 0.7, 26.0, tokens.argb("#B6CDD0", 0.92 * text_p), tokens.FONT_REGULAR, align=0.5, center_y=True)

    rgb = target.to_rgb()

    # Real fx.spill linear-light syllable glow inside the horizontal landscape phone!
    if bloom_pt is not None:
        bx, by = int(round(bloom_pt[0])), int(round(bloom_pt[1]))
        rx, ry = 220, 150
        cl, ct = max(0, bx - rx), max(0, by - ry)
        cr, cb = min(tokens.WIDTH, bx + rx), min(tokens.HEIGHT, by + ry)
        if cr > cl + 20 and cb > ct + 20:
            crop = np.ascontiguousarray(rgb[ct:cb, cl:cr])
            ch, cw = crop.shape[:2]
            yy, xx = np.indices((ch, cw), dtype=np.float32)
            dx = (xx - (bx - cl)) / 36.0
            dy = (yy - (by - ct)) / 20.0
            emitter = np.exp(-0.5 * (dx * dx + dy * dy)).astype(np.float32)
            lit = fx.spill(crop, emitter, tokens.rgb("#A7F3D0"), radius=36.0, gain=0.34)
            rgb = rgb.copy()
            rgb[ct:cb, cl:cr] = lit

    return apply_cinema_grain(rgb, frame, strength=1)


# ── V5 Act 2: Free-Form Window Resize + Real Window Configs Tab (Non-Special) ──
def _draw_text_with_outline(
    canvas: sk.Canvas,
    text: str,
    x: float,
    y: float,
    size: float,
    fill_color: int,
    *,
    font_path: str = tokens.FONT_BOLD,
    align: float = 0.0,
    tracking: float = -0.02,
    outline_width: float = 0.0,
    outline_color: int = 0xFF000000,
) -> None:
    """Render shaped text with optional real Skia stroke outline (matching Text Outline Width/Color)."""
    if not text:
        return
    _, placed = typography._placed_origin(
        font_path, text, round(size * 10), round(tracking * 10000), False, round(align * 100), True
    )
    canvas.save()
    canvas.translate(x, y)
    if outline_width > 0.25:
        stroke_p = sk.Paint(
            AntiAlias=True,
            Style=sk.Paint.kStroke_Style,
            StrokeWidth=outline_width * 2.0,
            StrokeJoin=sk.Paint.kRound_Join,
            Color=outline_color,
        )
        canvas.drawPath(placed.path, stroke_p)
    canvas.drawPath(placed.path, sk.Paint(AntiAlias=True, Color=fill_color))
    canvas.restore()


def _draw_switch(canvas: sk.Canvas, cx: float, cy: float, on: bool, alpha: float = 1.0) -> None:
    """Draw a sleek Material/Apple compact toggle switch centered at (cx, cy)."""
    w, h = 42.0, 24.0
    x, y = cx - w / 2.0, cy - h / 2.0
    rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x, y, w, h), h / 2.0, h / 2.0)
    bg = "#10A37F" if on else "#2B3734"
    canvas.drawRRect(rr, sk.Paint(AntiAlias=True, Color=tokens.argb(bg, 0.96 * alpha)))
    knob_x = (x + w - 12.0) if on else (x + 12.0)
    canvas.drawCircle(knob_x, cy, 8.5, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF", alpha)))


def _draw_slider(canvas: sk.Canvas, x: float, cy: float, w: float, frac: float, accent_hex: str = "#34D399", alpha: float = 1.0) -> None:
    """Draw a crisp studio slider track + thumb."""
    frac = max(0.0, min(1.0, frac))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x, cy - 2.5, w, 5.0), 2.5, 2.5), sk.Paint(Color=tokens.argb("#FFFFFF", 0.14 * alpha)))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x, cy - 2.5, w * frac, 5.0), 2.5, 2.5), sk.Paint(Color=tokens.argb(accent_hex, 0.94 * alpha)))
    canvas.drawCircle(x + w * frac, cy, 7.5, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF", alpha)))
    canvas.drawCircle(x + w * frac, cy, 4.0, sk.Paint(AntiAlias=True, Color=tokens.argb(accent_hex, alpha)))


def draw_live_configurable_overlay(
    canvas: sk.Canvas,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    bg_hex: str = "#0E1A17",
    bg_opacity: float = 0.90,
    show_border: bool = True,
    border_hex: str = "#6EE7B7",
    text_hex: str = "#EAFFF5",
    font_size: float = 18.5,
    outline_width: float = 0.0,
    outline_hex: str = "#040807",
    alignment: str = "left",
    show_millis: bool = False,
    show_progress: bool = False,
    show_translation: bool = False,
    trans_mode: str = "stacked",
    resize_grip_glow: float = 0.0,
    drag_finger: bool = False,
    t: float = 0.0,
) -> tuple[float, float, float, float]:
    """Render the live Floating Lyrics overlay window with real free-form sizing, adaptive reflow,
    authentic _ResizeCornerPainter bottom-right arc, and every non-Special Window Configs option."""
    rect = sk.Rect.MakeXYWH(x, y, w, h)
    rrect = sk.RRect.MakeRectXY(rect, 20.0, 20.0)

    draw_soft_shadow(canvas, x, y, w, h, 20.0, dy=12.0, sigma=14.0, color_hex="#040807", alpha=0.34 * max(0.35, bg_opacity))
    canvas.drawRRect(rrect, sk.Paint(AntiAlias=True, Color=tokens.argb(bg_hex, bg_opacity)))

    if show_border or resize_grip_glow > 0.05:
        bd_alpha = (0.78 if show_border else 0.0) + 0.22 * resize_grip_glow
        bd_w = 2.0 if (show_border or resize_grip_glow > 0.2) else 1.2
        canvas.drawRRect(
            rrect,
            sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=bd_w, Color=tokens.argb(border_hex, min(1.0, bd_alpha))),
        )
    else:
        canvas.drawRRect(
            rrect,
            sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=0.9, Color=tokens.argb("#FFFFFF", 0.10)),
        )

    canvas.save()
    canvas.clipRRect(rrect, doAntiAlias=True)

    surfaces.draw_app_icon(canvas, x + 12, y + 9, 17, shadow=False)
    typography.draw_text(canvas, "Small Hours", x + 36, y + 17.5, 11.5, tokens.argb("#C2D8CE", 0.90), tokens.FONT_SEMIBOLD, center_y=True)
    if show_millis:
        ms_val = int((t * 100) % 100)
        sec_val = 24 + int(t) % 30
        ms_str = f"01:{sec_val:02d}.{ms_val:02d}"
        typography.draw_text(canvas, ms_str, x + w - 14, y + 17.5, 11.0, tokens.argb("#6EE7B7", 0.96), tokens.FONT_BOLD, align=1.0, center_y=True, tnum=True)
    else:
        for i in range(3):
            bh = 4 + 6 * abs(math.sin(t * (6.2 + i * 1.4) + i))
            canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + w - 28 + i * 5.5, y + 22 - bh, 3.0, bh), 1.5, 1.5), sk.Paint(Color=tokens.argb("#34D399", 0.90)))

    body_t = y + 32.0
    body_b = y + h - (14.0 if show_progress else 10.0)
    body_h = max(36.0, body_b - body_t)

    def _align_pos(row_idx: int) -> tuple[float, float]:
        if alignment == "center":
            return (x + w * 0.5, 0.5)
        if alignment == "right":
            return (x + w - 16.0, 1.0)
        if alignment == "alternating":
            return (x + 16.0, 0.0) if (row_idx % 2 == 0) else (x + w - 16.0, 1.0)
        return (x + 18.0, 0.0)

    if show_translation:
        if trans_mode == "side_by_side":
            mid_y = body_t + body_h * 0.50
            _draw_text_with_outline(canvas, "夜風が窓を叩く", x + 16, mid_y, 18.5, tokens.argb(text_hex, 1.0), font_path=tokens.FONT_JP_BOLD, align=0.0, outline_width=outline_width, outline_color=tokens.argb(outline_hex, 0.95))
            canvas.drawLine(x + w * 0.46, body_t + 10, x + w * 0.46, body_b - 10, sk.Paint(Color=tokens.argb("#FFFFFF", 0.16), StrokeWidth=1.0))
            typography.draw_text(canvas, "A night breeze taps", x + w * 0.49, mid_y - 9, 13.5, tokens.argb("#A7F3D0", 0.96), tokens.FONT_ITALIC, center_y=True)
            typography.draw_text(canvas, "the glass", x + w * 0.49, mid_y + 9, 13.5, tokens.argb("#A7F3D0", 0.96), tokens.FONT_ITALIC, center_y=True)
        else:
            ax, al = _align_pos(0)
            _draw_text_with_outline(canvas, "夜風が窓を叩く", ax, body_t + body_h * 0.34, 21.0, tokens.argb(text_hex, 1.0), font_path=tokens.FONT_JP_BOLD, align=al, outline_width=outline_width, outline_color=tokens.argb(outline_hex, 0.95))
            typography.draw_text(canvas, "A night breeze taps the glass", ax, body_t + body_h * 0.72, 14.5, tokens.argb("#A7F3D0", 0.96), tokens.FONT_ITALIC, align=al, center_y=True)
    elif h >= 210.0:
        rows = [
            ("The city settles into blue", 0.42, font_size * 0.78, tokens.FONT_REGULAR),
            ("A little light comes drifting through", 1.00, font_size * 1.12, tokens.FONT_BOLD),
            ("We take the long way home tonight", 0.64, font_size * 0.84, tokens.FONT_REGULAR),
            ("And keep the quiet in our sight", 0.40, font_size * 0.78, tokens.FONT_REGULAR),
        ]
        step = body_h / len(rows)
        for ri, (txt, la, sz, fp) in enumerate(rows):
            ry = body_t + step * (ri + 0.5)
            ax, al = _align_pos(ri)
            if ri == 1:
                canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 10, ry - step * 0.42, w - 20, step * 0.84), 12, 12), sk.Paint(AntiAlias=True, Color=tokens.argb("#34D399", 0.14)))
                _draw_text_with_outline(canvas, txt, ax, ry, min(sz, 18.4), tokens.argb(text_hex, la), font_path=fp, align=al, outline_width=outline_width, outline_color=tokens.argb(outline_hex, 0.95))
            else:
                typography.draw_text(canvas, txt, ax, ry, min(sz, 16.5), tokens.argb(text_hex, la * 0.88), fp, align=al, center_y=True)
    else:
        ax0, al0 = _align_pos(0)
        ax1, al1 = _align_pos(1)
        if alignment == "left":
            canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 11, body_t + body_h * 0.16, 3.5, 22), 1.75, 1.75), sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.96)))
            ax0 += 4.0
            ax1 += 4.0
        fit_sz = min(font_size, 19.5 if w >= 355 else 17.5)
        _draw_text_with_outline(
            canvas, "A little light comes drifting through",
            ax0, body_t + body_h * 0.34, fit_sz, tokens.argb(text_hex, 1.0),
            font_path=tokens.FONT_BOLD, align=al0, outline_width=outline_width, outline_color=tokens.argb(outline_hex, 0.95),
        )
        typography.draw_text(
            canvas, "We take the long way home tonight",
            ax1, body_t + body_h * 0.74, max(12.0, fit_sz * 0.72), tokens.argb(text_hex, 0.56),
            tokens.FONT_REGULAR, align=al1, center_y=True,
        )

    if show_progress:
        prog = 0.25 + 0.55 * ((t * 0.35) % 1.0)
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 14, y + h - 8.0, w - 28, 3.5), 1.75, 1.75), sk.Paint(Color=tokens.argb("#FFFFFF", 0.16)))
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 14, y + h - 8.0, (w - 28) * prog, 3.5), 1.75, 1.75), sk.Paint(Color=tokens.argb("#34D399", 0.96)))

    arc_col = "#6EE7B7" if resize_grip_glow > 0.1 else "#FFFFFF"
    arc_a = 0.38 + 0.62 * resize_grip_glow
    arc_p = sk.Path()
    ar = 11.0
    ex, ey = x + w - 5.0, y + h - 5.0
    arc_p.moveTo(ex, ey - ar)
    arc_p.quadTo(ex, ey, ex - ar, ey)
    canvas.drawPath(
        arc_p,
        sk.Paint(
            AntiAlias=True, Style=sk.Paint.kStroke_Style,
            StrokeWidth=2.6 if resize_grip_glow > 0.1 else 1.8,
            StrokeCap=sk.Paint.kRound_Cap,
            Color=tokens.argb(arc_col, arc_a),
        ),
    )

    canvas.restore()

    if drag_finger and resize_grip_glow > 0.05:
        gx, gy = x + w - 4.0, y + h - 4.0
        canvas.drawCircle(gx, gy, 24.0, sk.Paint(AntiAlias=True, Color=tokens.argb("#34D399", 0.22 * resize_grip_glow)))
        canvas.drawCircle(gx, gy, 12.0, sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.48 * resize_grip_glow)))
        canvas.drawCircle(gx, gy, 24.0, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8, Color=tokens.argb("#A7F3D0", 0.85 * resize_grip_glow)))

    return (x, y, x + w, y + h)


def _draw_phone_shell_with_custom_overlay(
    canvas: sk.Canvas,
    cx: float,
    cy: float,
    *,
    w: float = 424.0,
    h: float = 906.0,
    overlay_x_rel: float = 14.0,
    overlay_y_rel: float = 112.0,
    overlay_w: float = 372.0,
    overlay_h: float = 104.0,
    overlay_kwargs: dict | None = None,
    t: float = 0.0,
) -> tuple[float, float, float, float]:
    """Render our sculptural obsidian-titanium Android phone hosting the live configurable overlay."""
    x, y = cx - w / 2.0, cy - h / 2.0
    outer_r = 56.0
    outer_rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x, y, w, h), outer_r, outer_r)

    draw_soft_shadow(canvas, x, y, w, h, outer_r, dy=36.0, sigma=42.0, color_hex="#020605", alpha=0.58)
    draw_soft_shadow(canvas, x, y, w, h, outer_r, dy=12.0, sigma=14.0, color_hex="#020605", alpha=0.40)

    btn_p = sk.Paint(AntiAlias=True, Color=tokens.argb("#444C4A"))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + w - 1, y + 190, 4.5, 92), 2.2, 2.2), btn_p)
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + w - 1, y + 312, 4.5, 56), 2.2, 2.2), btn_p)

    frame_grad = sk.GradientShader.MakeLinear(
        points=[(x, y), (x + w, y + h)],
        colors=[tokens.argb("#57615E"), tokens.argb("#232928"), tokens.argb("#3E4745"), tokens.argb("#181D1C"), tokens.argb("#5E6865")],
        positions=[0.0, 0.24, 0.52, 0.78, 1.0],
    )
    canvas.drawRRect(outer_rr, sk.Paint(AntiAlias=True, Shader=frame_grad))
    rim_grad = sk.GradientShader.MakeLinear(
        points=[(x, y), (x + w * 0.8, y + h)],
        colors=[tokens.argb("#FFFFFF", 0.34), tokens.argb("#FFFFFF", 0.08), tokens.argb("#6EE7B7", 0.18)],
        positions=[0.0, 0.55, 1.0],
    )
    canvas.drawRRect(outer_rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8, Shader=rim_grad))

    bz_rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 5, y + 5, w - 10, h - 10), 51.0, 51.0)
    canvas.drawRRect(bz_rr, sk.Paint(AntiAlias=True, Color=tokens.argb("#080B0B")))

    spad = 12.0
    sx, sy, sw, sh = x + spad, y + spad, w - 2 * spad, h - 2 * spad
    scr_rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx, sy, sw, sh), 44.0, 44.0)

    canvas.save()
    canvas.clipRRect(scr_rr, doAntiAlias=True)

    bg = sk.GradientShader.MakeLinear(
        points=[(sx, sy), (sx + sw, sy + sh)],
        colors=[tokens.argb("#142238"), tokens.argb("#0D151B"), tokens.argb("#101D1A")],
        positions=[0.0, 0.52, 1.0],
    )
    canvas.drawRect(sk.Rect.MakeXYWH(sx, sy, sw, sh), sk.Paint(Shader=bg))
    art_r = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + 34, sy + 148, sw - 68, sw - 68), 26, 26)
    canvas.save()
    canvas.clipRRect(art_r, doAntiAlias=True)
    ag = sk.GradientShader.MakeLinear(
        points=[(sx + 34, sy + 148), (sx + sw - 34, sy + 148 + sw - 68)],
        colors=[tokens.argb("#1D4ED8"), tokens.argb("#0F766E"), tokens.argb("#581C87")],
        positions=[0.0, 0.52, 1.0],
    )
    canvas.drawRect(sk.Rect.MakeXYWH(sx + 34, sy + 148, sw - 68, sw - 68), sk.Paint(Shader=ag))
    canvas.drawCircle(sx + sw * 0.68, sy + 240, 108, sk.Paint(AntiAlias=True, Color=tokens.argb("#34D399", 0.36)))
    canvas.drawCircle(sx + sw * 0.32, sy + 380, 118, sk.Paint(AntiAlias=True, Color=tokens.argb("#F59E0B", 0.28)))
    canvas.restore()
    typography.draw_text(canvas, "Small Hours", sx + 36, sy + 528, 26, tokens.argb("#FFFFFF", 0.94), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(canvas, "Floating Lyrics  ·  Studio Master", sx + 36, sy + 558, 15, tokens.argb("#9CB4B8", 0.82), tokens.FONT_REGULAR, center_y=True)
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + 36, sy + 602, sw - 72, 5), 2.5, 2.5), sk.Paint(Color=tokens.argb("#FFFFFF", 0.16)))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + 36, sy + 602, (sw - 72) * 0.56, 5), 2.5, 2.5), sk.Paint(Color=tokens.argb("#FFFFFF", 0.90)))
    canvas.drawCircle(sx + sw * 0.5, sy + 676, 30, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF", 0.94)))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw * 0.5 - 8, sy + 665, 5.5, 22), 2, 2), sk.Paint(Color=tokens.argb("#0E1719")))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw * 0.5 + 2.5, sy + 665, 5.5, 22), 2, 2), sk.Paint(Color=tokens.argb("#0E1719")))

    typography.draw_text(canvas, "9:41", sx + 28, sy + 24, 14.0, tokens.argb("#F4F8F6", 0.94), tokens.FONT_SEMIBOLD, center_y=True, tnum=True)
    canvas.drawCircle(sx + sw / 2.0, sy + 22, 7.5, sk.Paint(AntiAlias=True, Color=tokens.argb("#050707")))
    canvas.drawCircle(sx + sw / 2.0 - 2.0, sy + 20, 2.0, sk.Paint(AntiAlias=True, Color=tokens.argb("#3B82F6", 0.35)))
    typography.draw_text(canvas, "5G", sx + sw - 74, sy + 24, 12.0, tokens.argb("#F4F8F6", 0.88), tokens.FONT_SEMIBOLD, align=1.0, center_y=True)
    for bi in range(4):
        bh = 4.0 + bi * 2.4
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw - 68 + bi * 4.2, sy + 29 - bh, 2.6, bh), 1, 1), sk.Paint(Color=tokens.argb("#F4F8F6", 0.90)))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw - 46, sy + 18, 22, 11.5), 3.0, 3.0), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.4, Color=tokens.argb("#F4F8F6", 0.82)))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw - 43.5, sy + 20.5, 16, 6.5), 1.5, 1.5), sk.Paint(Color=tokens.argb("#F4F8F6", 0.90)))
    canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw / 2.0 - 54, sy + sh - 13, 108, 4.5), 2.25, 2.25), sk.Paint(AntiAlias=True, Color=tokens.argb("#F4F8F6", 0.55)))

    kw = dict(overlay_kwargs or {})
    ov_rect = draw_live_configurable_overlay(
        canvas, sx + overlay_x_rel, sy + overlay_y_rel, overlay_w, overlay_h, t=t, **kw
    )

    canvas.restore()
    canvas.drawRRect(scr_rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.2, Color=tokens.argb("#FFFFFF", 0.10)))
    return ov_rect


def draw_act2a_freeform_resize(
    target: surfaces.DirectSurface,
    t: float,
    frame: int,
    *,
    f_start: int = 468,
    f_end: int = 579,
) -> np.ndarray:
    """V5 Act 2A: Free-form corner window resize right on the sculptural obsidian Android phone!
    Morphs live: compact 1-line strip -> tall 4-line card -> sleek wide bar with live text reflow."""
    lt_s = max(0.0, (frame - f_start) / tokens.FPS)
    orbs = [
        (650.0 + 40.0 * math.sin(lt_s * 1.0), 500.0, 780.0, "#105644", 0.56),
        (1460.0, 320.0, 620.0, "#193058", 0.40),
    ]
    fill_ambient_mesh(target, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = target.canvas

    if frame < f_start + 46:
        p = st.travel(t, (f_start + 8) / tokens.FPS, (f_start + 44) / tokens.FPS, power=2.0)
        ov_w = st.mix(304.0, 356.0, p)
        ov_h = st.mix(102.0, 288.0, p)
        grip_glow = 0.45 + 0.55 * math.sin(math.pi * min(1.0, p))
        finger = p > 0.02
    else:
        p = st.travel(t, (f_start + 50) / tokens.FPS, (f_end - 12) / tokens.FPS, power=2.0)
        ov_w = st.mix(356.0, 376.0, p)
        ov_h = st.mix(288.0, 134.0, p)
        grip_glow = 0.45 + 0.55 * math.sin(math.pi * min(1.0, p)) if frame < f_end - 8 else 0.35
        finger = frame < f_end - 10

    ov_x = (400.0 - ov_w) * 0.5
    ov_y = 128.0

    ov_rect = _draw_phone_shell_with_custom_overlay(
        c, 668.0, 540.0, w=424.0, h=906.0,
        overlay_x_rel=ov_x, overlay_y_rel=ov_y, overlay_w=ov_w, overlay_h=ov_h,
        overlay_kwargs=dict(
            bg_hex="#0E1B18", bg_opacity=0.92, show_border=True, border_hex="#6EE7B7",
            text_hex="#EAFFF5", font_size=18.5, resize_grip_glow=grip_glow, drag_finger=finger,
        ),
        t=t,
    )

    tx = 1044.0
    p1 = st.arrive(t, f_start / tokens.FPS, (f_start + 18) / tokens.FPS)
    p2 = st.arrive(t, (f_start + 10) / tokens.FPS, (f_start + 28) / tokens.FPS)
    ex = 1.0 - st.travel(t, (f_end - 14) / tokens.FPS, f_end / tokens.FPS) if frame >= f_end - 14 else 1.0
    a1, a2 = p1 * ex, p2 * ex

    if a1 > 0.01:
        typography.draw_text(c, "Resize", tx, 422.0 + 16.0 * (1.0 - p1), 78.0, tokens.argb("#FFFFFF", a1), tokens.FONT_BOLD, tracking=-0.036, center_y=True)
        typography.draw_text(c, "freely.", tx, 508.0 + 16.0 * (1.0 - p1), 78.0, tokens.argb("#6EE7B7", a1), tokens.FONT_BOLD, tracking=-0.036, center_y=True)
    if a2 > 0.01:
        typography.draw_text(c, "Drag any corner — lyrics wrap & reflow live.", tx, 588.0 + 10.0 * (1.0 - p2), 23.5, tokens.argb("#A5BDB3", 0.94 * a2), tokens.FONT_REGULAR, center_y=True)
        dim_lbl = f"Window  {round(ov_w)} x {round(ov_h)} dp  ·  Auto-fit"
        surfaces.draw_pill(
            c, tx, 640.0, dim_lbl,
            bg_color=tokens.argb("#112E24", 0.95 * a2), text_color=tokens.argb("#A7F3D0", a2),
            border_color=tokens.argb("#34D399", 0.65 * a2), size=17.5, height=44.0, pad_x=20.0,
            dot_color=tokens.argb("#34D399", a2),
        )
        surfaces.draw_pill(
            c, tx, 698.0, "Corner resize grip  ·  1-tap layout reset",
            bg_color=tokens.argb("#152028", 0.90 * a2), text_color=tokens.argb("#CBD5E1", 0.92 * a2),
            border_color=tokens.argb("#FFFFFF", 0.16 * a2), size=16.0, height=40.0, pad_x=18.0,
        )

    rgb = target.to_rgb()
    if grip_glow > 0.45:
        from . import transitions as _tr
        gx, gy = round(ov_rect[2]), round(ov_rect[3])
        rgb = _tr.emerald_contact_spill(rgb, (gx - 28, gy - 28, gx + 12, gy + 12), grip_glow * 0.85, radius=26.0, corner_radius=12.0)

    return apply_cinema_grain(rgb, frame)


def draw_act2b_window_configs(
    target: surfaces.DirectSurface,
    t: float,
    frame: int,
    *,
    f_start: int = 579,
    f_vis: int = 636,
    f_trans: int = 684,
    f_end: int = 732,
) -> np.ndarray:
    """V5 Act 2B: Real Window Configs Tab Showcase (ALL 3 non-Special categories from _window_config_tab.dart!):
      1. Styling (Border, Custom Bg/Text Color, Opacity, Font Family, Max Font Size, Text Outline Width/Color, Alignment, Reset Layout)
      2. Element Visibilities (Show Milliseconds, Progress Bar, Hide No Lyrics, Hide Blank Lines, Animated Transition, Tolerance)
      3. Translation Settings (Show Translation, Preferred Language, Display Mode Stacked/Side-by-side, Built-in AI Translator)
    Strictly EXCLUDES Special Settings (Ignore Touch / Touch Through) and dropped features!"""
    active_sec = 0 if frame < f_vis else (1 if frame < f_trans else 2)

    o_cols = ("#125243", "#104A62", "#2C2468")
    orbs = [
        (560.0, 520.0, 780.0, o_cols[active_sec], 0.56),
        (1420.0, 420.0, 720.0, "#14353C", 0.44),
    ]
    fill_ambient_mesh(target, t, base_top="#0A1212", base_bot="#06090A", orbs=orbs)
    c = target.canvas

    sh_p = st.arrive(t, f_start / tokens.FPS, (f_start + 18) / tokens.FPS)
    phone_cx = st.mix(668.0, 548.0, sh_p)

    if active_sec == 0:
        if frame < f_start + 22:
            ov_kw = dict(
                bg_hex="#281845", bg_opacity=0.76, show_border=True, border_hex="#C084FC",
                text_hex="#FEF3C7", font_size=19.5, outline_width=1.4, outline_hex="#090512",
                alignment="center", show_millis=False, show_progress=False, show_translation=False,
            )
            op_val, op_frac, fsz_lbl, fsz_frac, out_lbl, out_frac, align_lbl = "76%", 0.76, "24 sp", 0.58, "1.5 px", 0.35, "Center"
            swatch_bg, swatch_txt = "#281845", "#FEF3C7"
        elif frame < f_start + 42:
            ov_kw = dict(
                bg_hex="#0E1D24", bg_opacity=0.64, show_border=True, border_hex="#38BDF8",
                text_hex="#FFFFFF", font_size=21.0, outline_width=2.6, outline_hex="#04080C",
                alignment="alternating", show_millis=False, show_progress=False, show_translation=False,
            )
            op_val, op_frac, fsz_lbl, fsz_frac, out_lbl, out_frac, align_lbl = "64%", 0.64, "26 sp", 0.68, "2.5 px", 0.62, "Alternating"
            swatch_bg, swatch_txt = "#0E1D24", "#FFFFFF"
        else:
            ov_kw = dict(
                bg_hex="#10251F", bg_opacity=0.88, show_border=True, border_hex="#34D399",
                text_hex="#D1FAE5", font_size=20.0, outline_width=1.8, outline_hex="#040A08",
                alignment="center", show_millis=False, show_progress=False, show_translation=False,
            )
            op_val, op_frac, fsz_lbl, fsz_frac, out_lbl, out_frac, align_lbl = "88%", 0.88, "25 sp", 0.64, "1.8 px", 0.45, "Center"
            swatch_bg, swatch_txt = "#10251F", "#D1FAE5"
        ov_h = 144.0
    elif active_sec == 1:
        ov_kw = dict(
            bg_hex="#0E1B18", bg_opacity=0.90, show_border=True, border_hex="#34D399",
            text_hex="#EAFFF5", font_size=19.0, outline_width=1.2, outline_hex="#050A08",
            alignment="left", show_millis=True, show_progress=True, show_translation=False,
        )
        ov_h = 148.0
    else:
        is_side = frame >= f_trans + 26
        ov_kw = dict(
            bg_hex="#101D26", bg_opacity=0.92, show_border=True, border_hex="#60A5FA",
            text_hex="#F5FFF9", font_size=19.5, outline_width=1.0, outline_hex="#050A0E",
            alignment="center", show_millis=True, show_progress=True,
            show_translation=True, trans_mode="side_by_side" if is_side else "stacked",
        )
        ov_h = 154.0

    ov_rect = _draw_phone_shell_with_custom_overlay(
        c, phone_cx, 540.0, w=424.0, h=906.0,
        overlay_x_rel=12.0, overlay_y_rel=144.0, overlay_w=376.0, overlay_h=ov_h,
        overlay_kwargs=ov_kw, t=t,
    )

    panel_x, panel_w = 880.0, 880.0
    p_in = st.arrive(t, f_start / tokens.FPS, (f_start + 16) / tokens.FPS)

    typography.draw_two_tone_headline(
        c, "Style", "every detail.", panel_x + panel_w * 0.5, 118.0 + 12.0 * (1.0 - p_in),
        64.0, tokens.argb("#FFFFFF", p_in), tokens.argb("#6EE7B7", p_in),
        tokens.FONT_BOLD, tracking=-0.036,
    )
    typography.draw_text(
        c, "Window Configs  ·  Real-time overlay preview",
        panel_x + panel_w * 0.5, 174.0 + 8.0 * (1.0 - p_in), 20.0,
        tokens.argb("#9CB5AA", 0.90 * p_in), tokens.FONT_SEMIBOLD, align=0.5, center_y=True,
    )

    cur_y = 214.0
    sec_meta = [
        (0, "Styling", "Border · Colors · Opacity · Font & Max Size · Outline · Alignment", "#34D399"),
        (1, "Element Visibilities", "Milliseconds · Progress Bar · Blank Lines · Animation · Tolerance", "#38BDF8"),
        (2, "Translation Settings", "Show Translation · Language · Display Mode · Built-in AI", "#818CF8"),
    ]

    for s_idx, title, summary, acc_hex in sec_meta:
        is_open = (s_idx == active_sec)
        card_h = 468.0 if is_open else 96.0
        # V6 Explosive staggered horizontal card ejection shooting out from behind the phone's right edge!
        eject_t0 = (f_start + s_idx * 3) / tokens.FPS
        eject_u = max(0.0, min(1.0, (t - eject_t0) / 0.24))
        if eject_u < 1.0:
            # Snappy spring overshoot shooting rightward from behind phone right edge
            sp = 1.0 - math.exp(-8.5 * eject_u) * math.cos(eject_u * math.pi * 1.6)
            slide_dx = -440.0 * (1.0 - sp)
            card_a = min(1.0, eject_u * 2.4)
        else:
            slide_dx = 0.0
            card_a = 1.0

        c.save()
        # Clip to right of phone bezel so cards physically emerge OUT from behind the obsidian phone!
        c.clipRect(sk.Rect.MakeLTRB(phone_cx + 196.0, 0.0, tokens.WIDTH, tokens.HEIGHT))
        c.translate(slide_dx, 0.0)
        draw_glass_card(
            c, panel_x, cur_y, panel_w, card_h, radius=26.0, dark=True,
            alpha=card_a, shadow_strength=0.95 if is_open else 0.45,
            emerald_rim=0.55 if is_open else 0.0,
        )

        c.drawCircle(panel_x + 34, cur_y + 42, 7.0, sk.Paint(AntiAlias=True, Color=tokens.argb(acc_hex, (1.0 if is_open else 0.45) * p_in)))
        typography.draw_text(c, title, panel_x + 56, cur_y + 34 if not is_open else cur_y + 42, 24.0, tokens.argb("#FFFFFF", (1.0 if is_open else 0.78) * p_in), tokens.FONT_BOLD, center_y=True)
        if not is_open:
            typography.draw_text(c, summary, panel_x + 56, cur_y + 66, 15.0, tokens.argb("#8EA79E", 0.82 * p_in), tokens.FONT_REGULAR, center_y=True)
        else:
            surfaces.draw_pill(
                c, panel_x + panel_w - 118, cur_y + 24, "Live",
                bg_color=tokens.argb("#123C2E", 0.95 * p_in), text_color=tokens.argb("#6EE7B7", p_in),
                border_color=tokens.argb(acc_hex, 0.70 * p_in), size=14.5, height=34.0, pad_x=18.0,
                dot_color=tokens.argb(acc_hex, p_in),
            )
            c.drawLine(panel_x + 28, cur_y + 78, panel_x + panel_w - 28, cur_y + 78, sk.Paint(Color=tokens.argb("#FFFFFF", 0.09 * p_in), StrokeWidth=1.2))

            bx = panel_x + 32
            col2_x = panel_x + panel_w * 0.52
            by = cur_y + 106

            if s_idx == 0:
                typography.draw_text(c, "Show window border", bx, by + 12, 18.0, tokens.argb("#E6F4EE", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                _draw_switch(c, panel_x + panel_w * 0.45, by + 12, True, p_in)

                typography.draw_text(c, "Background & Text Color", col2_x, by + 12, 18.0, tokens.argb("#E6F4EE", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                c.drawCircle(panel_x + panel_w - 78, by + 12, 12.0, sk.Paint(AntiAlias=True, Color=tokens.argb(swatch_bg, p_in)))
                c.drawCircle(panel_x + panel_w - 78, by + 12, 12.0, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8, Color=tokens.argb("#FFFFFF", 0.65 * p_in)))
                c.drawCircle(panel_x + panel_w - 46, by + 12, 12.0, sk.Paint(AntiAlias=True, Color=tokens.argb(swatch_txt, p_in)))
                c.drawCircle(panel_x + panel_w - 46, by + 12, 12.0, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8, Color=tokens.argb("#FFFFFF", 0.65 * p_in)))

                r2y = by + 78
                typography.draw_text(c, "Window Opacity", bx, r2y, 17.5, tokens.argb("#CFE2DA", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                typography.draw_text(c, op_val, panel_x + panel_w * 0.47, r2y, 17.0, tokens.argb("#6EE7B7", p_in), tokens.FONT_BOLD, align=1.0, center_y=True, tnum=True)
                _draw_slider(c, bx, r2y + 30, panel_w * 0.43, op_frac, "#34D399", p_in)

                typography.draw_text(c, "Max Lyric Font Size", col2_x, r2y, 17.5, tokens.argb("#CFE2DA", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                typography.draw_text(c, fsz_lbl, panel_x + panel_w - 32, r2y, 17.0, tokens.argb("#6EE7B7", p_in), tokens.FONT_BOLD, align=1.0, center_y=True, tnum=True)
                _draw_slider(c, col2_x, r2y + 30, panel_w * 0.44, fsz_frac, "#34D399", p_in)

                r3y = by + 174
                typography.draw_text(c, "Text Outline Width & Color", bx, r3y, 17.5, tokens.argb("#CFE2DA", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                typography.draw_text(c, out_lbl, panel_x + panel_w * 0.47, r3y, 17.0, tokens.argb("#6EE7B7", p_in), tokens.FONT_BOLD, align=1.0, center_y=True, tnum=True)
                _draw_slider(c, bx, r3y + 30, panel_w * 0.43, out_frac, "#38BDF8", p_in)

                typography.draw_text(c, "Font Family", col2_x, r3y, 17.5, tokens.argb("#CFE2DA", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                surfaces.draw_pill(c, col2_x, r3y + 16, "Custom Fonts  ·  Sans / Display", bg_color=tokens.argb("#1A2925", 0.95 * p_in), text_color=tokens.argb("#E2F2EC", p_in), border_color=tokens.argb("#FFFFFF", 0.16 * p_in), size=15.0, height=34.0, pad_x=16.0)

                r4y = by + 272
                typography.draw_text(c, "Text Alignment", bx, r4y, 17.5, tokens.argb("#CFE2DA", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                ax_p = bx
                for al_opt in ("Left", "Center", "Right", "Alternating"):
                    sel = (al_opt == align_lbl)
                    r_al = surfaces.draw_pill(
                        c, ax_p, r4y + 20, al_opt,
                        bg_color=tokens.argb("#114534" if sel else "#1A2623", 0.96 * p_in),
                        text_color=tokens.argb("#A7F3D0" if sel else "#9BB0A7", p_in),
                        border_color=tokens.argb("#34D399" if sel else "#FFFFFF", (0.80 if sel else 0.12) * p_in),
                        size=15.5, height=38.0, pad_x=18.0,
                    )
                    ax_p = r_al[2] + 10.0
                surfaces.draw_pill(
                    c, panel_x + panel_w - 230, r4y + 20, "Reset Overlay Layout",
                    bg_color=tokens.argb("#1A242B", 0.94 * p_in), text_color=tokens.argb("#CBD5E1", p_in),
                    border_color=tokens.argb("#FFFFFF", 0.16 * p_in), size=14.5, height=38.0, pad_x=16.0,
                )

            elif s_idx == 1:
                toggles = [
                    ("Show Milliseconds", "01:24.38 precision timestamp", True, bx, by + 16),
                    ("Show Progress Bar", "Live bottom track indicator", True, col2_x, by + 16),
                    ("Hide \"No Lyrics Found\"", "Stay transparent when missing", True, bx, by + 104),
                    ("Hide Blank Lines", "Skip empty instrumental rows", True, col2_x, by + 104),
                    ("Animated Line Transition", "Smooth scroll vs instant jump", True, bx, by + 192),
                ]
                for tl, sub, on_v, tx_i, ty_i in toggles:
                    typography.draw_text(c, tl, tx_i, ty_i, 18.0, tokens.argb("#F0FAF6", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                    typography.draw_text(c, sub, tx_i, ty_i + 24, 13.5, tokens.argb("#8DA89E", 0.88 * p_in), tokens.FONT_REGULAR, center_y=True)
                    sw_x = (panel_x + panel_w * 0.45) if tx_i == bx else (panel_x + panel_w - 54)
                    _draw_switch(c, sw_x, ty_i + 8, on_v, p_in)

                tol_y = by + 276
                typography.draw_text(c, "Timing Tolerance  (-10s to +10s)", bx, tol_y, 18.0, tokens.argb("#F0FAF6", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                tol_p = 0.50 + 0.16 * math.sin((frame - f_vis) * 0.14)
                tol_ms = round((tol_p - 0.5) * 1600 / 50) * 50
                tol_txt = f"+{tol_ms} ms" if tol_ms >= 0 else f"{tol_ms} ms"
                typography.draw_text(c, tol_txt, panel_x + panel_w - 32, tol_y, 18.0, tokens.argb("#38BDF8", p_in), tokens.FONT_BOLD, align=1.0, center_y=True, tnum=True)
                _draw_slider(c, bx, tol_y + 34, panel_w - 64, tol_p, "#38BDF8", p_in)

            else:
                is_side = frame >= f_trans + 26
                typography.draw_text(c, "Show Translation", bx, by + 18, 19.0, tokens.argb("#F0FAF6", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                typography.draw_text(c, "Bilingual lyrics right inside the floating window", bx, by + 44, 14.0, tokens.argb("#8DA89E", 0.88 * p_in), tokens.FONT_REGULAR, center_y=True)
                _draw_switch(c, panel_x + panel_w - 54, by + 26, True, p_in)

                r2y = by + 108
                typography.draw_text(c, "Preferred Language", bx, r2y, 18.0, tokens.argb("#CFE2DA", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                surfaces.draw_pill(c, bx, r2y + 20, "English  (Auto-detect source)", bg_color=tokens.argb("#1A2B3C", 0.96 * p_in), text_color=tokens.argb("#BFDBFE", p_in), border_color=tokens.argb("#60A5FA", 0.58 * p_in), size=16.0, height=40.0, pad_x=18.0, dot_color=tokens.argb("#60A5FA", p_in))

                typography.draw_text(c, "Translation Display Mode", col2_x, r2y, 18.0, tokens.argb("#CFE2DA", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                r_st = surfaces.draw_pill(
                    c, col2_x, r2y + 20, "Stacked",
                    bg_color=tokens.argb("#114534" if not is_side else "#1B262C", 0.96 * p_in),
                    text_color=tokens.argb("#A7F3D0" if not is_side else "#9BB0A7", p_in),
                    border_color=tokens.argb("#34D399" if not is_side else "#FFFFFF", (0.80 if not is_side else 0.14) * p_in),
                    size=16.0, height=40.0, pad_x=18.0,
                )
                surfaces.draw_pill(
                    c, r_st[2] + 12.0, r2y + 20, "Side-by-side",
                    bg_color=tokens.argb("#114534" if is_side else "#1B262C", 0.96 * p_in),
                    text_color=tokens.argb("#A7F3D0" if is_side else "#9BB0A7", p_in),
                    border_color=tokens.argb("#34D399" if is_side else "#FFFFFF", (0.80 if is_side else 0.14) * p_in),
                    size=16.0, height=40.0, pad_x=18.0,
                )

                r3y = by + 226
                typography.draw_text(c, "Built-in AI Translator", bx, r3y, 18.0, tokens.argb("#F0FAF6", p_in), tokens.FONT_SEMIBOLD, center_y=True)
                typography.draw_text(c, "Built-in AI translation  ·  Instant shared cache  ·  Private local .lrc", bx, r3y + 26, 14.5, tokens.argb("#9CB5AA", 0.90 * p_in), tokens.FONT_REGULAR, center_y=True)
                surfaces.draw_pill(c, bx, r3y + 52, "Built-in AI", bg_color=tokens.argb("#123C2E", 0.95 * p_in), text_color=tokens.argb("#6EE7B7", p_in), border_color=tokens.argb("#34D399", 0.65 * p_in), size=15.5, height=38.0, pad_x=18.0, dot_color=tokens.argb("#34D399", p_in))
                surfaces.draw_pill(c, bx + 150, r3y + 52, "Shared Instant Cache", bg_color=tokens.argb("#172B44", 0.95 * p_in), text_color=tokens.argb("#93C5FD", p_in), border_color=tokens.argb("#60A5FA", 0.58 * p_in), size=15.5, height=38.0, pad_x=18.0, dot_color=tokens.argb("#60A5FA", p_in))

        c.restore()
        cur_y += card_h + 16.0

    rgb = target.to_rgb()

    for hit_f, h_col in ((f_start + 4, "#C084FC"), (f_vis, "#38BDF8"), (f_trans, "#60A5FA")):
        if hit_f <= frame <= hit_f + 18:
            u = (frame - hit_f) / 18.0
            from . import transitions as _tr
            rgb = _tr.emerald_contact_spill(rgb, tuple(round(v) for v in ov_rect), math.sin(math.pi * u) * 0.72, color_hex=h_col, radius=24.0, corner_radius=20.0)

    return apply_cinema_grain(rgb, frame)
