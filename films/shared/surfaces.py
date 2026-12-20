"""Authentic Floating Lyrics UI surface renderers built with Skia.

All colors, proportions, controls, and typography derive directly from
floating-lyric-web and flutter-floating-lyric (master + PRs #387, #391, #394).
"""

from __future__ import annotations

import math
from functools import lru_cache

import cv2
import numpy as np
import skia as sk

from . import tokens
from .typography import draw_karaoke_line, draw_text, measure_text


@lru_cache(maxsize=1)
def load_app_icon() -> sk.Image:
    """Load the official Floating Lyrics app icon from public/app-icon.png."""
    data = sk.Data.MakeFromFileName(str(tokens.APP_ICON_PATH))
    img = sk.Image.MakeFromEncoded(data)
    if img is None:
        raise FileNotFoundError(f"Could not decode app icon at {tokens.APP_ICON_PATH}")
    return img


def draw_app_icon(canvas: sk.Canvas, x: float, y: float, size: float, *, shadow: bool = True) -> None:
    """Draw the official app icon with authentic rounded squircle clipping and optional shadow."""
    img = load_app_icon()
    rect = sk.Rect.MakeXYWH(x, y, size, size)
    rad = size * 0.235
    rrect = sk.RRect.MakeRectXY(rect, rad, rad)

    if shadow:
        sp = sk.Paint(AntiAlias=True, Color=tokens.argb("#15201D", 0.16))
        sp.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, size * 0.10))
        canvas.save()
        canvas.translate(0, size * 0.06)
        canvas.drawRRect(rrect, sp)
        canvas.restore()

    canvas.save()
    canvas.clipRRect(rrect, doAntiAlias=True)
    sampling = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
    canvas.drawImageRect(img, rect, sampling)
    canvas.restore()


@lru_cache(maxsize=8)
def _cached_backdrop_rgba(stage_tint: str, stage_rect: tuple[float, float, float, float] | None) -> np.ndarray:
    """Pre-render static paper + architectural stage card once into a contiguous RGBA array."""
    ds = make_surface()
    canvas = ds.canvas
    canvas.clear(tokens.argb(tokens.PAPER, 1.0))

    bg_shader = sk.GradientShader.MakeRadial(
        center=(960.0, 120.0),
        radius=1280.0,
        colors=[tokens.argb(tokens.WHITE, 0.85), tokens.argb(tokens.PAPER, 0.0)],
        positions=[0.0, 1.0],
    )
    canvas.drawRect(
        sk.Rect.MakeXYWH(0, 0, tokens.WIDTH, tokens.HEIGHT),
        sk.Paint(Shader=bg_shader),
    )

    if stage_rect is not None:
        sx, sy, sw, sh = stage_rect
        rrect = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx, sy, sw, sh), 36.0, 36.0)
        canvas.drawRRect(rrect, sk.Paint(AntiAlias=True, Color=tokens.argb(stage_tint, 1.0)))
        glow = sk.GradientShader.MakeRadial(
            center=(sx + sw * 0.48, sy + sh * 0.18),
            radius=sw * 0.62,
            colors=[tokens.argb(tokens.WHITE, 0.72), tokens.argb(tokens.WHITE, 0.0)],
            positions=[0.0, 1.0],
        )
        canvas.save()
        canvas.clipRRect(rrect, doAntiAlias=True)
        canvas.drawRect(sk.Rect.MakeXYWH(sx, sy, sw, sh), sk.Paint(Shader=glow))
        canvas.restore()
        border = sk.Paint(
            AntiAlias=True,
            Style=sk.Paint.kStroke_Style,
            StrokeWidth=1.5,
            Color=tokens.argb("#0F1F1A", 0.06),
        )
        canvas.drawRRect(rrect, border)
    return ds.buf.copy()


def draw_paper_backdrop(
    target: DirectSurface | sk.Canvas,
    *,
    stage_tint: str = tokens.STAGE_SAGE,
    stage_rect: tuple[float, float, float, float] | None = None,
) -> None:
    """Copy pre-baked Apple-inspired warm paper ground + architectural stage card in <1ms."""
    rgba = _cached_backdrop_rgba(stage_tint, stage_rect)
    if isinstance(target, DirectSurface):
        np.copyto(target.buf, rgba)
    else:
        img = sk.Image.fromarray(rgba, colorType=sk.ColorType.kRGBA_8888_ColorType)
        target.drawImage(img, 0, 0)


