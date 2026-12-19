"""Floating Lyrics — Master Launch Film V2 (01-launch)
Cinema-grade 1920x1080 @ 60fps progressive Rec.709 H.264 MP4 + 48kHz stereo AAC.

Driven by Cinetic Studio v3 compositor operations (fx.split, fx.stamp, fx.bands,
fx.coarse_cut, fx.Transfer, fx.Front.from_mask, fx.spill, fx.rack) and
kinetic.SharedText, cut tightly to 129.0 BPM (KV — Pool, CC BY 4.0) + studio foley.

Usage:
    # Fast visual audit of all 7 hero keyframes (1080p PNGs):
    python films/01-launch/build.py --stills-only

    # Full 1080p60 Rec.709 master render + studio audio mix + contact sheet + 7 stills:
    python films/01-launch/build.py
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
import skia as sk

FILM_DIR = Path(__file__).resolve().parent
FILMS_ROOT = FILM_DIR.parent
if str(FILMS_ROOT) not in sys.path:
    sys.path.insert(0, str(FILMS_ROOT))

from shared import cinema, foley, surfaces, tokens, transitions, typography  # noqa: E402

if str(tokens.CINETIC_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(tokens.CINETIC_SCRIPTS_DIR))

import fx  # noqa: E402
import stage as st  # noqa: E402

# ── Master Timeline Constants (KV - Pool @ 129.0 BPM, 48 beats = 22.33s + 2.67s finale/decay) ──
SECONDS = 25.0
FPS = tokens.FPS
TOTAL_FRAMES = round(SECONDS * FPS)  # 1500 frames

AUDIO_DL = FILM_DIR / "audio" / "downloads"
MUSIC_PATH = AUDIO_DL / "kv-pool.mp3"

# 7 Hero Keyframe Stills covering every single beat + transition for visual director audit
HERO_STILLS = [
    ("01-kinetic-open", 88),         # 1.47s: fx.split ripping giant kinetic type open onto hero overlay
    ("02-over-any-app", 242),        # 4.03s: Razor-sharp Floating Lyrics pill over fx.stamp parallax app worlds
    ("03-macro-sync", 554),          # 9.23s: 2.2x bright studio macro, cleaned title, +0.2s locked, Studio Version ✓
    ("04-ink-translation", 760),     # 12.67s: Deep slate Hangul + fx.Transfer pronunciation + AI translation + Free BYOK
    ("05-stage-eruption", 884),      # 14.73s: Cellular fx.Front.from_mask + fx.spill erupting into Karaoke Stage
    ("06-karaoke-stage", 1072),      # 17.87s: Full-bleed Apple Music Sing Karaoke Stage with DOF + fx.spill bloom
    ("07-end-mark", 1455),           # 24.25s: Sculptural 168px icon + optical-centered brand finale hold
]

# Beat 6: Fullscreen Karaoke Stage 129 BPM bar-aligned word-level sweep (stage_t = t - 893/60)
KARAOKE_LINES = [
    {
        "start": 0.20,
        "words": [
            ("The", 0.30, 0.52),
            ("city", 0.54, 0.88),
            ("settles", 0.90, 1.32),
            ("into", 1.34, 1.62),
            ("blue", 1.64, 1.98),
        ],
    },
    {
        "start": 2.02,
        "words": [
            ("A", 2.06, 2.22),
            ("little", 2.24, 2.54),
            ("light", 2.56, 2.88),
            ("comes", 2.90, 3.18),
            ("drifting", 3.20, 3.54),
            ("through", 3.56, 3.84),
        ],
    },
    {
        "start": 3.88,
        "words": [
            ("We", 3.92, 4.10),
            ("take", 4.12, 4.38),
            ("the", 4.40, 4.56),
            ("long", 4.58, 4.88),
            ("way", 4.90, 5.14),
            ("home", 5.16, 5.42),
            ("tonight", 5.44, 5.72),
        ],
    },
    {
        "start": 5.76,
        "words": [
            ("And", 5.80, 5.96),
            ("keep", 5.98, 6.24),
            ("the", 6.26, 6.40),
            ("quiet", 6.42, 6.76),
            ("in", 6.78, 6.92),
            ("our", 6.94, 7.10),
            ("sight", 7.12, 7.42),
        ],
    },
]

_SURF_A = surfaces.make_surface()
_SURF_B = surfaces.make_surface()
_SETTLED_FINALE_RGB: np.ndarray | None = None


# ── Beat 1: Explosive Kinetic Open (Deep Obsidian #090D0C + fx.split) ───────
def _render_beat1_kinetic_type(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Giant 148px kinetic typography on deep obsidian studio lighting."""
    orbs = [
        (960.0 + 110.0 * math.sin(t * 1.4), 520.0, 740.0, "#104A3A", 0.55),
        (520.0, 280.0, 520.0, "#162A4A", 0.35),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0C1412", base_bot="#070A0A", orbs=orbs)
    c = surface.canvas

    if frame < 38:
        # 0.00s - 0.63s: "Every song." slams cleanly into optical center
        p = st.arrive(t, 0.0, 0.24)
        scale = 1.08 - 0.08 * p
        c.save()
        c.translate(tokens.WIDTH / 2.0, tokens.HEIGHT / 2.0)
        c.scale(scale, scale)
        typography.draw_text(
            c,
            "Every song.",
            0.0,
            0.0,
            152.0,
            tokens.argb("#F4FAF7", min(1.0, 0.35 + 0.65 * p)),
            tokens.FONT_BOLD,
            align=0.5,
            tracking=-0.042,
            center_y=True,
            blur_sigma=4.5 * (1.0 - p),
        )
        c.restore()
    else:
        # 0.63s - 1.75s: Hard beat cut to "Live lyrics." with subtle emerald accent + hairline glow
        p = st.arrive(t, 38 / FPS, 38 / FPS + 0.20)
        scale = 1.05 - 0.05 * p
        c.save()
        c.translate(tokens.WIDTH / 2.0, tokens.HEIGHT / 2.0)
        c.scale(scale, scale)
        # Render "Live lyrics." with emerald "Live" and blazing white "lyrics."
        w_full, _ = typography.measure_text("Live lyrics.", 152.0, tokens.FONT_BOLD, tracking=-0.042)
        w_live, _ = typography.measure_text("Live ", 152.0, tokens.FONT_BOLD, tracking=-0.042)
        left_x = -w_full / 2.0
        typography.draw_text(
            c,
            "Live",
            left_x,
            0.0,
            152.0,
            tokens.argb("#6EE7B7", 1.0),
            tokens.FONT_BOLD,
            align=0.0,
            tracking=-0.042,
            center_y=True,
            blur_sigma=3.0 * (1.0 - p),
        )
        typography.draw_text(
            c,
            "lyrics.",
            left_x + w_live,
            0.0,
            152.0,
            tokens.argb("#FFFFFF", 1.0),
            tokens.FONT_BOLD,
            align=0.0,
            tracking=-0.042,
            center_y=True,
            blur_sigma=3.0 * (1.0 - p),
        )
        c.restore()

    return cinema.apply_cinema_grain(surface.to_rgb(), frame)


def _render_beat1_hero_overlay(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Hero Floating Lyrics dark-glass surface erupting from Beat 1's seam."""
    orbs = [
        (960.0, 540.0, 820.0, "#125240", 0.62),
        (1420.0, 260.0, 580.0, "#172D52", 0.42),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0C1714", base_bot="#070B0B", orbs=orbs)
    c = surface.canvas

    # Slight scale push as the hero card emerges from the seam
    emerge_p = st.arrive(t, 1.15, 1.85)
    sc = 0.90 + 0.10 * emerge_p

    # Live synced lyric advances right on Beat 4 (1.86s, frame 112)
    if frame < 112:
        prev_l, act_l, next_l, dy = "Small Hours  ·  Intro", "The city settles into blue", "A little light comes drifting through", 0.0
    else:
        prev_l = "The city settles into blue"
        act_l = "A little light comes drifting through"
        next_l = "We take the long way home tonight"
        dy = 34.0 * (1.0 - st.arrive(t, 112 / FPS, 112 / FPS + 0.24))

    c.save()
    c.translate(tokens.WIDTH / 2.0, tokens.HEIGHT / 2.0)
    c.scale(sc, sc)
    band = cinema.draw_hero_floating_pill(
        c,
        0.0,
        0.0,
        1040.0,
        366.0,
        track_label="Small Hours  ·  Floating Lyrics",
        prev_line=prev_l,
        active_line=act_l,
        next_line=next_l,
        line_slide_dy=dy,
        progress=0.22 + (t - 1.15) * 0.08,
        t=t,
        emerald_rim=0.45 * (1.0 - 0.5 * emerge_p) + 0.25,
    )
    c.restore()

    rgb = surface.to_rgb()
    # Linear emerald contact bloom on Beat 4 lyric advance (f112)
    if 112 <= frame <= 136:
        u = (frame - 112) / 24.0
        gain = math.sin(math.pi * u) * 0.9
        cx, cy = tokens.WIDTH / 2.0, tokens.HEIGHT / 2.0
        l, tp, r, b = [round(v) for v in (cx + band[0], cy + band[1], cx + band[2], cy + band[3])]
        rgb = transitions.emerald_contact_spill(rgb, (l, tp, r, b), gain, radius=38.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Beat 2: "Over any app." Full-Bleed Multi-Depth Parallax (fx.stamp + fx.rack) ──
def _parallax_path(tile_idx: int, local_t: float) -> tuple[float, float]:
    """Smooth contrasting-depth diagonal/horizontal trajectories for the 4 app worlds."""
    # local_t runs from 0.0 to ~3.8s across Beat 2
    if tile_idx == 0:  # Far plane: Dark Streaming Player drifting left-to-right high
        return (240.0 + local_t * 420.0, 270.0 + 36.0 * math.sin(local_t * 1.1))
    if tile_idx == 1:  # Mid plane: Navigation Map racing right-to-left lower-left
        return (2180.0 - local_t * 680.0, 720.0 - 45.0 * math.cos(local_t * 0.9))
    if tile_idx == 2:  # Mid plane: Editorial Reader sweeping right-to-left upper-right
        return (2780.0 - local_t * 760.0, 310.0 + 50.0 * math.sin(local_t * 1.2))
    # Mid-near plane: Live Chat racing left-to-right lower band
    return (-920.0 + local_t * 820.0, 745.0 - 30.0 * math.sin(local_t * 1.3))


def _render_beat2_parallax(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Full-bleed multi-depth parallax proof: Floating Lyrics pill stays razor-sharp
    at optical center while real Android app worlds race past behind it via fx.stamp."""
    local_t = max(0.0, t - 167 / FPS)
    orbs = [
        (520.0 + 180.0 * math.sin(local_t * 0.8), 320.0, 780.0, "#104A3D", 0.56),
        (1460.0 - 150.0 * math.cos(local_t * 0.7), 760.0, 760.0, "#192F56", 0.52),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1316", base_bot="#070A0D", orbs=orbs)
    base_rgb = surface.to_rgb()

    tiles = cinema.build_parallax_app_tiles()
    specs = [
        # (tile_key, idx, scale, angle, sigma_bokeh, opacity) — drawn far to near!
        ("player", 0, 0.92, -3.5, 4.8, 0.72),
        ("maps", 1, 1.02, 2.8, 2.2, 0.88),
        ("reader", 2, 0.98, -2.2, 1.8, 0.90),
        ("chat", 3, 1.04, 2.0, 1.5, 0.92),
    ]
    dt_f = 1.0 / FPS
    for key, idx, sc, ang, sig, op in specs:
        x, y = _parallax_path(idx, local_t)
        x_prev, y_prev = _parallax_path(idx, local_t - 0.5 * dt_f)
        x_next, y_next = _parallax_path(idx, local_t + 0.5 * dt_f)
        dx, dy = x_next - x_prev, y_next - y_prev
        base_rgb = fx.stamp(
            base_rgb,
            tiles[key],
            (x, y),
            scale=sc,
            angle=ang,
            opacity=op,
            sigma=sig,
            travel=(dx, dy),
            shutter=0.42,
        )

    # Subtle dark center radial vignette behind the floating glass pill so contrast pops effortlessly
    yy, xx = np.ogrid[: tokens.HEIGHT, : tokens.WIDTH]
    dist2 = ((xx - 960.0) / 680.0) ** 2 + ((yy - 500.0) / 360.0) ** 2
    vig = (1.0 - 0.34 * np.exp(-dist2 * 1.4)).astype(np.float32)
    base_rgb = np.rint(base_rgb.astype(np.float32) * vig[..., None]).clip(0, 255).astype(np.uint8)

    # Copy parallax composite back into DirectSurface to draw the razor-sharp foreground glass pill on top!
    cv2.cvtColor(base_rgb, cv2.COLOR_RGB2RGBA, dst=surface.buf)
    c = surface.canvas

    # Lyric line advances seamlessly while apps fly underneath
    if frame < 236:
        prev_l, act_l, next_l, ldy = (
            "The city settles into blue",
            "A little light comes drifting through",
            "We take the long way home tonight",
            0.0,
        )
    elif frame < 322:
        prev_l, act_l, next_l = (
            "A little light comes drifting through",
            "We take the long way home tonight",
            "And keep the quiet in our sight",
        )
        ldy = 32.0 * (1.0 - st.arrive(t, 236 / FPS, 236 / FPS + 0.24))
    else:
        prev_l, act_l, next_l = (
            "We take the long way home tonight",
            "And keep the quiet in our sight",
            "The pages turn, the music stays",
        )
        ldy = 32.0 * (1.0 - st.arrive(t, 322 / FPS, 322 / FPS + 0.24))

    cinema.draw_hero_floating_pill(
        c,
        960.0,
        488.0,
        880.0,
        326.0,
        track_label="Small Hours  ·  Floating Lyrics",
        prev_line=prev_l,
        active_line=act_l,
        next_line=next_l,
        line_slide_dy=ldy,
        progress=0.35 + local_t * 0.09,
        t=t,
        emerald_rim=0.22,
    )

    rgb = surface.to_rgb()

    # Integrated lower-third kinetic lock "Over any app." via fx.rack (zero slide header!)
    if frame >= 186:
        rack_t = (t - 186 / FPS) / 0.34
        exit_a = 1.0 - st.travel(t, 368 / FPS, 386 / FPS)
        if exit_a > 0.01:
            patch = cinema.build_text_patch("Over any app.", 78.0, "#FFFFFF", tokens.FONT_BOLD, tracking=-0.035)
            racked = fx.rack(patch, min(1.0, rack_t), shift=(0, 26), sigma=7.0, shutter=0.45)
            if exit_a < 0.99:
                racked = np.rint(racked.astype(np.float32) * exit_a).astype(np.uint8)
            ph, pw = racked.shape[:2]
            rgb = fx.over(rgb, racked, (960 - pw // 2, 874 - ph // 2))

    return cinema.apply_cinema_grain(rgb, frame)


# ── Beat 3: 2.2x Macro Sync & Dirty-Title Fix (Bright Warm Studio #FAFAF8) ──
def _render_beat3_macro_sync(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Bright architectural studio paper with dramatic 2.2x macro Floating Lyrics overlay:
    live dirty-title cleaning (kinetic.SharedText) + +0.2s timing lock (fx.spill) + Lyric Switcher."""
    cinema.fill_studio_paper(surface)
    c = surface.canvas

    # Gentle macro dolly settle (scale 1.03 -> 1.00)
    dolly_p = st.arrive(t, 391 / FPS, 445 / FPS)
    sc = 1.03 - 0.03 * dolly_p

    card_w, card_h = 1480.0, 620.0
    card_x = (tokens.WIDTH - card_w) / 2.0
    card_y = (tokens.HEIGHT - card_h) / 2.0 - 8.0

    # Lock states latched cleanly on integer beats
    is_locked = frame >= 502      # Beat 18 (8.37s): +0.2s timing lock clicks dead-on-beat!
    is_studio = frame >= 544      # Beat 19.5 (9.07s): Lyric Switcher snaps to Studio Version!
    clean_u = st.travel(t, 424 / FPS, 456 / FPS, power=2.2)  # Dirty title strips junk live!

    c.save()
    c.translate(tokens.WIDTH / 2.0, tokens.HEIGHT / 2.0)
    c.scale(sc, sc)
    c.translate(-tokens.WIDTH / 2.0, -tokens.HEIGHT / 2.0)

    emerald_charge = 0.0
    if 502 <= frame <= 528:
        emerald_charge = math.sin(math.pi * (frame - 502) / 26.0)
    rrect = cinema.draw_glass_card(
        c,
        card_x,
        card_y,
        card_w,
        card_h,
        radius=44.0,
        dark=True,
        shadow_strength=1.15,
        emerald_rim=0.22 + 0.65 * emerald_charge,
    )

    c.save()
    c.clipRRect(rrect, doAntiAlias=True)

    # ── Macro Top Row: Dirty-Title Cleaning via kinetic.SharedText ──────────
    surfaces.draw_app_icon(c, card_x + 48, card_y + 42, 54, shadow=False)

    # Draw kinetic.SharedText centered cleanly at y=31% (matches card header row y=card_y + 69!)
    shared_title = cinema.get_dirty_title_shared()
    c.save()
    # Align SharedText's y=0.31*1080=334.8 directly into our macro header center (card_y + 69 = 291)
    c.translate(-34.0, (card_y + 69.0) - 334.8)
    title_paint = sk.Paint(AntiAlias=True, Color=tokens.argb("#E6F4EE", 1.0))
    accent_paint = sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 1.0))
    shared_title.draw(c, clean_u, title_paint, accent=accent_paint if clean_u > 0.15 else None)
    c.restore()

    # Right header pill: "Cleaning..." -> "Title cleaned"
    if clean_u >= 0.72:
        cl_a = min(1.0, (clean_u - 0.72) / 0.28)
        r_cl = surfaces.draw_pill(
            c,
            card_x + card_w - 236,
            card_y + 46,
            "Auto-cleaned",
            bg_color=tokens.argb("#123C2E", 0.95 * cl_a),
            text_color=tokens.argb("#6EE7B7", cl_a),
            border_color=tokens.argb("#34D399", 0.65 * cl_a),
            size=18.5,
            height=46.0,
            pad_x=22.0,
            dot_color=tokens.argb("#34D399", cl_a),
        )
    else:
        surfaces.draw_pill(
            c,
            card_x + card_w - 236,
            card_y + 46,
            "Raw metadata",
            bg_color=tokens.argb("#3A2914", 0.92),
            text_color=tokens.argb("#FCD34D", 0.96),
            border_color=tokens.argb("#F59E0B", 0.45),
            size=18.5,
            height=46.0,
            pad_x=22.0,
            dot_color=tokens.argb("#F59E0B", 1.0),
        )

    c.drawLine(card_x + 44, card_y + 126, card_x + card_w - 44, card_y + 126, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.5))

    # ── Macro Center Active Lyric Band ─────────────────────────────────────
    band_l, band_t, band_r, band_b = card_x + 48, card_y + 236, card_x + card_w - 48, card_y + 368
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(band_l, band_t, band_r, band_b), 24, 24),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#34D399" if is_locked else "#F59E0B", 0.14 if is_locked else 0.09)),
    )
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(band_l + 6, band_t + 18, band_l + 15, band_b - 18), 4.5, 4.5),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7" if is_locked else "#FBBF24", 0.98)),
    )

    if not is_locked:
        prev_m, act_m, next_m, mdy = (
            "The city settles into blue",
            "A little light comes drifting through",
            "We take the long way home tonight",
            0.0,
        )
    elif not is_studio:
        prev_m, act_m, next_m = (
            "A little light comes drifting through",
            "We take the long way home tonight",
            "And keep the quiet in our sight",
        )
        mdy = 42.0 * (1.0 - st.arrive(t, 502 / FPS, 502 / FPS + 0.22))
    else:
        prev_m, act_m, next_m = (
            "We take the long way home tonight",
            "And keep the quiet in our sight",
            "The pages turn, the music stays",
        )
        mdy = 42.0 * (1.0 - st.arrive(t, 544 / FPS, 544 / FPS + 0.22))

    c.save()
    c.clipRect(sk.Rect.MakeLTRB(card_x + 48, card_y + 136, card_x + card_w - 48, card_y + 468))
    mid_y = (band_t + band_b) / 2.0 + mdy
    typography.draw_text(c, prev_m, card_x + 84, mid_y - 96, 30.0, tokens.argb("#9AB2A7", 0.42), tokens.FONT_REGULAR, center_y=True)
    typography.draw_text(
        c,
        act_m,
        card_x + 84,
        mid_y,
        58.0,
        tokens.argb("#E6FFF3" if is_locked else "#FDE68A", 1.0),
        tokens.FONT_BOLD,
        tracking=-0.028,
        center_y=True,
    )
    typography.draw_text(c, next_m, card_x + 84, mid_y + 96, 31.0, tokens.argb("#B6C8C0", 0.56), tokens.FONT_REGULAR, center_y=True)
    c.restore()

    # ── Macro Bottom Control Rail: +0.2s Timing Lock + Lyric Switcher ──────
    rail_y = card_y + card_h - 118
    c.drawLine(card_x + 44, rail_y, card_x + card_w - 44, rail_y, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.5))

    py = rail_y + 28
    px = card_x + 48
    st_bg = tokens.argb("#114030" if is_locked else "#482F10", 0.96)
    st_fg = tokens.argb("#6EE7B7" if is_locked else "#FCD34D", 1.0)
    r_st = surfaces.draw_pill(
        c, px, py,
        "Synced   +0.2s" if is_locked else "Lag   -0.2s",
        bg_color=st_bg, text_color=st_fg, border_color=tokens.argb("#34D399" if is_locked else "#F59E0B", 0.55),
        size=22.0, height=58.0, pad_x=26.0, dot_color=st_fg,
    )
    px = r_st[2] + 18

    r_m = surfaces.draw_pill(
        c, px, py, "-0.2s",
        bg_color=tokens.argb("#22322D", 0.95), text_color=tokens.argb("#C6D8D0", 0.90),
        size=21.0, height=58.0, pad_x=24.0,
    )
    px = r_m[2] + 14

    nudge_press = max(0.0, 1.0 - abs(t - 502 / FPS) / 0.22) if 494 <= frame <= 520 else 0.0
    r_plus = surfaces.draw_pill(
        c, px, py, "+0.2s",
        bg_color=tokens.argb("#10A37F" if nudge_press > 0.15 else "#22322D", 0.98),
        text_color=tokens.argb("#FFFFFF" if nudge_press > 0.15 else "#D5E6DF", 1.0),
        border_color=tokens.argb("#6EE7B7", 0.25 + 0.75 * nudge_press),
        size=21.0, height=58.0, pad_x=26.0,
    )

    # Right side of macro control rail: Lyric Switcher toggle
    sw_label = "Studio Version   " if is_studio else "Live Mix"
    sw_adv, _ = typography.measure_text(sw_label, 21.5, tokens.FONT_SEMIBOLD)
    sw_w = sw_adv + 56.0
    sw_x = card_x + card_w - 48 - sw_w
    sw_rect = surfaces.draw_pill(
        c,
        sw_x,
        py,
        sw_label,
        bg_color=tokens.argb("#134635" if is_studio else "#22322D", 0.98),
        text_color=tokens.argb("#A7F3D0" if is_studio else "#C6D8D0", 1.0),
        border_color=tokens.argb("#34D399" if is_studio else "#FFFFFF", 0.78 if is_studio else 0.16),
        size=21.5,
        height=58.0,
        pad_x=28.0,
    )
    if is_studio:
        cinema.draw_checkmark(c, sw_rect[2] - 26.0, py + 29.0, 16.0, tokens.argb("#34D399", 1.0), stroke=3.0)

    c.restore()
    c.restore()

    rgb = surface.to_rgb()

    # Refined linear-light rounded emerald contact spill on +0.2s timing lock (f502) & Studio Version click (f544)!
    if 502 <= frame <= 534:
        u = (frame - 502) / 32.0
        gain = math.sin(math.pi * u) * 0.85
        rgb = transitions.emerald_contact_spill(rgb, (round(band_l), round(band_t), round(band_r), round(band_b)), gain, radius=38.0, corner_radius=24.0)
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in r_plus), gain * 0.9, radius=30.0, corner_radius=29.0)
    if 544 <= frame <= 576:
        u = (frame - 544) / 32.0
        gain = math.sin(math.pi * u) * 0.85
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in sw_rect), gain, radius=32.0, corner_radius=29.0)

    return rgb


