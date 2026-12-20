"""Floating Lyrics — Film 06: Free-Form Resize & Real Window Configs (06-window-customization)
1920x1080 @ 60fps progressive Rec.709 H.264 MP4 + 48kHz stereo AAC | 21.30s | 124.0 BPM.

V8 Cinema + Match-Cut Arc (ElevenLabs Music v2.5 + Shared Bespoke ElevenLabs SFX v3 Pack):
  - Hook (0.00-3.60s): Opens directly on the sculptural Android phone with glowing corner resize
    arc (_ResizeCornerPainter) stretching live: 1-line strip -> tall 4-line card -> wide theater
    bar + 1-tap Reset Overlay Layout ('Resize freely. Fit any screen.').
  - Deep-Dive Section 1 — Styling (3.60-9.50s): Staggered card reveal beside live Android phone
    morphing every real Styling control on beat: Show window border, Use App Color / Background &
    Text Color, Window Opacity (0-100%), Font Family, Max Lyric Font Size (4-72sp), Text Outline
    Width & Color, Text Alignment (Left / Center / Right / Alternating), Reset Overlay Layout.
  - Deep-Dive Section 2 — Element Visibilities (9.50-14.30s): Crisp fx.bands polarity shift
    moving phone LEFT -> RIGHT while toggling Show Milliseconds, Show Progress Bar, Hide 'No Lyrics
    Found', Hide Blank Lines, Animated Line Transition, and Timing Tolerance (-10s to +10s) live.
  - Deep-Dive Section 3 — Translation Settings (14.30-18.27s): Show Translation, Preferred Language
    (English · 繁體中文 · 日本語 · 한국어), live Stacked <-> Side-by-Side toggle, Built-in AI Translator.
    STRICTLY excludes Special Settings / Ignore Touch, ZERO PRO / BYOK / Offline Pronunciation!
  - Sculptural End Mark (18.38-21.30s): Converging shutter slam dead-on resolving Rhodes chord ->
    optically centered mark + 1.92s completely stationary, 100% music-only hold.

Usage:
    python films/06-window-customization/build.py --stills-only
    python films/06-window-customization/build.py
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

from shared import cinema, pro_audio, surfaces, tokens, transitions, typography  # noqa: E402

if str(tokens.CINETIC_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(tokens.CINETIC_SCRIPTS_DIR))

import fx  # noqa: E402
import stage as st  # noqa: E402

# ── Exact Beat Grid: ElevenLabs Music v2.5 (124.0 BPM, b0=0.0095s, 21.30s) ──
BPM = 124.0
BEAT_ZERO_S = 0.0095
SECONDS = 21.30
FPS = tokens.FPS
TOTAL_FRAMES = round(SECONDS * FPS)  # 1278 frames

BGM_PATH = FILM_DIR / "audio" / "downloads" / "06-window-customization-124bpm.mp3"
ELEVENLABS_SFX_DIR = FILMS_ROOT / "shared" / "audio" / "elevenlabs-sfx"

# Key beat-locked frame anchors (1 beat = 29.03f, 1 bar = 116.13f)
F_T1_START = 216        # 3.60s: Explosive card ejection into Section 1 — Styling!
F_STYLE_2 = 342         # 5.70s: Styling morph 2 (Deep Cobalt + Sky Outline + Larger Font + Alternating)
F_STYLE_3 = 460         # 7.67s: Styling morph 3 (Velvet Midnight + Warm Gold + Opacity + Right Align)
F_T2_START = 570        # 9.50s: fx.bands shifts phone LEFT -> RIGHT into Section 2 — Element Visibilities!
F_T2_END = 582
F_VIS_MILLIS = 640      # 10.67s: Show Milliseconds + Progress Bar ON!
F_VIS_TOL = 736         # 12.27s: Animated Transition + Timing Tolerance live sweep!
F_T3_START = 858        # 14.30s: fx.bands shifts phone RIGHT -> LEFT into Section 3 — Translation Settings!
F_T3_END = 870
F_TRANS_SIDE = 968      # 16.13s: Live Stacked -> Side-by-Side translation mode flip!
F_T4_START = 1096       # 18.27s: Converging shutter slam dead-on Bar 10.5 resolving Rhodes chord!
F_FINALE_LAND = 1103    # 18.38s: Sculptural End Mark punches out
F_T4_END = 1111
F_SETTLED = 1163        # 19.38s -> 1.92s completely stationary, 100% music-only hold!

HERO_STILLS = [
    ("01-freeform-corner-resize", 104),
    ("02-styling-live-morph", 412),
    ("03-element-visibilities-right", 714),
    ("04-translation-side-by-side", 1024),
    ("05-end-mark", 1236),
]

_SURF_A = surfaces.make_surface()
_SURF_B = surfaces.make_surface()
_SETTLED_FINALE_RGB: np.ndarray | None = None


def build_edit_manifest() -> list[dict]:
    return [
        {
            "frame": 0, "kind": "product",
            "label": "Opens directly on sculptural Android phone with glowing corner resize arc morphing 1-line strip -> tall 4-line card -> wide bar + Reset Overlay Layout",
            "line": "Resize freely. Fit any screen.", "role": "promise",
            "feature": "Free-Form Window Resize", "motion": "stretch",
            "carry": "glowing bottom-right corner grip arc reflowing lyrics live",
            "readable": 14, "read_until": F_T1_START - 2, "sample": 104,
        },
        {
            "frame": F_T1_START, "kind": "action",
            "label": "Window Configs Section 1 (Styling) morphs live border, bg/text colors, opacity, font family, max font size, outline width & alignment",
            "line": "Style every pixel.", "role": "proof",
            "feature": "Window Configs — Styling", "motion": "eject",
            "carry": "live Styling controls morphing the Android floating window on beat",
            "readable": F_T1_START + 16, "read_until": F_T2_START - 2, "sample": 412,
        },
        {
            "frame": F_T2_START, "kind": "action",
            "label": "fx.bands polarity shift moves Android phone Left -> Right for Section 2 (Element Visibilities): Milliseconds, Progress Bar, Blank Lines, Animation & Tolerance",
            "line": "Show only what matters.", "role": "proof",
            "feature": "Window Configs — Element Visibilities", "motion": "bands",
            "carry": "live phone overlay reacting to milliseconds, progress bar, and tolerance toggles",
            "readable": F_T2_END + 6, "read_until": F_T3_START - 2, "sample": 714,
        },
        {
            "frame": F_T3_START, "kind": "result",
            "label": "fx.bands reveals Section 3 (Translation Settings): Show Translation, Preferred Language, Stacked <-> Side-by-Side display mode & Built-in AI Translator",
            "line": "Bilingual, styled to match.", "role": "proof",
            "feature": "Window Configs — Translation Settings", "motion": "bands",
            "carry": "live bilingual overlay switching Stacked -> Side-by-Side inside floating window",
            "readable": F_T3_END + 6, "read_until": F_T4_START - 2, "sample": 1024,
        },
        {
            "frame": F_T4_START, "kind": "brand",
            "label": "Converging shutter slam reveals sculptural Floating Lyrics End Mark with 1.92s 100% music-only stationary hold",
            "line": "Your lyrics. Styled your way.", "role": "lockup",
            "motion": "slam", "carry": "converging shutters collapsing onto optically centered mark",
            "readable": F_T4_END + 18, "read_until": TOTAL_FRAMES, "sample": 1236,
        },
    ]


# ── Act 1 (f0..215): Free-Form Corner Resize Hook right on Sculptural Android Phone! ──
def _render_act1_resize(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    rgb = cinema.draw_act2a_freeform_resize(surface, t, frame, f_start=0, f_end=F_T1_START)
    in_p = st.arrive(t, 0.0, 0.34)
    breath = 0.03 * math.sin(math.pi * st.phase(t, 0.25, (F_T1_START - 12) / FPS))
    return transitions.zoom_crop_plate(rgb, zoom=1.06 - 0.06 * in_p + breath, cx=760.0, cy=420.0)


# ── Act 2 (f216..569): Deep-Dive Section 1 — Styling (All Real Controls Morphing Live!) ──
def _render_act2_styling(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    local_t = max(0.0, t - F_T1_START / FPS)
    stage = 2 if frame >= F_STYLE_3 else (1 if frame >= F_STYLE_2 else 0)
    orbs = [
        (560.0 + 40.0 * math.sin(local_t * 1.1), 460.0, 780.0, ("#125644", "#15466C", "#3A225E")[stage], 0.58),
        (1460.0, 320.0, 620.0, "#1D2C56", 0.40),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    if stage == 0:
        ov_kw = dict(bg_hex="#0F1F1B", bg_opacity=0.92, show_border=True, border_hex="#6EE7B7", text_hex="#EAFFF5", font_size=18.5, outline_width=0.0, alignment="left", show_progress=False)
        sw_bg, sw_txt, op_f, op_s, fs_f, fs_s, out_f, out_s, al_lbl, font_lbl = "#0F1F1B", "#EAFFF5", 0.92, "92%", 0.42, "20 sp", 0.0, "0.0 px", "Left", "System Sans"
    elif stage == 1:
        ov_kw = dict(bg_hex="#13263E", bg_opacity=0.84, show_border=True, border_hex="#38BDF8", text_hex="#E0F2FE", font_size=21.5, outline_width=1.4, outline_hex="#040C18", alignment="alternating", show_progress=False)
        sw_bg, sw_txt, op_f, op_s, fs_f, fs_s, out_f, out_s, al_lbl, font_lbl = "#13263E", "#E0F2FE", 0.84, "84%", 0.62, "26 sp", 0.56, "1.4 px", "Alternating", "Display Sans"
    else:
        ov_kw = dict(bg_hex="#211636", bg_opacity=0.76, show_border=True, border_hex="#C084FC", text_hex="#FEF08A", font_size=23.0, outline_width=1.8, outline_hex="#090512", alignment="center", show_progress=False)
        sw_bg, sw_txt, op_f, op_s, fs_f, fs_s, out_f, out_s, al_lbl, font_lbl = "#211636", "#FEF08A", 0.76, "76%", 0.76, "30 sp", 0.72, "1.8 px", "Center", "Custom Font"

    ov_rect = cinema._draw_phone_shell_with_custom_overlay(
        c, 456.0, 540.0, w=416.0, h=890.0,
        overlay_x_rel=14.0, overlay_y_rel=118.0, overlay_w=364.0, overlay_h=228.0,
        overlay_kwargs=ov_kw, t=t,
    )

    px, py, pw, ph = 756.0, 198.0, 1020.0, 742.0
    p_in = st.arrive(t, F_T1_START / FPS, (F_T1_START + 18) / FPS)
    typography.draw_two_tone_headline(c, "Style", "every pixel.", px + pw / 2.0, 118.0, 64.0, tokens.argb("#FFFFFF", p_in), tokens.argb("#6EE7B7", p_in), tokens.FONT_BOLD, tracking=-0.036)
    typography.draw_text(c, "Window Configs  ·  Section 1 of 3: Styling", px + pw / 2.0, 168.0, 19.0, tokens.argb("#9CB5AA", 0.92 * p_in), tokens.FONT_SEMIBOLD, align=0.5, center_y=True)

    cinema.draw_glass_card(c, px, py + 16.0 * (1.0 - p_in), pw, ph, radius=38.0, dark=True, shadow_strength=1.18, emerald_rim=0.45)
    card_y = py + 16.0 * (1.0 - p_in)
    bx, col2 = px + 44, px + pw * 0.53

    # Row 1: Show window border + Use App Color / Custom Colors
    r1 = card_y + 62
    typography.draw_text(c, "Show window border", bx, r1, 20.5, tokens.argb("#F0FAF6", 1.0), tokens.FONT_SEMIBOLD, center_y=True)
    cinema._draw_switch(c, px + pw * 0.45, r1, True, 1.0)

    typography.draw_text(c, "Background & Text Color", col2, r1, 20.5, tokens.argb("#F0FAF6", 1.0), tokens.FONT_SEMIBOLD, center_y=True)
    c.drawCircle(px + pw - 92, r1, 14.0, sk.Paint(AntiAlias=True, Color=tokens.argb(sw_bg, 1.0)))
    c.drawCircle(px + pw - 92, r1, 14.0, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.0, Color=tokens.argb("#FFFFFF", 0.72)))
    c.drawCircle(px + pw - 54, r1, 14.0, sk.Paint(AntiAlias=True, Color=tokens.argb(sw_txt, 1.0)))
    c.drawCircle(px + pw - 54, r1, 14.0, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.0, Color=tokens.argb("#FFFFFF", 0.72)))

    c.drawLine(bx, card_y + 114, px + pw - 44, card_y + 114, sk.Paint(Color=tokens.argb("#FFFFFF", 0.09), StrokeWidth=1.2))

    # Row 2: Window Opacity + Max Lyric Font Size
    r2 = card_y + 168
    typography.draw_text(c, "Window Opacity (0–100%)", bx, r2, 19.5, tokens.argb("#CFE2DA", 1.0), tokens.FONT_SEMIBOLD, center_y=True)
    typography.draw_text(c, op_s, px + pw * 0.47, r2, 19.0, tokens.argb("#6EE7B7", 1.0), tokens.FONT_BOLD, align=1.0, center_y=True, tnum=True)
    cinema._draw_slider(c, bx, r2 + 36, pw * 0.43, op_f, "#34D399", 1.0)

    typography.draw_text(c, "Max Lyric Font Size (4–72sp)", col2, r2, 19.5, tokens.argb("#CFE2DA", 1.0), tokens.FONT_SEMIBOLD, center_y=True)
    typography.draw_text(c, fs_s, px + pw - 44, r2, 19.0, tokens.argb("#6EE7B7", 1.0), tokens.FONT_BOLD, align=1.0, center_y=True, tnum=True)
    cinema._draw_slider(c, col2, r2 + 36, pw * 0.43, fs_f, "#34D399", 1.0)

    # Row 3: Text Outline Width & Color + Font Family
    r3 = card_y + 296
    typography.draw_text(c, "Text Outline Width & Color", bx, r3, 19.5, tokens.argb("#CFE2DA", 1.0), tokens.FONT_SEMIBOLD, center_y=True)
    typography.draw_text(c, out_s, px + pw * 0.47, r3, 19.0, tokens.argb("#38BDF8", 1.0), tokens.FONT_BOLD, align=1.0, center_y=True, tnum=True)
    cinema._draw_slider(c, bx, r3 + 36, pw * 0.43, out_f, "#38BDF8", 1.0)

    typography.draw_text(c, "Font Family", col2, r3, 19.5, tokens.argb("#CFE2DA", 1.0), tokens.FONT_SEMIBOLD, center_y=True)
    surfaces.draw_pill(c, col2, r3 + 18, f"Active:  {font_lbl}", bg_color=tokens.argb("#152925", 0.96), text_color=tokens.argb("#A7F3D0", 1.0), border_color=tokens.argb("#34D399", 0.55), size=17.0, height=40.0, pad_x=18.0, dot_color=tokens.argb("#34D399", 1.0))

    c.drawLine(bx, card_y + 394, px + pw - 44, card_y + 394, sk.Paint(Color=tokens.argb("#FFFFFF", 0.09), StrokeWidth=1.2))

    # Row 4: Text Alignment + Use App Color + Reset Overlay Layout
    r4 = card_y + 448
    typography.draw_text(c, "Text Alignment", bx, r4, 20.5, tokens.argb("#F0FAF6", 1.0), tokens.FONT_SEMIBOLD, center_y=True)
    ax = bx
    for al_opt in ("Left", "Center", "Right", "Alternating"):
        sel = al_opt == al_lbl
        rr = surfaces.draw_pill(
            c, ax, r4 + 28, al_opt,
            bg_color=tokens.argb("#104434" if sel else "#182421", 0.96),
            text_color=tokens.argb("#A7F3D0" if sel else "#9BB0A7", 1.0),
            border_color=tokens.argb("#34D399" if sel else "#FFFFFF", 0.85 if sel else 0.14),
            size=18.0, height=46.0, pad_x=22.0,
        )
        ax = rr[2] + 14.0

    r5 = card_y + 592
    surfaces.draw_pill(c, bx, r5, "Use App Color  ·  Dynamic Palette", bg_color=tokens.argb("#112F25", 0.95), text_color=tokens.argb("#6EE7B7", 1.0), border_color=tokens.argb("#34D399", 0.55), size=17.5, height=46.0, pad_x=20.0, dot_color=tokens.argb("#34D399", 1.0))
    surfaces.draw_pill(c, px + pw - 296, r5, "Reset Overlay Layout", bg_color=tokens.argb("#1A252D", 0.96), text_color=tokens.argb("#E2E8F0", 1.0), border_color=tokens.argb("#FFFFFF", 0.22), size=17.5, height=46.0, pad_x=22.0)

    rgb = surface.to_rgb()
    for hf, hc in ((F_STYLE_2, "#38BDF8"), (F_STYLE_3, "#C084FC")):
        if hf <= frame <= hf + 20:
            u = (frame - hf) / 20.0
            rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in ov_rect), math.sin(math.pi * u) * 0.85, color_hex=hc, radius=28.0, corner_radius=20.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 3 (f570..857): Section 2 — Element Visibilities (Phone shifted RIGHT via fx.bands!) ──
def _render_act3_visibilities(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    local_t = max(0.0, t - F_T2_START / FPS)
    ms_on = frame >= F_VIS_MILLIS
    tol_on = frame >= F_VIS_TOL
    orbs = [
        (1380.0 + 40.0 * math.sin(local_t * 1.0), 480.0, 780.0, "#104C6A", 0.58),
        (420.0, 320.0, 620.0, "#124E3E", 0.42),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1314", base_bot="#06090A", orbs=orbs)
    c = surface.canvas

    # Phone anchored RIGHT (x=76%) reacting live to Milliseconds + Progress Bar toggles!
    ov_rect = cinema._draw_phone_shell_with_custom_overlay(
        c, 1464.0, 540.0, w=416.0, h=890.0,
        overlay_x_rel=14.0, overlay_y_rel=128.0, overlay_w=364.0, overlay_h=142.0,
        overlay_kwargs=dict(
            bg_hex="#0F2024", bg_opacity=0.94, show_border=True, border_hex="#38BDF8",
            text_hex="#E0F2FE", font_size=18.5, alignment="left",
            show_millis=ms_on, show_progress=ms_on,
        ),
        t=t,
    )

    px, py, pw, ph = 136.0, 198.0, 1020.0, 742.0
    typography.draw_two_tone_headline(c, "Show only", "what matters.", px + pw / 2.0, 118.0, 64.0, tokens.argb("#FFFFFF", 1.0), tokens.argb("#38BDF8", 1.0), tokens.FONT_BOLD, tracking=-0.036)
    typography.draw_text(c, "Window Configs  ·  Section 2 of 3: Element Visibilities", px + pw / 2.0, 168.0, 19.0, tokens.argb("#9CB5AA", 0.92), tokens.FONT_SEMIBOLD, align=0.5, center_y=True)

    cinema.draw_glass_card(c, px, py, pw, ph, radius=38.0, dark=True, shadow_strength=1.18, emerald_rim=0.42)
    bx, col2 = px + 44, px + pw * 0.53

    toggles = [
        ("Show Milliseconds", "01:24.38 precision timestamp", ms_on, bx, py + 74),
        ("Show Progress Bar", "Live bottom track indicator", ms_on, col2, py + 74),
        ("Hide \"No Lyrics Found\"", "Stay transparent when missing", True, bx, py + 214),
        ("Hide Blank Lines", "Skip empty instrumental rows", True, col2, py + 214),
        ("Animated Line Transition", "Smooth scroll vs instant jump", tol_on, bx, py + 354),
    ]
    for tl, sub, on_v, tx_i, ty_i in toggles:
        typography.draw_text(c, tl, tx_i, ty_i, 21.5, tokens.argb("#F0FAF6", 1.0), tokens.FONT_BOLD, center_y=True)
        typography.draw_text(c, sub, tx_i, ty_i + 30, 15.5, tokens.argb("#8DA89E", 0.90), tokens.FONT_REGULAR, center_y=True)
        sw_x = (px + pw * 0.45) if tx_i == bx else (px + pw - 68)
        cinema._draw_switch(c, sw_x, ty_i + 12, on_v, 1.0)

    c.drawLine(bx, py + 458, px + pw - 44, py + 458, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.3))

    # Timing Tolerance (-10s to +10s) live interactive slider
    tol_y = py + 528
    typography.draw_text(c, "Timing Tolerance  (-10s to +10s)", bx, tol_y, 22.0, tokens.argb("#F0FAF6", 1.0), tokens.FONT_BOLD, center_y=True)
    tol_p = 0.50 + (0.20 * math.sin((frame - F_VIS_TOL) * 0.10) if tol_on else 0.0)
    tol_ms = round((tol_p - 0.5) * 2000 / 50) * 50
    tol_txt = f"+{tol_ms} ms" if tol_ms >= 0 else f"{tol_ms} ms"
    typography.draw_text(c, tol_txt, px + pw - 44, tol_y, 22.0, tokens.argb("#38BDF8", 1.0), tokens.FONT_BOLD, align=1.0, center_y=True, tnum=True)
    cinema._draw_slider(c, bx, tol_y + 44, pw - 88, tol_p, "#38BDF8", 1.0)
    typography.draw_text(c, "Fine-tune sync window across live recordings without changing files.", bx, tol_y + 92, 17.0, tokens.argb("#8DA89E", 0.90), tokens.FONT_REGULAR, center_y=True)

    rgb = surface.to_rgb()
    if F_VIS_MILLIS <= frame <= F_VIS_MILLIS + 20:
        u = (frame - F_VIS_MILLIS) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in ov_rect), math.sin(math.pi * u) * 0.86, color_hex="#38BDF8", radius=28.0, corner_radius=20.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 4 (f858..1095): Section 3 — Translation Settings (Phone LEFT, NO Special Settings / NO PRO / NO BYOK!) ──
def _render_act4_translation_settings(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    local_t = max(0.0, t - F_T3_START / FPS)
    is_side = frame >= F_TRANS_SIDE
    orbs = [
        (560.0 + 40.0 * math.sin(local_t * 1.0), 480.0, 780.0, "#105844" if not is_side else "#164A6A", 0.58),
        (1460.0, 320.0, 620.0, "#24225E", 0.42),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    ov_rect = cinema._draw_phone_shell_with_custom_overlay(
        c, 456.0, 540.0, w=416.0, h=890.0,
        overlay_x_rel=14.0, overlay_y_rel=126.0, overlay_w=364.0,
        overlay_h=150.0 if not is_side else 118.0,
        overlay_kwargs=dict(
            bg_hex="#13221E", bg_opacity=0.94, show_border=True, border_hex="#6EE7B7",
            text_hex="#EAFFF5", font_size=18.0 if not is_side else 15.5,
            alignment="center", show_progress=True, show_translation=True,
            trans_mode="side_by_side" if is_side else "stacked",
        ),
        t=t,
    )

    px, py, pw, ph = 756.0, 198.0, 1020.0, 742.0
    typography.draw_two_tone_headline(c, "Bilingual,", "styled to match.", px + pw / 2.0, 118.0, 64.0, tokens.argb("#FFFFFF", 1.0), tokens.argb("#6EE7B7", 1.0), tokens.FONT_BOLD, tracking=-0.036)
    typography.draw_text(c, "Window Configs  ·  Section 3 of 3: Translation Settings", px + pw / 2.0, 168.0, 19.0, tokens.argb("#9CB5AA", 0.92), tokens.FONT_SEMIBOLD, align=0.5, center_y=True)

    cinema.draw_glass_card(c, px, py, pw, ph, radius=38.0, dark=True, shadow_strength=1.18, emerald_rim=0.50)
    bx = px + 44

    # Show Translation toggle
    typography.draw_text(c, "Show Translation", bx, py + 66, 24.0, tokens.argb("#F0FAF6", 1.0), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(c, "Display bilingual lyrics right inside your floating window", bx, py + 98, 16.5, tokens.argb("#8DA89E", 0.90), tokens.FONT_REGULAR, center_y=True)
    cinema._draw_switch(c, px + pw - 74, py + 76, True, 1.0)
    c.drawLine(bx, py + 142, px + pw - 44, py + 142, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.3))

    # Preferred Language
    typography.draw_text(c, "Preferred Language", bx, py + 190, 22.0, tokens.argb("#CFE2DA", 1.0), tokens.FONT_BOLD, center_y=True)
    langs = [("English", tokens.FONT_SEMIBOLD, True), ("繁體中文", tokens.FONT_ZH_BOLD, False), ("日本語", tokens.FONT_JP_BOLD, False), ("한국어", tokens.FONT_KR_BOLD, False), ("Español", tokens.FONT_SEMIBOLD, False)]
    lx = bx
    for lb, fp, sel in langs:
        adv, _ = typography.measure_text(lb, 18.5, fp)
        lw = adv + 46.0
        rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(lx, py + 224, lw, 46.0), 23.0, 23.0)
        c.drawRRect(rr, sk.Paint(AntiAlias=True, Color=tokens.argb("#104434" if sel else "#162220", 0.96)))
        c.drawRRect(rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.0 if sel else 1.2, Color=tokens.argb("#34D399" if sel else "#FFFFFF", 0.85 if sel else 0.16)))
        typography.draw_text(c, lb, lx + lw / 2.0, py + 247, 18.5, tokens.argb("#A7F3D0" if sel else "#CBDCD5", 1.0), fp, align=0.5, center_y=True)
        lx += lw + 14.0

    # Display Mode: Stacked vs Side-by-Side
    typography.draw_text(c, "Translation Display Mode", bx, py + 332, 22.0, tokens.argb("#CFE2DA", 1.0), tokens.FONT_BOLD, center_y=True)
    for m_lbl, m_sub, sel, mx in (("Stacked", "Original line above translation", not is_side, bx), ("Side-by-Side", "Two clean parallel columns", is_side, bx + 466)):
        mw, mh = 446.0, 126.0
        my = py + 366
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(mx, my, mw, mh), 24.0, 24.0), sk.Paint(AntiAlias=True, Color=tokens.argb("#0E3C2D" if sel else "#15201D", 0.94)))
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(mx, my, mw, mh), 24.0, 24.0), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.0 if sel else 1.2, Color=tokens.argb("#34D399" if sel else "#FFFFFF", 0.85 if sel else 0.14)))
        typography.draw_text(c, m_lbl, mx + 26, my + 44, 24.0, tokens.argb("#FFFFFF" if sel else "#9BB0A7", 1.0), tokens.FONT_BOLD, center_y=True)
        typography.draw_text(c, m_sub, mx + 26, my + 82, 16.0, tokens.argb("#A7F3D0" if sel else "#7C9389", 0.92), tokens.FONT_REGULAR, center_y=True)
        if sel:
            cinema.draw_checkmark(c, mx + mw - 36, my + 44, 14.0, tokens.argb("#34D399", 1.0), stroke=2.8)

    # Built-in AI Translator clean footer (ZERO PRO / ZERO BYOK / ZERO Offline Pronunciation!)
    c.drawLine(bx, py + 536, px + pw - 44, py + 536, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.3))
    typography.draw_text(c, "Built-in AI Translator", bx, py + 586, 22.0, tokens.argb("#F0FAF6", 1.0), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(c, "Instant shared catalog cache  ·  Private local .lrc files stay private", bx, py + 618, 16.5, tokens.argb("#9CB5AA", 0.92), tokens.FONT_REGULAR, center_y=True)
    surfaces.draw_pill(c, bx, py + 654, "Built-in AI  ·  Zero API keys", bg_color=tokens.argb("#113A2C", 0.96), text_color=tokens.argb("#6EE7B7", 1.0), border_color=tokens.argb("#34D399", 0.65), size=16.5, height=42.0, pad_x=18.0, dot_color=tokens.argb("#34D399", 1.0))
    surfaces.draw_pill(c, bx + 296, py + 654, "Shared Instant Cache", bg_color=tokens.argb("#162A42", 0.96), text_color=tokens.argb("#93C5FD", 1.0), border_color=tokens.argb("#60A5FA", 0.58), size=16.5, height=42.0, pad_x=18.0, dot_color=tokens.argb("#60A5FA", 1.0))

    rgb = surface.to_rgb()
    if F_TRANS_SIDE <= frame <= F_TRANS_SIDE + 20:
        u = (frame - F_TRANS_SIDE) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in ov_rect), math.sin(math.pi * u) * 0.88, radius=28.0, corner_radius=20.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 5 (f1103..1278): Sculptural Brand End Mark (1.92s stationary music-only hold!) ──
def _render_act5_finale(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    global _SETTLED_FINALE_RGB
    if frame >= F_SETTLED and _SETTLED_FINALE_RGB is not None:
        return _SETTLED_FINALE_RGB
    rgb = cinema.draw_sculptural_finale(
        surface, t, t_land=F_FINALE_LAND / FPS, t_settled=F_SETTLED / FPS,
        tagline="Your lyrics. Styled your way.",
    )
    if frame >= F_SETTLED:
        _SETTLED_FINALE_RGB = rgb.copy()
    return rgb


def scene(t: float, frame: int) -> np.ndarray:
    if frame < F_T1_START:
        return _render_act1_resize(_SURF_A, t, frame)
    if frame < F_T2_START:
        rgb = _render_act2_styling(_SURF_A, t, frame)
        if F_T1_START <= frame <= F_T1_START + 6:
            rgb = transitions.directional_motion_blur(rgb, dx=16.0 * math.sin(math.pi * (frame - F_T1_START) / 6.0), dy=0.0)
        return rgb
    if frame < F_T2_END:
        p = st.travel(t, F_T2_START / FPS, F_T2_END / FPS, power=1.9)
        out = fx.bands(_render_act2_styling(_SURF_A, t, frame), _render_act3_visibilities(_SURF_B, t, frame), p, cuts=[260, 540, 820], order=[0.0, 0.25, 0.12, 0.38], lag=0.30, blur=30, direction=1, axis="x")
        return transitions.chromatic_edge_split(out, shift_px=5)
    if frame < F_T3_START:
        return _render_act3_visibilities(_SURF_A, t, frame)
    if frame < F_T3_END:
        p = st.travel(t, F_T3_START / FPS, F_T3_END / FPS, power=1.9)
        return fx.bands(_render_act3_visibilities(_SURF_A, t, frame), _render_act4_translation_settings(_SURF_B, t, frame), p, cuts=[280, 580, 840], order=[0.20, 0.0, 0.30, 0.12], lag=0.30, blur=30, direction=-1, axis="x")
    if frame < F_T4_START:
        return _render_act4_translation_settings(_SURF_A, t, frame)
    if frame < F_T4_END:
        p = st.travel(t, F_T4_START / FPS, F_T4_END / FPS, power=2.0)
        return transitions.converging_shutter_slam(_render_act4_translation_settings(_SURF_A, t, frame), _render_act5_finale(_SURF_B, t, frame), p)
    return _render_act5_finale(_SURF_A, t, frame)


def build_audio_plan(work_dir: Path):
    # Single seamless bar-locked splice on 124.0 BPM ElevenLabs Music v2.5:
    #   f0   (0.00s, Bar 1) -> source 0.0095s (crisp finger snaps & glossy Rhodes)
    #   f697 (11.62s, Bar 7) -> source 25.171s (bright chorus -> silky warm Rhodes resolving chord 18.38..21.30s!)
    raw_bed = st.music_cut(
        str(BGM_PATH),
        [(0, 0.0095), (697, 25.1710)],
        seconds=SECONDS,
        fps=FPS,
        overlap=0.025,
    )
    bed = pro_audio.apply_breath_drops(
        raw_bed, FPS,
        drops=[
            (F_T2_START, F_T2_START + 5, 0.24),
            (F_T3_START, F_T3_START + 5, 0.25),
        ],
    )
    clips = pro_audio.prepare_elevenlabs_sfx(ELEVENLABS_SFX_DIR, work_dir / "elevenlabs_sfx")
    c_path = lambda k: str(clips[k][0])
    c_hit = lambda k: clips[k][1]
    c_dur = lambda k: clips[k][2]

    # 15 restrained bespoke ElevenLabs SFX cues (0.70/s; ZERO SFX after f968 -> 100% music-only End Mark!)
    cues = [
        st.Cue(c_path("tap_soft"), 10, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.6, "Corner resize grip activates (el-tap-soft)", pan=-0.24),
        st.Cue(c_path("whoosh_short"), 52, c_hit("whoosh_short"), 0.0, c_dur("whoosh_short"), -10.8, "Overlay stretches into tall 4-line card (el-whoosh-short)", pan=-0.20),
        st.Cue(c_path("tap_soft"), 126, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.4, "Overlay snaps to sleek wide bar (el-tap-soft)", pan=-0.20),
        st.Cue(c_path("whoosh_fast"), F_T1_START, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.6, "Window Configs Section 1 — Styling cards eject (el-whoosh-fast)", pan=0.22),
        st.Cue(c_path("tap_soft"), F_T1_START + 42, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.6, "Border & color swatches active (el-tap-soft)", pan=0.24),
        st.Cue(c_path("sync_lock"), F_STYLE_2, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -9.6, "Styling morph -> Cobalt / Sky Outline / Alternating (el-sync-lock)", pan=-0.16),
        st.Cue(c_path("sync_lock"), F_STYLE_3, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -9.6, "Styling morph -> Velvet / Gold / Custom Font (el-sync-lock)", pan=-0.16),
        st.Cue(c_path("whoosh_fast"), F_T2_START + 4, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.4, "fx.bands shifts phone Left->Right for Element Visibilities (el-whoosh-fast)", pan=0.28),
        st.Cue(c_path("shutter_snap"), F_VIS_MILLIS, c_hit("shutter_snap"), 0.0, c_dur("shutter_snap"), -10.0, "Milliseconds & Progress Bar toggled ON (el-shutter-snap)", pan=0.24),
        st.Cue(c_path("tap_soft"), F_VIS_TOL, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -11.8, "Animated Transition & Timing Tolerance active (el-tap-soft)", pan=-0.20),
        st.Cue(c_path("whoosh_fast"), F_T3_START + 4, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.6, "fx.bands reveals Section 3 — Translation Settings (el-whoosh-fast)", pan=-0.24),
        st.Cue(c_path("tap_soft"), F_T3_END + 18, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.4, "Preferred language row settles (el-tap-soft)", pan=0.22),
        st.Cue(c_path("sync_lock"), F_TRANS_SIDE, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -9.4, "Stacked -> Side-by-Side display mode toggle (el-sync-lock)", pan=-0.18),
        # Final 5.1s (including entire 2.92s End Mark + 1.92s hold): 100% MUSIC ONLY!
    ]
    ducks = [
        (F_T1_START, 0.03, 0.10, 2.2),
        (F_STYLE_2, 0.03, 0.10, 2.0),
        (F_STYLE_3, 0.03, 0.10, 2.0),
        (F_T2_START + 4, 0.03, 0.11, 2.4),
        (F_T3_START + 4, 0.03, 0.11, 2.4),
        (F_TRANS_SIDE, 0.03, 0.10, 2.0),
    ]
    return bed, cues, ducks


def save_stills(out_dir: Path) -> None:
    stills_dir = out_dir / "stills"
    stills_dir.mkdir(parents=True, exist_ok=True)
    for name, f in HERO_STILLS:
        bgr = cv2.cvtColor(scene(f / FPS, f), cv2.COLOR_RGB2BGR)
        p = stills_dir / f"{name}.png"
        cv2.imwrite(str(p), bgr)
        print(f"Saved still: {p} (f{f}, {f/FPS:.2f}s)")


def save_contact_sheet(movie_path: Path, out_path: Path) -> None:
    cap = cv2.VideoCapture(str(movie_path))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cols, rows = 4, 4
    indices = [round(18 + i * (total - 38) / (cols * rows - 1)) for i in range(cols * rows)]
    tw, th, pad, header_h = 480, 270, 12, 54
    sheet = np.full((header_h + rows * th + (rows + 1) * pad, cols * tw + (cols + 1) * pad, 3), 18, dtype=np.uint8)
    cv2.putText(sheet, f"Floating Lyrics 06-window-customization | 124.0 BPM ElevenLabs BGM+SFX | 1920x1080@60 | {SECONDS:.2f}s", (pad + 4, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.66, (235, 245, 240), 2, cv2.LINE_AA)
    for idx, fno in enumerate(indices):
        cap.set(cv2.CAP_PROP_POS_FRAMES, fno)
        ok, bgr = cap.read()
        if not ok:
            continue
        thumb = cv2.resize(bgr, (tw, th), interpolation=cv2.INTER_AREA)
        cv2.rectangle(thumb, (tw - 146, th - 28), (tw - 6, th - 6), (14, 22, 20), -1)
        cv2.putText(thumb, f"f{fno:04d} | {fno/FPS:05.2f}s", (tw - 138, th - 11), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (185, 237, 206), 1, cv2.LINE_AA)
        r, col = divmod(idx, cols)
        sheet[header_h + pad + r * (th + pad) : header_h + pad + r * (th + pad) + th, pad + col * (tw + pad) : pad + col * (tw + pad) + tw] = thumb
    cap.release()
    cv2.imwrite(str(out_path), sheet)
    print(f"Saved contact sheet: {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Floating Lyrics 06-window-customization (V8 Cinema)")
    parser.add_argument("--stills-only", action="store_true")
    parser.add_argument("--audio-only", action="store_true")
    args = parser.parse_args()

    out_dir = FILM_DIR / "out"
    work_dir = FILM_DIR / "work"
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    edit_manifest = build_edit_manifest()
    (FILM_DIR / "edit.json").write_text(json.dumps(edit_manifest, indent=2) + "\n", encoding="utf-8")

    if args.stills_only:
        save_stills(out_dir)
        return

    cuts = sorted(set([F_T1_START, F_STYLE_2, F_STYLE_3, F_T2_START, F_T2_END, F_VIS_MILLIS, F_VIS_TOL, F_T3_START, F_T3_END, F_TRANS_SIDE, F_T4_START, F_T4_END]))
    pic_mp4 = work_dir / "picture.mp4"
    if not args.audio_only:
        if pic_mp4.exists():
            pic_mp4.unlink()
        print(f"Rendering 06-window-customization ({TOTAL_FRAMES} frames @ 1920x1080 60fps Rec.709)...")
        st.render(scene, str(pic_mp4), SECONDS, fps=FPS, cuts=cuts, samples=1, crf=16, threads=4)

    final_mp4 = out_dir / "floating-lyrics-window-customization-1080p60.mp4"
    if final_mp4.exists():
        final_mp4.unlink()
    bed, cues, ducks = build_audio_plan(work_dir)
    st.finish(str(pic_mp4), str(final_mp4), SECONDS, FPS, bed=bed, cues=cues, ducks=ducks, fade=0.30, lufs=-14.3, log=str(work_dir / "cues.json"))
    matches = st.sync_cues(str(final_mp4), cues, fps=FPS)
    (work_dir / "matches.json").write_text(json.dumps(matches, indent=2), encoding="utf-8")
    save_stills(out_dir)
    save_contact_sheet(final_mp4, out_dir / "contact-sheet.png")
    print(f"06-window-customization complete: {final_mp4}")


if __name__ == "__main__":
    main()