def _draw_phone_app_screen(
    canvas: sk.Canvas,
    x: float,
    y: float,
    w: float,
    h: float,
    mode: int,
    play_progress: float,
    t: float,
) -> None:
    """Draw one Android app inside the phone screen (0=Music, 1=Journal, 2=Discover)."""
    if mode == 0:
        # Music Player (warm cream editorial player matching ProductScene)
        canvas.drawRect(sk.Rect.MakeXYWH(x, y, w, h), sk.Paint(Color=tokens.argb("#FAF6EE", 1.0)))
        draw_text(canvas, "Your Music", x + 26, y + 66, 20, tokens.argb(tokens.INK, 0.90), tokens.FONT_SEMIBOLD)
        draw_text(canvas, "Playing", x + w - 26, y + 66, 15, tokens.argb(tokens.BRAND_GREEN, 0.95), tokens.FONT_SEMIBOLD, align=1.0)

        # Cover Art matching floating-lyric-web .cover-art
        art_x, art_y, art_w, art_h = x + 26, y + 92, w - 52, 232
        art_rrect = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(art_x, art_y, art_w, art_h), 18, 18)
        art_grad = sk.GradientShader.MakeLinear(
            points=[(art_x, art_y), (art_x + art_w * 0.4, art_y + art_h)],
            colors=[tokens.argb("#E1BDA2"), tokens.argb("#C69676"), tokens.argb("#8D997F")],
            positions=[0.0, 0.55, 1.0],
        )
        canvas.save()
        canvas.clipRRect(art_rrect, doAntiAlias=True)
        canvas.drawRect(sk.Rect.MakeXYWH(art_x, art_y, art_w, art_h), sk.Paint(Shader=art_grad))
        # Sun
        sun_p = sk.Paint(AntiAlias=True, Color=tokens.argb("#F3D9B5", 0.95))
        canvas.drawCircle(art_x + art_w * 0.38, art_y + 76, 44, sun_p)
        # Back & front hills
        canvas.drawOval(sk.Rect.MakeXYWH(art_x - 80, art_y + 135, art_w + 90, 170), sk.Paint(AntiAlias=True, Color=tokens.argb("#8B967E")))
        canvas.drawOval(sk.Rect.MakeXYWH(art_x + 30, art_y + 158, art_w + 80, 170), sk.Paint(AntiAlias=True, Color=tokens.argb("#516B5F")))
        canvas.restore()

        draw_text(canvas, "NOW PLAYING", x + 26, y + 360, 12, tokens.argb("#66635D", 0.9), tokens.FONT_SEMIBOLD, tracking=0.08)
        draw_text(canvas, "Small Hours", x + 26, y + 402, 32, tokens.argb(tokens.INK, 0.96), tokens.FONT_BOLD, tracking=-0.03)
        draw_text(canvas, "Floating Lyrics · Studio", x + 26, y + 430, 16, tokens.argb("#696760", 0.9), tokens.FONT_REGULAR)

        # Playback scrubber
        bar_x, bar_y, bar_w = x + 26, y + 474, w - 52
        canvas.drawRRect(
            sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bar_x, bar_y, bar_w, 5), 2.5, 2.5),
            sk.Paint(AntiAlias=True, Color=tokens.argb("#D4D3CC")),
        )
        canvas.drawRRect(
            sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bar_x, bar_y, bar_w * max(0.05, min(1.0, play_progress)), 5), 2.5, 2.5),
            sk.Paint(AntiAlias=True, Color=tokens.argb("#2E4A3E")),
        )
        # Animated equalizer bars right of time
        for i in range(4):
            bh = 6 + 9 * abs(math.sin(t * (5.2 + i * 1.1) + i))
            canvas.drawRRect(
                sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + w - 48 + i * 6, y + 494 - bh, 3.5, bh), 1.5, 1.5),
                sk.Paint(AntiAlias=True, Color=tokens.argb(tokens.BRAND_GREEN, 0.85)),
            )
        cur_sec = int(play_progress * 68)
        draw_text(canvas, f"0:{cur_sec:02d}", x + 26, y + 496, 13, tokens.argb("#66635D", 0.85), tokens.FONT_SEMIBOLD, tnum=True)

        # Play controls row
        cy = y + 548
        cx = x + w / 2.0
        canvas.drawCircle(cx, cy, 28, sk.Paint(AntiAlias=True, Color=tokens.argb(tokens.INK, 0.94)))
        # Pause icon bars
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(cx - 8, cy - 10, 5, 20), 2, 2), sk.Paint(AntiAlias=True, Color=tokens.argb(tokens.WHITE)))
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(cx + 3, cy - 10, 5, 20), 2, 2), sk.Paint(AntiAlias=True, Color=tokens.argb(tokens.WHITE)))
        # Prev/next subtle triangles
        for sign in (-1, 1):
            tx = cx + sign * 76
            path = sk.Path()
            path.moveTo(tx + sign * 10, cy)
            path.lineTo(tx - sign * 6, cy - 9)
            path.lineTo(tx - sign * 6, cy + 9)
            path.close()
            canvas.drawPath(path, sk.Paint(AntiAlias=True, Color=tokens.argb(tokens.INK, 0.65)))

    elif mode == 1:
        # Reading / Journal App
        canvas.drawRect(sk.Rect.MakeXYWH(x, y, w, h), sk.Paint(Color=tokens.argb("#FFFFFF", 1.0)))
        draw_text(canvas, "Journal", x + 26, y + 66, 20, tokens.argb(tokens.INK, 0.90), tokens.FONT_SEMIBOLD)
        draw_text(canvas, "Today", x + w - 26, y + 66, 14, tokens.argb(tokens.MUTED, 0.85), tokens.FONT_REGULAR, align=1.0)
        canvas.drawRRect(
            sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 26, y + 92, w - 52, 130), 18, 18),
            sk.Paint(AntiAlias=True, Color=tokens.argb("#EDF4F0")),
        )
        draw_text(canvas, "MORNING NOTE", x + 44, y + 126, 11, tokens.argb(tokens.BRAND_GREEN), tokens.FONT_SEMIBOLD, tracking=0.08)
        draw_text(canvas, "Room to breathe.", x + 44, y + 164, 27, tokens.argb(tokens.INK), tokens.FONT_BOLD, tracking=-0.03)
        draw_text(canvas, "A slower start with coffee and rain.", x + 44, y + 194, 14, tokens.argb(tokens.MUTED), tokens.FONT_REGULAR)
        # Clean abstract reading skeleton rows
        for row_i in range(6):
            ry = y + 256 + row_i * 50
            rw = (w - 52) * (0.94 if row_i % 3 != 2 else 0.66)
            canvas.drawRRect(
                sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 26, ry, rw, 10), 5, 5),
                sk.Paint(AntiAlias=True, Color=tokens.argb("#E6E6E2")),
            )
            canvas.drawRRect(
                sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 26, ry + 18, rw * 0.78, 8), 4, 4),
                sk.Paint(AntiAlias=True, Color=tokens.argb("#F0F0EC")),
            )

    else:
        # Discover / Browsing App
        canvas.drawRect(sk.Rect.MakeXYWH(x, y, w, h), sk.Paint(Color=tokens.argb("#F5F6FA", 1.0)))
        draw_text(canvas, "Discover", x + 26, y + 66, 20, tokens.argb(tokens.INK, 0.90), tokens.FONT_SEMIBOLD)
        # Search bar pill
        canvas.drawRRect(
            sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 26, y + 86, w - 52, 42), 21, 21),
            sk.Paint(AntiAlias=True, Color=tokens.argb(tokens.WHITE)),
        )
        draw_text(canvas, "Weekend trails & playlists", x + 46, y + 112, 14, tokens.argb(tokens.MUTED, 0.8), tokens.FONT_REGULAR)
        # Two editorial feed cards
        cards = [
            ("#DCE6F5", "SAVED PLACES", "Coastline walk at dusk"),
            ("#E2ECE7", "LISTENING", "Late-night acoustic picks"),
        ]
        for idx, (bg_hex, tag, heading) in enumerate(cards):
            cy = y + 152 + idx * 194
            canvas.drawRRect(
                sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 26, cy, w - 52, 174), 20, 20),
                sk.Paint(AntiAlias=True, Color=tokens.argb(tokens.WHITE)),
            )
            canvas.drawRRect(
                sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x + 40, cy + 14, w - 80, 82), 12, 12),
                sk.Paint(AntiAlias=True, Color=tokens.argb(bg_hex)),
            )
            draw_text(canvas, tag, x + 42, cy + 122, 11, tokens.argb(tokens.MUTED), tokens.FONT_SEMIBOLD, tracking=0.07)
            draw_text(canvas, heading, x + 42, cy + 150, 17.5, tokens.argb(tokens.INK), tokens.FONT_SEMIBOLD, tracking=-0.02)