# ── Beat 4: Foreign Lyrics · fx.Transfer Ink Pronunciation & Free BYOK (Deep Slate #0D1513) ──
def _render_beat4_ink_translation(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Deep nocturnal slate studio: 82px Korean Hangul + fx.Transfer ink particles resolving
    into inline Offline Pronunciation & italic English AI Translation + fx.rack glass pills."""
    local_t = max(0.0, t - 614 / FPS)
    orbs = [
        (960.0 + 90.0 * math.sin(local_t * 0.6), 410.0, 780.0, "#104E3E", 0.56),
        (1460.0, 780.0, 620.0, "#193052", 0.44),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0D1715", base_bot="#080D0C", orbs=orbs)
    c = surface.canvas

    # Understated track metadata top-left (fades out cleanly as the emerald bar charges for Beat 5 eruption!)
    pre_fade = 1.0 - st.travel(t, 845 / FPS, 868 / FPS) if frame >= 845 else 1.0
    if pre_fade > 0.02:
        c.saveLayerAlpha(None, round(pre_fade * 255))
        surfaces.draw_app_icon(c, 84, 58, 40, shadow=False)
        typography.draw_text(c, "밤의 창가 (Night Window)", 138, 70, 21.0, tokens.argb("#E6F4EE", 0.92), tokens.FONT_KR_BOLD, center_y=True)
        typography.draw_text(c, "Sora Min  ·  Synced Lyrics", 138, 94, 14.5, tokens.argb("#8DA89E", 0.78), tokens.FONT_REGULAR, center_y=True)
        c.restore()

    # Active emerald highlight bar underneath Hangul line (charges intensely before Beat 5 eruption!)
    charge_p = st.travel(t, 842 / FPS, 868 / FPS, power=2.0) if frame >= 842 else 0.0
    bar_rect = (320, 412, 1600, 420)
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(*bar_rect), 4.0, 4.0),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.35 + 0.65 * charge_p)),
    )

    rgb = surface.to_rgb()

    # Composite monumental 82px Hangul + fx.Transfer ink particles!
    ink = cinema.build_ink_transfers()
    origin = ink["origin"]

    # Always keep the crisp 82px Hangul anchored sharply on top!
    hangul_a = st.arrive(t, 616 / FPS, 634 / FPS)
    rgb = cinema.composite_ink_mask(rgb, ink["m_hangul"], origin, "#F5FFF9", alpha=hangul_a)

    # Ink Transfer 1 (f648 -> f684): particles release from Hangul and resolve into emerald Offline Pronunciation!
    if frame >= 648:
        p_pron = st.travel(t, 648 / FPS, 684 / FPS, power=1.8)
        if p_pron < 1.0:
            # Show pure particle flight -> resolved pronunciation (suppressing raw source overlap near t=0)
            cov = ink["t_pron"].at(p_pron, sigma=1.15, gain=1.35)
            fade_src = max(0.0, 1.0 - p_pron * 3.2)
            cov = np.clip(cov - ink["m_hangul"] * fade_src, 0.0, 1.0)
            rgb = cinema.composite_ink_mask(rgb, cov, origin, "#6EE7B7", alpha=0.96)
        else:
            rgb = cinema.composite_ink_mask(rgb, ink["m_pron"], origin, "#6EE7B7", alpha=0.98)

    # Ink Transfer 2 (f712 -> f748): particles bloom from pronunciation into italic English AI Translation!
    if frame >= 712:
        p_trans = st.travel(t, 712 / FPS, 748 / FPS, power=1.8)
        if p_trans < 1.0:
            cov = ink["t_trans"].at(p_trans, sigma=1.10, gain=1.30)
            fade_src = max(0.0, 1.0 - p_trans * 3.2)
            cov = np.clip(cov - ink["m_pron"] * fade_src, 0.0, 1.0)
            rgb = cinema.composite_ink_mask(rgb, cov, origin, "#E2F2EC", alpha=0.95)
        else:
            rgb = cinema.composite_ink_mask(rgb, ink["m_trans"], origin, "#E2F2EC", alpha=0.96)

    # Three sculpted glass capability pills rack cleanly into focus (fx.rack!)
    pills_spec = [
        (666, "0ms Offline Pronunciation", "#103A2D", "#7AE5BA", "#34D399", "#34D399"),
        (724, "AI Translation", "#143734", "#C8F5E3", "#6EE7B7", "#6EE7B7"),
        (748, "Free BYOK  ·  OpenAI / Gemini / Claude", "#172A42", "#93C5FD", "#60A5FA", "#60A5FA"),
    ]
    patches = [cinema.build_glass_pill_patch(lbl, bg, fg, bd, dot) for _, lbl, bg, fg, bd, dot in pills_spec]
    # Compute exact optical centered horizontal row across the 3 pills (subtracting 44px pad each side)
    pad = 44
    real_ws = [p.shape[1] - 2 * pad for p in patches]
    gap = 20
    total_w = sum(real_ws) + gap * (len(real_ws) - 1)
    cur_x = (tokens.WIDTH - total_w) // 2
    pill_cy = 772

    for (onset_f, _, _, _, _, _), patch, rw in zip(pills_spec, patches, real_ws):
        if frame >= onset_f and pre_fade > 0.02:
            rt = min(1.0, (t - onset_f / FPS) / 0.30)
            racked = fx.rack(patch, rt, shift=(0, 22), sigma=6.0, shutter=0.42)
            if pre_fade < 0.99:
                racked = np.rint(racked.astype(np.float32) * pre_fade).astype(np.uint8)
            ph, pw = racked.shape[:2]
            rgb = fx.over(rgb, racked, (cur_x - pad, pill_cy - ph // 2))
        cur_x += rw + gap

    # Subtle contact bloom when Offline Pronunciation locks (f684) + intense pre-drop charge (f842..f868)!
    if 680 <= frame <= 704:
        u = (frame - 680) / 24.0
        rgb = transitions.emerald_contact_spill(rgb, (480, 460, 1440, 504), math.sin(math.pi * u) * 0.72, radius=32.0)
    if charge_p > 0.01:
        rgb = transitions.emerald_contact_spill(rgb, bar_rect, 0.4 + 1.5 * charge_p, color_hex="#4ADE80", radius=56.0)

    return cinema.apply_cinema_grain(rgb, frame)


# ── Beat 6: Fullscreen Concert Karaoke Stage ────────────────────────────────
def _render_beat6_karaoke_stage(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Zero-caption Apple Music Sing concert stage with optical DOF + fx.spill syllable bloom."""
    stage_t = max(0.0, t - 893 / FPS)
    return cinema.draw_cinema_karaoke_stage(
        surface,
        t,
        stage_t,
        frame,
        lines=KARAOKE_LINES,
        track_title="Small Hours",
        artist="Floating Lyrics  ·  Studio",
        stage_duration=7.45,
    )


# ── Beat 7: Sculptural Brand Finale ─────────────────────────────────────────
def _render_beat7_finale(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Crisp architectural paper finale: 168px icon + specular sweep + 1.60s stationary hold."""
    global _SETTLED_FINALE_RGB
    t_land = 1340 / FPS     # 22.333s (Beat 48 — exact final resolving hit of KV - Pool!)
    t_settled = 1404 / FPS  # 23.400s -> 1.60s completely static hold through frame 1500 (25.00s)
    if frame >= 1404 and _SETTLED_FINALE_RGB is not None:
        return _SETTLED_FINALE_RGB
    rgb = cinema.draw_sculptural_finale(surface, t, t_land=t_land, t_settled=t_settled)
    if frame >= 1404:
        _SETTLED_FINALE_RGB = rgb.copy()
    return rgb


# ── Master Scene Router (All 7 Beats + Cinetic v3 fx.py Transitions) ────────
def scene(t: float, frame: int) -> np.ndarray:
    """Render exact 1920x1080 uint8 sRGB frame."""
    # Beat 1A: Giant kinetic type (f0..f68)
    if frame < 69:
        return _render_beat1_kinetic_type(_SURF_A, t, frame)

    # Beat 1B: fx.split rips open a curved seam right through "Live lyrics." into hero overlay (f69..f104)
    if frame < 105:
        p = st.travel(t, 69 / FPS, 105 / FPS, power=2.1)
        pa = _render_beat1_kinetic_type(_SURF_A, t, frame)
        pb = _render_beat1_hero_overlay(_SURF_B, t, frame)
        return fx.split(pa, pb, p, axis="x", pivot=0.5, bend=0.30, roll=0.36)

    # Beat 1C: Hero overlay holds & advances lyric on Beat 4 (f105..f166)
    if frame < 167:
        return _render_beat1_hero_overlay(_SURF_A, t, frame)

    # Beat 2: Full-bleed "Over any app." multi-depth parallax via fx.stamp + fx.rack (f167..f380)
    if frame < 381:
        return _render_beat2_parallax(_SURF_A, t, frame)

    # Transition 2->3: fx.bands horizontal slice from dark parallax into bright studio paper (f381..f405)
    if frame < 406:
        p = st.travel(t, 381 / FPS, 406 / FPS, power=2.0)
        pa = _render_beat2_parallax(_SURF_A, t, frame)
        pb = _render_beat3_macro_sync(_SURF_B, t, frame)
        return fx.bands(pa, pb, p, cuts=[250, 540, 820], order=[0.42, 0.0, 0.18, 0.60], lag=0.38, blur=26, direction=-1, axis="x")

    # Beat 3: Bright studio 2.2x Macro Sync & Dirty-Title Fix (f406..f606)
    if frame < 607:
        return _render_beat3_macro_sync(_SURF_A, t, frame)

    # Transition 3->4: fx.coarse_cut anchored on lyric baseline into deep slate (f607..f625)
    if frame < 626:
        p = (frame - 607) / 19.0  # latched cleanly on integer frame so switch never mixes across shutter!
        pa = _render_beat3_macro_sync(_SURF_A, t, frame)
        pb = _render_beat4_ink_translation(_SURF_B, t, frame)
        return fx.coarse_cut(pa, pb, p, cell=44, origin=(960, 420), peak=8 / 19.0)

    # Beat 4: Deep Slate Foreign Lyrics + fx.Transfer Ink Pronunciation & Free BYOK (f626..f864)
    if frame < 865:
        return _render_beat4_ink_translation(_SURF_A, t, frame)

    # Beat 5: The Drop — Refined micro-cellular fx.Front.from_mask + fx.spill erupting into Karaoke Stage (f865..f902)
    if frame < 903:
        p = st.travel(t, 865 / FPS, 903 / FPS, power=2.1)
        pa = _render_beat4_ink_translation(_SURF_A, t, frame)
        pb = _render_beat6_karaoke_stage(_SURF_B, t, frame)
        front = cinema.build_stage_eruption_front()
        cover, rim = front.at(p, softness=0.032, width=0.036)
        out = fx.matte(pa, pb, cover)
        return fx.spill(out, rim, tokens.rgb("#4ADE80"), radius=34.0, gain=0.68)

    # Beat 6: Full-Bleed Concert Karaoke Stage (f903..f1331)
    if frame < 1332:
        return _render_beat6_karaoke_stage(_SURF_A, t, frame)

    # Transition 6->7: fx.bands vertical parting right on Beat 48 final hit into sculptural paper finale (f1332..f1357)
    if frame < 1358:
        p = st.travel(t, 1332 / FPS, 1358 / FPS, power=2.0)
        pa = _render_beat6_karaoke_stage(_SURF_A, t, frame)
        pb = _render_beat7_finale(_SURF_B, t, frame)
        return fx.bands(
            pa,
            pb,
            p,
            cuts=[480, 960, 1440],
            order=[0.48, 0.0, 0.0, 0.48],
            lag=0.34,
            blur=28,
            direction=[-1, -1, 1, 1],
            axis="y",
        )

    # Beat 7: Sculptural Brand Finale + 1.60s completely stationary clean hold (f1358..f1500)
    return _render_beat7_finale(_SURF_A, t, frame)


def build_audio_plan(work_dir: Path):
    """Build 129.0 BPM KV - Pool (CC BY 4.0) 2-segment music_cut + studio procedural foley."""
    # Beat 0 (0.0536s) -> Beat 44 (20.519s = frame 1228) -> seamless 0.977 harmonic cut to
    # Source Beat 284 (132.147s) -> Beat 288 final resolving hit at 22.33s (frame 1340) + natural decay to silence (~24.2s).
    # Pad the final ~0.8s (where kv-pool.mp3 has already decayed to -104 dB silence) cleanly to 25.00s.
    active_bed = st.music_cut(
        str(MUSIC_PATH),
        [
            (0, 0.0536),
            (1228, 132.147),
        ],
        seconds=24.10,
        fps=FPS,
        overlap=0.030,
    )
    total_samples = round(SECONDS * st.RATE)
    bed = np.zeros((total_samples, 2), dtype=np.float32)
    bed[: len(active_bed)] = active_bed

    fx_files = foley.generate_studio_foley(work_dir / "foley")
    f = lambda k: str(fx_files[k])

    cues = [
        # Beat 1: Crisp kinetic hit on "Live lyrics." (f38) + velvet air whoosh on fx.split seam (f84)
        st.Cue(f("taptic_click"), 38, 4.0, 0.0, 0.075, -13.0, "Kinetic type snap to Live lyrics", pan=0.0),
        st.Cue(f("air_whoosh"), 86, 220.0, 0.0, 0.50, -11.5, "fx.split seam opens onto hero overlay", pan=0.0),
        st.Cue(f("taptic_click"), 112, 4.0, 0.0, 0.075, -16.5, "Hero lyric advances on Beat 4", pan=0.0),
        # Beat 2: Stereo-tracked soft air passes as app worlds race past behind pill
        st.Cue(f("air_whoosh"), 194, 220.0, 0.0, 0.44, -17.0, "Parallax maps pass", pan=-0.35, speed=1.25),
        st.Cue(f("air_whoosh"), 272, 220.0, 0.0, 0.44, -17.5, "Parallax reader pass", pan=0.35, speed=1.18),
        # Beat 3: Crisp fx.bands dark->light slice (f392), dirty-title clean click (f448), +0.2s sync lock (f502), Studio switch (f544)
        st.Cue(f("band_slice"), 393, 110.0, 0.0, 0.30, -10.5, "fx.bands slice into bright studio macro", pan=0.0),
        st.Cue(f("taptic_click"), 450, 4.0, 0.0, 0.075, -14.0, "Dirty title auto-cleaned", pan=-0.10),
        st.Cue(f("sync_lock"), 502, 5.0, 0.0, 0.36, -10.0, "+0.2s timing lock clicks dead-on-beat", pan=-0.15),
        st.Cue(f("taptic_click"), 544, 4.0, 0.0, 0.075, -11.5, "Lyric Switcher snaps to Studio Version", pan=0.28, speed=1.15),
        # Beat 4: fx.coarse_cut snap into slate (f615) + organic ink shimmers on fx.Transfer (f666, f728)
        st.Cue(f("band_slice"), 615, 110.0, 0.0, 0.28, -12.0, "fx.coarse_cut into dark slate studio", pan=0.0, speed=0.90),
        st.Cue(f("ink_shimmer"), 668, 180.0, 0.0, 0.62, -11.5, "fx.Transfer offline pronunciation bloom", pan=-0.12),
        st.Cue(f("ink_shimmer"), 730, 180.0, 0.0, 0.62, -12.0, "fx.Transfer AI translation & BYOK bloom", pan=0.12, speed=1.12),
        # Beat 5: Deep sub-bass bloom + glass swell on cellular fx.Front eruption right into Beat 32 Drop (f893)!
        st.Cue(f("stage_bloom"), 893, 420.0, 0.0, 0.88, -8.5, "Cellular fx.Front stage eruption onto chorus drop", pan=0.0),
        # Beat 7: Crisp vertical fx.bands parting (f1340) + sculptural glass resolve chord on Beat 48 final hit!
        st.Cue(f("band_slice"), 1340, 110.0, 0.0, 0.30, -11.0, "fx.bands vertical parting into studio finale", pan=0.0, speed=0.95),
        st.Cue(f("finale_resolve"), 1344, 12.0, 0.0, 0.92, -12.5, "Sculptural brand lockup resolve chord", pan=0.0),
    ]

    ducks = [
        (393, 0.06, 0.16, 2.4),
        (502, 0.06, 0.18, 2.8),
        (668, 0.08, 0.22, 2.4),
        (893, 0.12, 0.14, 2.2),
    ]
    return bed, cues, ducks


def save_hero_stills(out_dir: Path) -> list[Path]:
    """Render and save all 7 crisp 1080p hero keyframe PNGs."""
    stills_dir = out_dir / "stills"
    if stills_dir.exists():
        for old in stills_dir.glob("*.png"):
            old.unlink()
    stills_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, f in HERO_STILLS:
        rgb = scene(f / FPS, f)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        p = stills_dir / f"{name}.png"
        cv2.imwrite(str(p), bgr)
        paths.append(p)
        print(f"Saved still: {p} (frame {f}, {f/FPS:.2f}s)")
    return paths


def save_contact_sheet(movie_path: Path, out_path: Path, cols: int = 4, rows: int = 4) -> None:
    """Build a crisp annotated 4x4 contact sheet sampled evenly across the exported MP4."""
    cap = cv2.VideoCapture(str(movie_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open {movie_path}")
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    n = cols * rows
    # Sample key beats & transitions evenly across the 25.0s master
    indices = [round(18 + i * (total - 38) / (n - 1)) for i in range(n)]
    tw, th = 480, 270
    pad = 12
    header_h = 54
    sheet_w = cols * tw + (cols + 1) * pad
    sheet_h = header_h + rows * th + (rows + 1) * pad
    sheet = np.full((sheet_h, sheet_w, 3), 18, dtype=np.uint8)

    cv2.putText(
        sheet,
        "Floating Lyrics - Master Launch Film V2 (01-launch) | 1920x1080 @ 60fps | 25.0s",
        (pad + 4, 36),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.82,
        (235, 245, 240),
        2,
        cv2.LINE_AA,
    )

    for idx, fno in enumerate(indices):
        cap.set(cv2.CAP_PROP_POS_FRAMES, fno)
        ok, bgr = cap.read()
        if not ok:
            continue
        thumb = cv2.resize(bgr, (tw, th), interpolation=cv2.INTER_AREA)
        label = f"f{fno:04d} | {fno/FPS:05.2f}s"
        cv2.rectangle(thumb, (tw - 146, th - 28), (tw - 6, th - 6), (14, 22, 20), -1)
        cv2.putText(
            thumb,
            label,
            (tw - 138, th - 11),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.46,
            (185, 237, 206),
            1,
            cv2.LINE_AA,
        )
        r, c = divmod(idx, cols)
        y0 = header_h + pad + r * (th + pad)
        x0 = pad + c * (tw + pad)
        sheet[y0 : y0 + th, x0 : x0 + tw] = thumb

    cap.release()
    cv2.imwrite(str(out_path), sheet)
    print(f"Saved contact sheet: {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Floating Lyrics 01-launch Master Film V2")
    parser.add_argument("--stills-only", action="store_true", help="Only render the 7 hero keyframe PNGs")
    parser.add_argument("--audio-only", action="store_true", help="Reuse existing picture-<revision>.mp4 and mix audio + stills + contact sheet")
    parser.add_argument("--revision", default="v2", help="Build revision tag")
    args = parser.parse_args()

    out_dir = FILM_DIR / "out"
    work_dir = FILM_DIR / "work"
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    if args.stills_only:
        save_hero_stills(out_dir)
        return

    # Discrete cut boundaries so shutter sampling never smears across shot switches
    cuts = [38, 69, 105, 167, 381, 406, 607, 615, 626, 865, 903, 1332, 1358]

    # Single-sample per frame (fx.stamp, fx.rack, fx.bands already perform internal directional shutter sampling!)
    pic_mp4 = work_dir / f"picture-{args.revision}.mp4"
    if not args.audio_only:
        if pic_mp4.exists():
            pic_mp4.unlink()
        print(f"Rendering V2 cinema master picture ({TOTAL_FRAMES} frames @ 1920x1080 60fps Rec.709)...")
        st.render(
            scene,
            str(pic_mp4),
            SECONDS,
            fps=FPS,
            cuts=cuts,
            samples=1,
            crf=16,
            threads=4,
        )
    elif not pic_mp4.exists():
        raise FileNotFoundError(f"Expected pre-rendered picture at {pic_mp4}")

    final_mp4 = out_dir / "floating-lyrics-launch-1080p60.mp4"
    if final_mp4.exists():
        final_mp4.unlink()
    cues_log = work_dir / f"cues-{args.revision}.json"
    if cues_log.exists():
        cues_log.unlink()

    bed, cues, ducks = build_audio_plan(work_dir)
    print("Mixing 129 BPM score (KV - Pool) + studio procedural foley (-14.5 LUFS)...")
    st.finish(
        str(pic_mp4),
        str(final_mp4),
        SECONDS,
        FPS,
        bed=bed,
        cues=cues,
        ducks=ducks,
        fade=0.35,
        lufs=-14.5,
        log=str(cues_log),
    )

    matches = st.sync_cues(str(final_mp4), cues, fps=FPS)
    matches_path = work_dir / "matches.json"
    matches_path.write_text(json.dumps(matches, indent=2), encoding="utf-8")
    print(f"Saved audio sync check: {matches_path}")

    save_hero_stills(out_dir)
    save_contact_sheet(final_mp4, out_dir / "contact-sheet.png")
    print(f"V2 Master Launch Film complete: {final_mp4}")


if __name__ == "__main__":
    main()