def draw_android_phone(
    canvas: sk.Canvas,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    app_from: int = 0,
    app_to: int = 0,
    app_slide_p: float = 0.0,
    play_progress: float = 0.25,
    t: float = 0.0,
) -> None:
    """Draw a sleek Android handset with live app content and smooth horizontal app switching."""
    outer_rect = sk.Rect.MakeXYWH(x, y, w, h)
    outer_rrect = sk.RRect.MakeRectXY(outer_rect, 48.0, 48.0)

    # Layered soft elevation shadow (fast vector rings, zero 1080p CPU blur stall)
    for k, (dy_s, spread, a_s) in enumerate(((26, 20, 0.045), (18, 12, 0.065), (10, 5, 0.085), (4, 1, 0.09))):
        canvas.drawRRect(
            sk.RRect.MakeRectXY(
                sk.Rect.MakeXYWH(x + 8 - spread, y + dy_s - spread * 0.5, w + spread * 2, h + spread * 1.5),
                48.0 + spread * 0.5,
                48.0 + spread * 0.5,
            ),
            sk.Paint(AntiAlias=True, Color=tokens.argb("#1D2E29", a_s)),
        )

    # Metallic titanium/graphite frame
    bezel_grad = sk.GradientShader.MakeLinear(
        points=[(x, y), (x + w, y + h)],
        colors=[tokens.argb("#6C7473"), tokens.argb("#171D1D"), tokens.argb("#2E3736"), tokens.argb("#7F8884")],
        positions=[0.0, 0.22, 0.82, 1.0],
    )
    canvas.drawRRect(outer_rrect, sk.Paint(AntiAlias=True, Shader=bezel_grad))

    pad = 10.0
    sx, sy, sw, sh_h = x + pad, y + pad, w - 2 * pad, h - 2 * pad
    screen_rrect = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx, sy, sw, sh_h), 38.0, 38.0)

    canvas.save()
    canvas.clipRRect(screen_rrect, doAntiAlias=True)

    if app_from == app_to or app_slide_p <= 0.0:
        _draw_phone_app_screen(canvas, sx, sy, sw, sh_h, app_from, play_progress, t)
    elif app_slide_p >= 1.0:
        _draw_phone_app_screen(canvas, sx, sy, sw, sh_h, app_to, play_progress, t)
    else:
        dx = -sw * app_slide_p
        _draw_phone_app_screen(canvas, sx + dx, sy, sw, sh_h, app_from, play_progress, t)
        _draw_phone_app_screen(canvas, sx + sw + dx, sy, sw, sh_h, app_to, play_progress, t)

    # Status bar & punch-hole camera
    draw_text(canvas, "9:41", sx + 26, sy + 27, 13, tokens.argb(tokens.INK, 0.85), tokens.FONT_SEMIBOLD, tnum=True)
    canvas.drawCircle(sx + sw / 2.0, sy + 20, 6.5, sk.Paint(AntiAlias=True, Color=tokens.argb("#141919")))
    # Battery pill
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw - 46, sy + 16, 22, 11), 3, 3),
        sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.5, Color=tokens.argb(tokens.INK, 0.72)),
    )
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw - 43.5, sy + 18.5, 15, 6), 1.5, 1.5),
        sk.Paint(AntiAlias=True, Color=tokens.argb(tokens.INK, 0.78)),
    )
    # Gesture navigation home pill
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + sw / 2.0 - 48, sy + sh_h - 14, 96, 4.5), 2.25, 2.25),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#252A28", 0.72)),
    )
    canvas.restore()

    # Subtle inner glass rim
    canvas.drawRRect(
        screen_rrect,
        sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.0, Color=tokens.argb("#121716", 0.9)),
    )


def draw_pill(
    canvas: sk.Canvas,
    x: float,
    y: float,
    text: str,
    *,
    bg_color: int,
    text_color: int,
    border_color: int | None = None,
    size: float = 16.0,
    pad_x: float = 16.0,
    height: float = 36.0,
    font_path: str = tokens.FONT_SEMIBOLD,
    dot_color: int | None = None,
) -> tuple[float, float, float, float]:
    """Draw a rounded pill chip starting at (x, y) and return its rect (l, t, r, b)."""
    adv, _ = measure_text(text, size, font_path)
    dot_extra = 14.0 if dot_color is not None else 0.0
    w = adv + pad_x * 2.0 + dot_extra
    rect = sk.Rect.MakeXYWH(x, y, w, height)
    rrect = sk.RRect.MakeRectXY(rect, height / 2.0, height / 2.0)
    canvas.drawRRect(rrect, sk.Paint(AntiAlias=True, Color=bg_color))
    if border_color is not None:
        canvas.drawRRect(
            rrect,
            sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.4, Color=border_color),
        )
    tx = x + pad_x
    if dot_color is not None:
        canvas.drawCircle(tx + 4.0, y + height / 2.0, 4.0, sk.Paint(AntiAlias=True, Color=dot_color))
        tx += 14.0
    draw_text(canvas, text, tx, y + height / 2.0, size, text_color, font_path, center_y=True, tnum=True)
    return (x, y, x + w, y + height)


def draw_floating_overlay(
    canvas: sk.Canvas,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    track_label: str = "Small Hours · Floating Lyrics",
    prev_line: str = "",
    active_line: str = "The city settles into blue",
    next_line: str = "A little light comes drifting through",
    line_slide_dy: float = 0.0,
    is_korean: bool = False,
    pronunciation: str = "",
    pron_p: float = 0.0,
    translation: str = "",
    trans_p: float = 0.0,
    next_pron: str = "",
    next_trans: str = "",
    timing_bar_p: float = 0.0,
    timing_offset_str: str = "0.0s",
    sync_status: str = "Synced",
    sync_is_locked: bool = True,
    nudge_press: float = 0.0,
    version_pill: str = "",
    version_highlight: float = 0.0,
    byok_p: float = 0.0,
    stage_btn_highlight: float = 0.0,
    progress: float = 0.35,
    alpha: float = 1.0,
) -> dict[str, tuple[float, float, float, float]]:
    """Render the authentic dark translucent Floating Lyrics overlay window.

    Returns key interactive sub-rects (e.g. 'nudge_pill', 'stage_btn', 'active_band')
    so callers can target fx.spill contact glows cleanly.
    """
    rects: dict[str, tuple[float, float, float, float]] = {}
    if alpha <= 0.01:
        return rects

    rect = sk.Rect.MakeXYWH(x, y, w, h)
    rrect = sk.RRect.MakeRectXY(rect, 28.0, 28.0)

    # Crisp layered elevation shadow
    for dy_s, spread, a_s in ((18, 12, 0.085), (6, 2, 0.10)):
        canvas.drawRRect(
            sk.RRect.MakeRectXY(
                sk.Rect.MakeXYWH(x - spread, y + dy_s - spread * 0.35, w + spread * 2, h + spread * 1.15),
                28.0 + spread * 0.4,
                28.0 + spread * 0.4,
            ),
            sk.Paint(AntiAlias=True, Color=tokens.argb("#0E1916", a_s * alpha)),
        )

    # Dark translucent glass body (#1B2925 @ 95% with subtle top sheen)
    canvas.drawRRect(rrect, sk.Paint(AntiAlias=True, Color=tokens.argb("#1B2925", 0.95 * alpha)))

    # Crisp subtle glass rim
    canvas.drawRRect(
        rrect,
        sk.Paint(
            AntiAlias=True,
            Style=sk.Paint.kStroke_Style,
            StrokeWidth=1.5,
            Color=tokens.argb(tokens.WHITE, 0.16 * alpha),
        ),
    )

    canvas.save()
    canvas.clipRRect(rrect, doAntiAlias=True)

    # ── Top Chrome Header (matches _OverlayHeader + LyricsDemo titlebar) ──
    draw_app_icon(canvas, x + 22, y + 18, 28, shadow=False)
    draw_text(
        canvas,
        track_label,
        x + 62,
        y + 32,
        17.5,
        tokens.argb(tokens.OVERLAY_CONTEXT_LYRIC, 0.90 * alpha),
        tokens.FONT_KR_REGULAR if is_korean else tokens.FONT_SEMIBOLD,
        center_y=True,
    )

    # Top-right action badge (dynamically right-aligned to x + w - 22)
    sb_label = "Lyric Stage"
    sb_adv, _ = measure_text(sb_label, 13.5, tokens.FONT_SEMIBOLD)
    sb_dot = 14.0 if stage_btn_highlight > 0.2 else 0.0
    sb_w = sb_adv + 28.0 + sb_dot
    stage_x = x + w - 22.0 - sb_w
    stage_y = y + 17
    sb_bg = tokens.argb("#1F4B3B" if stage_btn_highlight > 0.2 else "#2A3B36", (0.95 if stage_btn_highlight > 0.2 else 0.85) * alpha)
    sb_fg = tokens.argb("#86EFAC" if stage_btn_highlight > 0.2 else "#D1E2DA", alpha)
    sb_bd = tokens.argb("#34D399", (0.85 * stage_btn_highlight + 0.15) * alpha)
    rects["stage_btn"] = draw_pill(
        canvas,
        stage_x,
        stage_y,
        sb_label,
        bg_color=sb_bg,
        text_color=sb_fg,
        border_color=sb_bd,
        size=13.5,
        pad_x=14.0,
        height=30.0,
        dot_color=tokens.argb("#34D399", alpha) if stage_btn_highlight > 0.2 else None,
    )

    # Subtle header divider
    canvas.drawLine(
        x + 20, y + 60, x + w - 20, y + 60,
        sk.Paint(Color=tokens.argb(tokens.WHITE, 0.09 * alpha), StrokeWidth=1.0),
    )

    # ── Lyric Viewport (AdaptiveLyricView faithful layout) ────────────────
    body_top = y + 68
    footer_h = 68.0 if (timing_bar_p > 0.05 or byok_p > 0.05 or version_pill) else 46.0
    body_bot = y + h - footer_h
    body_rect = sk.Rect.MakeLTRB(x + 24, body_top, x + w - 24, body_bot)

    canvas.save()
    canvas.clipRect(body_rect)

    lyric_font_bold = tokens.FONT_KR_BOLD if is_korean else tokens.FONT_BOLD
    lyric_font_reg = tokens.FONT_KR_REGULAR if is_korean else tokens.FONT_REGULAR

    # Choose scale cleanly based on card width
    wide = w >= 680
    active_sz = 42.0 if wide else 31.5
    context_sz = 23.0 if wide else 18.5
    pron_sz = 21.0 if wide else 17.5
    trans_sz = 23.0 if wide else 18.5

    # Vertical anchor of active lyric block with generous interior breathing room
    pron_gap = 38.0 * pron_p if pronunciation else 0.0
    trans_gap = 38.0 * trans_p if translation else 0.0
    extra_block_h = pron_gap + trans_gap
    center_y = (body_top + body_bot) * 0.5 - extra_block_h * 0.34 + line_slide_dy

    # Subtle active band backdrop highlight
    band_top = center_y - active_sz * 0.78
    band_bot = center_y + active_sz * 0.62 + extra_block_h
    band_rect = sk.Rect.MakeLTRB(x + 26, band_top, x + w - 26, band_bot)
    canvas.drawRRect(
        sk.RRect.MakeRectXY(band_rect, 18.0, 18.0),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#B9EDCE", (0.09 if sync_is_locked else 0.04) * alpha)),
    )
    rects["active_band"] = (x + 26, band_top, x + w - 26, band_bot)

    # Left vertical sync accent bar
    bar_col = tokens.OVERLAY_ACTIVE_LYRIC if sync_is_locked else "#F59E0B"
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(x + 28, band_top + 12, x + 33.5, band_bot - 12), 2.75, 2.75),
        sk.Paint(AntiAlias=True, Color=tokens.argb(bar_col, 0.94 * alpha)),
    )

    text_x = x + 50

    # Previous line (dimmed context)
    if prev_line:
        draw_text(
            canvas,
            prev_line,
            text_x,
            band_top - 24,
            context_sz,
            tokens.argb(tokens.OVERLAY_CONTEXT_LYRIC, 0.48 * alpha),
            lyric_font_reg,
            center_y=True,
        )

    # Active lyric line (mint luminous)
    draw_text(
        canvas,
        active_line,
        text_x,
        center_y,
        active_sz,
        tokens.argb(tokens.OVERLAY_ACTIVE_LYRIC if sync_is_locked else "#FDE68A", alpha),
        lyric_font_bold,
        tracking=-0.02,
        center_y=True,
    )

    cur_y = center_y + active_sz * 0.92
    # Inline Offline Pronunciation (Revised Romanization)
    if pronunciation and pron_p > 0.01:
        draw_text(
            canvas,
            pronunciation,
            text_x,
            cur_y + 6.0 * (1.0 - pron_p),
            pron_sz,
            tokens.argb(tokens.OVERLAY_PRONUNCIATION, 0.96 * pron_p * alpha),
            tokens.FONT_SEMIBOLD,
            center_y=True,
        )
        cur_y += 38.0 * pron_p

    # AI Translation line (clean italic)
    if translation and trans_p > 0.01:
        draw_text(
            canvas,
            translation,
            text_x,
            cur_y + 8.0 * (1.0 - trans_p),
            trans_sz,
            tokens.argb(tokens.OVERLAY_TRANSLATION, 0.95 * trans_p * alpha),
            tokens.FONT_ITALIC,
            center_y=True,
        )
        cur_y += 38.0 * trans_p

    # Next upcoming lyric line
    if next_line:
        ny = band_bot + 28
        draw_text(
            canvas,
            next_line,
            text_x,
            ny,
            context_sz + 0.5,
            tokens.argb(tokens.OVERLAY_CONTEXT_LYRIC, 0.68 * alpha),
            lyric_font_reg,
            center_y=True,
        )
        if next_pron and pron_p > 0.5:
            draw_text(
                canvas,
                next_pron,
                text_x,
                ny + 26,
                15.0,
                tokens.argb(tokens.OVERLAY_PRONUNCIATION, 0.60 * pron_p * alpha),
                tokens.FONT_REGULAR,
                center_y=True,
            )
        if next_trans and trans_p > 0.5:
            draw_text(
                canvas,
                next_trans,
                text_x,
                ny + (48 if next_pron else 26),
                15.5,
                tokens.argb(tokens.OVERLAY_TRANSLATION, 0.58 * trans_p * alpha),
                tokens.FONT_ITALIC,
                center_y=True,
            )

    canvas.restore()

    # ── Footer Controls / Status Strip ────────────────────────────────────
    fy = y + h - footer_h
    canvas.drawLine(
        x + 20, fy, x + w - 20, fy,
        sk.Paint(Color=tokens.argb(tokens.WHITE, 0.09 * alpha), StrokeWidth=1.0),
    )

    if timing_bar_p > 0.05:
        # Authentic Timing Nudge & Version Switcher bar
        py = fy + 16
        px = x + 24
        # Status pill
        st_bg = tokens.argb("#153A2E" if sync_is_locked else "#452E10", timing_bar_p * alpha)
        st_fg = tokens.argb("#6EE7B7" if sync_is_locked else "#FCD34D", timing_bar_p * alpha)
        r0 = draw_pill(canvas, px, py, f"{sync_status}  {timing_offset_str}", bg_color=st_bg, text_color=st_fg, size=15.0, height=36.0, dot_color=st_fg)
        px = r0[2] + 12

        # Nudge buttons (-0.1s / +0.4s)
        r_minus = draw_pill(canvas, px, py, "-0.1s", bg_color=tokens.argb("#273934", timing_bar_p * alpha), text_color=tokens.argb("#D5E4DD", timing_bar_p * alpha), size=14.5, height=36.0, pad_x=14)
        px = r_minus[2] + 8
        plus_bg = tokens.argb("#10A37F" if nudge_press > 0.2 else "#273934", timing_bar_p * alpha)
        plus_fg = tokens.argb("#FFFFFF" if nudge_press > 0.2 else "#D5E4DD", timing_bar_p * alpha)
        r_plus = draw_pill(canvas, px, py, "+0.4s", bg_color=plus_bg, text_color=plus_fg, border_color=tokens.argb("#6EE7B7", (0.9 * nudge_press + 0.15) * timing_bar_p * alpha), size=14.5, height=36.0, pad_x=14)
        rects["nudge_pill"] = r_plus
        px = r_plus[2] + 14

        if version_pill:
            vp_bg = tokens.argb("#1B4335" if version_highlight > 0.2 else "#243430", timing_bar_p * alpha)
            vp_fg = tokens.argb("#A7F3D0" if version_highlight > 0.2 else "#C8D8D0", timing_bar_p * alpha)
            vp_bd = tokens.argb("#34D399", (0.85 * version_highlight + 0.12) * timing_bar_p * alpha)
            rects["version_pill"] = draw_pill(canvas, px, py, version_pill, bg_color=vp_bg, text_color=vp_fg, border_color=vp_bd, size=14.5, height=36.0, pad_x=16)

    elif byok_p > 0.05 or pron_p > 0.05:
        # Language understanding controls: Offline Pronunciation + AI Translation + Free BYOK
        py = fy + 16
        px = x + 24
        p_on = pron_p > 0.3
        r1 = draw_pill(
            canvas, px, py,
            "Pronunciation · Offline" if p_on else "Pronunciation",
            bg_color=tokens.argb("#153A2E" if p_on else "#253531", alpha),
            text_color=tokens.argb("#7AE5BA" if p_on else "#B6C4BC", alpha),
            border_color=tokens.argb("#34D399", (0.75 if p_on else 0.10) * alpha),
            size=14.5, height=36.0,
            dot_color=tokens.argb("#34D399", alpha) if p_on else None,
        )
        rects["pron_pill"] = r1
        px = r1[2] + 10

        t_on = trans_p > 0.3
        r2 = draw_pill(
            canvas, px, py,
            "AI Translate · EN" if t_on else "AI Translate",
            bg_color=tokens.argb("#183E35" if t_on else "#253531", alpha),
            text_color=tokens.argb("#B9EDCE" if t_on else "#B6C4BC", alpha),
            border_color=tokens.argb("#6EE7B7", (0.75 if t_on else 0.10) * alpha),
            size=14.5, height=36.0,
            dot_color=tokens.argb("#6EE7B7", alpha) if t_on else None,
        )
        rects["trans_pill"] = r2
        px = r2[2] + 10

        if byok_p > 0.05:
            rects["byok_pill"] = draw_pill(
                canvas, px, py,
                "Free BYOK · OpenAI / Gemini / Claude",
                bg_color=tokens.argb("#1C3245", byok_p * alpha),
                text_color=tokens.argb("#93C5FD", byok_p * alpha),
                border_color=tokens.argb("#60A5FA", 0.55 * byok_p * alpha),
                size=14.0, height=36.0, pad_x=14,
            )

    else:
        # Standard compact footer with live progress bar
        bar_x, bar_y, bar_w = x + 24, fy + 21, w - 130
        canvas.drawRRect(
            sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bar_x, bar_y, bar_w, 4.5), 2.25, 2.25),
            sk.Paint(AntiAlias=True, Color=tokens.argb(tokens.WHITE, 0.16 * alpha)),
        )
        canvas.drawRRect(
            sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bar_x, bar_y, bar_w * max(0.04, min(1.0, progress)), 4.5), 2.25, 2.25),
            sk.Paint(AntiAlias=True, Color=tokens.argb(tokens.OVERLAY_ACTIVE_LYRIC, 0.90 * alpha)),
        )
        draw_text(
            canvas,
            "Live Sync",
            x + w - 24,
            fy + 23,
            13.5,
            tokens.argb(tokens.OVERLAY_ACTIVE_LYRIC, 0.85 * alpha),
            tokens.FONT_SEMIBOLD,
            align=1.0,
            center_y=True,
        )

    canvas.restore()
    return rects


_STAGE_BG_BUF = np.zeros((270, 480, 4), dtype=np.uint8)
_STAGE_BG_SURF = sk.Surface.MakeRasterDirect(
    sk.ImageInfo.Make(480, 270, sk.ColorType.kRGBA_8888_ColorType, sk.AlphaType.kPremul_AlphaType),
    _STAGE_BG_BUF,
)


def draw_lyric_stage(
    target: DirectSurface,
    t: float,
    stage_t: float,
    *,
    lines: list[dict],
    track_title: str = "Small Hours",
    artist: str = "Floating Lyrics",
    stage_duration: float = 8.4,
) -> None:
    """Render the Fullscreen Lyric Stage (/stage) with 60fps Pro Karaoke word-level sweep."""
    # Render smooth low-frequency ambient artwork backdrop at 480x270 and upscale via cv2 (~1.5ms total!)
    bgc = _STAGE_BG_SURF.getCanvas()
    bg = sk.GradientShader.MakeLinear(
        points=[(0.0, 0.0), (0.0, 270.0)],
        colors=[tokens.argb(tokens.STAGE_DARK_TOP), tokens.argb(tokens.STAGE_DARK_BG)],
        positions=[0.0, 1.0],
    )
    bgc.drawRect(sk.Rect.MakeXYWH(0, 0, 480, 270), sk.Paint(Shader=bg))

    orb1_x = (560.0 + 70.0 * math.sin(stage_t * 0.45)) * 0.25
    orb1_y = (340.0 + 40.0 * math.cos(stage_t * 0.35)) * 0.25
    g1 = sk.GradientShader.MakeRadial(
        center=(orb1_x, orb1_y),
        radius=170.0,
        colors=[tokens.argb(tokens.STAGE_DARK_GLOW_A, 0.65), tokens.argb(tokens.STAGE_DARK_GLOW_A, 0.0)],
        positions=[0.0, 1.0],
    )
    bgc.drawRect(sk.Rect.MakeXYWH(0, 0, 480, 270), sk.Paint(Shader=g1))

    orb2_x = (1420.0 - 60.0 * math.cos(stage_t * 0.40)) * 0.25
    orb2_y = (780.0 - 35.0 * math.sin(stage_t * 0.38)) * 0.25
    g2 = sk.GradientShader.MakeRadial(
        center=(orb2_x, orb2_y),
        radius=155.0,
        colors=[tokens.argb(tokens.STAGE_DARK_GLOW_B, 0.55), tokens.argb(tokens.STAGE_DARK_GLOW_B, 0.0)],
        positions=[0.0, 1.0],
    )
    bgc.drawRect(sk.Rect.MakeXYWH(0, 0, 480, 270), sk.Paint(Shader=g2))
    cv2.resize(_STAGE_BG_BUF, (tokens.WIDTH, tokens.HEIGHT), dst=target.buf, interpolation=cv2.INTER_LINEAR)
    canvas = target.canvas

    # ── Top Stage Bar (/stage authentic chrome) ───────────────────────────
    draw_app_icon(canvas, 76, 50, 42, shadow=False)
    draw_text(canvas, track_title, 134, 64, 21, tokens.argb(tokens.WHITE, 0.94), tokens.FONT_SEMIBOLD, center_y=True)
    draw_text(canvas, artist, 134, 86, 14.5, tokens.argb("#9CB5AA", 0.78), tokens.FONT_REGULAR, center_y=True)

    # Top-right Pro Karaoke Mode status chips (symmetrically right-aligned to WIDTH - 76)
    ai_adv, _ = measure_text("AI Timed", 14.5, tokens.FONT_SEMIBOLD)
    ai_w = ai_adv + 28.0
    pro_adv, _ = measure_text("Karaoke Mode · PRO", 15.5, tokens.FONT_SEMIBOLD)
    pro_w = pro_adv + 32.0 + 14.0
    right_margin = tokens.WIDTH - 76.0
    pro_x = right_margin - ai_w - 10.0 - pro_w
    r_pro = draw_pill(
        canvas,
        pro_x,
        52,
        "Karaoke Mode · PRO",
        bg_color=tokens.argb(tokens.PRO_PILL_BG, 0.95),
        text_color=tokens.argb(tokens.PRO_PILL_TEXT, 1.0),
        border_color=tokens.argb(tokens.PRO_PILL_BORDER, 0.55),
        size=15.5,
        height=38.0,
        pad_x=16.0,
        dot_color=tokens.argb("#34D399", 1.0),
    )
    draw_pill(
        canvas,
        r_pro[2] + 10,
        52,
        "AI Timed",
        bg_color=tokens.argb("#1A2624", 0.90),
        text_color=tokens.argb("#B6C9C0", 0.90),
        border_color=tokens.argb(tokens.WHITE, 0.14),
        size=14.5,
        height=38.0,
        pad_x=14.0,
    )

    # ── Scrolling Center Lyric Stack (60fps Word-Level Sweep) ─────────────
    # Determine continuous scroll index so active line glides smoothly to center Y=545
    active_idx = 0
    for idx, item in enumerate(lines):
        if stage_t >= item["start"]:
            active_idx = idx

    # Smooth transition between active rows
    scroll_pos = float(active_idx)
    if active_idx > 0:
        cur_start = lines[active_idx]["start"]
        dt = stage_t - cur_start
        if dt < 0.42:
            e = 1.0 - (1.0 - max(0.0, dt / 0.42)) ** 3
            scroll_pos = (active_idx - 1) + e

    row_gap = 136.0
    focal_y = 556.0

    # Clip lyric stage area with gentle vertical margins so top/bottom bars stay pristine
    canvas.save()
    canvas.clipRect(sk.Rect.MakeLTRB(0, 175, tokens.WIDTH, 925))

    for idx, item in enumerate(lines):
        rel = idx - scroll_pos
        y = focal_y + rel * row_gap
        if y < 140 or y > 960:
            continue
        dist = abs(rel)
        if dist < 0.55:
            # Active sweeping karaoke row
            scale_t = max(0.0, 1.0 - dist * 1.1)
            sz = 64.0 + 10.0 * scale_t
            draw_karaoke_line(
                canvas,
                item["words"],
                stage_t,
                tokens.WIDTH / 2.0,
                y,
                sz,
                font_path=tokens.FONT_BOLD,
                unswept_alpha=0.30,
                line_alpha=1.0,
            )
        else:
            # Past or upcoming context rows
            alpha = max(0.14, 0.40 - 0.12 * (dist - 1.0)) if rel < 0 else max(0.14, 0.30 - 0.08 * (dist - 1.0))
            full_text = " ".join(w for w, _, _ in item["words"])
            draw_text(
                canvas,
                full_text,
                tokens.WIDTH / 2.0,
                y,
                50.0,
                tokens.argb(tokens.STAGE_PAST_LYRIC if rel < 0 else tokens.STAGE_NEXT_LYRIC, alpha),
                tokens.FONT_SEMIBOLD,
                align=0.5,
                tracking=-0.02,
            )

    canvas.restore()

    # ── Bottom Stage Transport Scrubber ───────────────────────────────────
    bar_w = 920.0
    bar_x = (tokens.WIDTH - bar_w) / 2.0
    bar_y = 978.0
    prog = max(0.0, min(1.0, (stage_t + 1.8) / (stage_duration + 3.0)))
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bar_x, bar_y, bar_w, 5.0), 2.5, 2.5),
        sk.Paint(AntiAlias=True, Color=tokens.argb(tokens.WHITE, 0.16)),
    )
    canvas.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bar_x, bar_y, bar_w * prog, 5.0), 2.5, 2.5),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.94)),
    )
    # Playhead dot
    canvas.drawCircle(bar_x + bar_w * prog, bar_y + 2.5, 7.0, sk.Paint(AntiAlias=True, Color=tokens.argb(tokens.WHITE)))

    sec_cur = int(14 + stage_t)
    draw_text(canvas, f"0:{sec_cur:02d}", bar_x - 20, bar_y + 2.5, 15, tokens.argb("#9CB5AA", 0.85), tokens.FONT_SEMIBOLD, align=1.0, center_y=True, tnum=True)
    draw_text(canvas, "1:08", bar_x + bar_w + 20, bar_y + 2.5, 15, tokens.argb("#9CB5AA", 0.70), tokens.FONT_SEMIBOLD, align=0.0, center_y=True, tnum=True)


def draw_brand_lockup(target: DirectSurface, p_settle: float) -> None:
    """Optical-centered final brand signature on warm paper #FAFAF8.

    Completely stationary once p_settle == 1.0 (zero drift, zero late sparkle).
    """
    draw_paper_backdrop(target, stage_tint=tokens.STAGE_SAGE, stage_rect=None)
    canvas = target.canvas

    p = max(0.0, min(1.0, p_settle))
    icon_size = 152.0
    # Compute exact optical vertical layout centered around Y=540
    # Icon (152) + gap(34) + Wordmark (~68) + gap(22) + Tagline (~32) + gap(34) + Badge(44) = 386px
    top_y = (tokens.HEIGHT - 386.0) / 2.0 - 6.0

    # Subtle gentle settle into final optical center
    dy_icon = 16.0 * (1.0 - p)
    scale_icon = 0.92 + 0.08 * p
    cx = tokens.WIDTH / 2.0

    canvas.save()
    canvas.translate(cx, top_y + icon_size / 2.0 + dy_icon)
    canvas.scale(scale_icon, scale_icon)
    draw_app_icon(canvas, -icon_size / 2.0, -icon_size / 2.0, icon_size, shadow=True)
    canvas.restore()

    # Wordmark: Floating Lyrics
    p_text = max(0.0, min(1.0, (p - 0.12) / 0.88))
    dy_text = 14.0 * (1.0 - p_text)
    if p_text > 0.01:
        draw_text(
            canvas,
            "Floating Lyrics",
            cx,
            top_y + icon_size + 68.0 + dy_text,
            74.0,
            tokens.argb(tokens.INK, p_text),
            tokens.FONT_BOLD,
            align=0.5,
            tracking=-0.035,
            center_y=True,
        )
        draw_text(
            canvas,
            "Your lyrics. Over your apps.",
            cx,
            top_y + icon_size + 132.0 + dy_text * 1.15,
            32.0,
            tokens.argb(tokens.MUTED, 0.95 * p_text),
            tokens.FONT_REGULAR,
            align=0.5,
            tracking=-0.015,
            center_y=True,
        )

    # Android · Google Play callout pill
    p_pill = max(0.0, min(1.0, (p - 0.25) / 0.75))
    if p_pill > 0.01:
        label = "Available on Android  ·  Google Play"
        adv, _ = measure_text(label, 19.0, tokens.FONT_SEMIBOLD)
        pill_w = adv + 48.0 + 14.0
        pill_x = cx - pill_w / 2.0
        pill_y = top_y + icon_size + 186.0 + 10.0 * (1.0 - p_pill)
        draw_pill(
            canvas,
            pill_x,
            pill_y,
            label,
            bg_color=tokens.argb(tokens.INK, p_pill),
            text_color=tokens.argb(tokens.WHITE, p_pill),
            size=19.0,
            pad_x=24.0,
            height=46.0,
            dot_color=tokens.argb(tokens.ICON_NOTE_GREEN, p_pill),
        )


class DirectSurface:
    """Zero-copy NumPy-backed 1920x1080 RGBA_8888 Skia surface for ~1ms RGB export."""

    def __init__(self) -> None:
        self.buf = np.zeros((tokens.HEIGHT, tokens.WIDTH, 4), dtype=np.uint8)
        info = sk.ImageInfo.Make(
            tokens.WIDTH,
            tokens.HEIGHT,
            sk.ColorType.kRGBA_8888_ColorType,
            sk.AlphaType.kPremul_AlphaType,
        )
        self.surface = sk.Surface.MakeRasterDirect(info, self.buf)
        self.canvas = self.surface.getCanvas()

    def to_rgb(self) -> np.ndarray:
        return cv2.cvtColor(self.buf, cv2.COLOR_RGBA2RGB)


def surface_to_rgb(surface: DirectSurface) -> np.ndarray:
    """Convert a DirectSurface to contiguous (H, W, 3) uint8 RGB NumPy array in ~1.3ms."""
    return surface.to_rgb()


def make_surface() -> DirectSurface:
    """Create a NumPy-backed 1920x1080 RGBA_8888 Skia raster surface."""
    return DirectSurface()
