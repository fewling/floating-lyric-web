"""Floating Lyrics — Film 04: Fullscreen Lyric Stage & Karaoke Mode (04-lyric-stage-karaoke)
1920x1080 @ 60fps progressive Rec.709 H.264 MP4 + 48kHz stereo AAC | 21.30s | 125.0 BPM.

V8 Cinema + Match-Cut Arc (ElevenLabs Music v2.5 + Shared Bespoke ElevenLabs SFX v3 Pack):
  - Hook (0.00-3.20s): Opens directly inside the dark nocturnal /stage canvas from frame 0 —
    ambient concert glow wakes on beat 1 as KaraokeInterludeDots count down into a 60fps
    word-by-word sweep ('Fullscreen Lyric Stage.'). Zero PRO / Word-synced / AI synced pills!
  - The Aha! Contrast (3.20-7.50s): Sharp fx.split contrast transforming flat 'Standard line sync'
    -> luminous 'Word-by-word Karaoke' with 1.06x active-word lift, fx.spill syllable bloom, and
    true optical depth-of-field Gaussian bokeh.
  - Two Honest Paths (7.50-11.52s): Warm-paper fx.bands split card showing real shipped paths:
    1) .elrc Local Files (Instant · Free)
    2) Karaoke Studio Audio Sync (Sync your own local audio file · 2 Free Starter Credits ·
       Pay-Per-Use · No Subscription — zero yt-dlp/scraping, zero pure-text AI timing).
  - Bar 7 Concert Drop -> Landscape Standby Mode (11.52-18.13s): 100ms breath dip -> cellular
    fx.Front eruption dead-on Bar 7 euphoric melodic house drop -> emerald to indigo/violet/amber
    concert bloom -> seamless physical shrink-into-titanium-bezel Landscape Standby Phone on desk.
  - Sculptural End Mark (18.23-21.30s): Converging shutter slam -> optically centered mark +
    2.07s completely stationary, 100% music-only resolving chord hold.

Usage:
    python films/04-lyric-stage-karaoke/build.py --stills-only
    python films/04-lyric-stage-karaoke/build.py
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

# ── Exact Beat Grid: ElevenLabs Music v2.5 (125.0 BPM, b0=0.0089s, 21.30s) ──
BPM = 125.0
BEAT_ZERO_S = 0.0089
SECONDS = 21.30
FPS = tokens.FPS
TOTAL_FRAMES = round(SECONDS * FPS)  # 1278 frames

BGM_PATH = FILM_DIR / "audio" / "downloads" / "04-karaoke-stage-125bpm.mp3"
ELEVENLABS_SFX_DIR = FILMS_ROOT / "shared" / "audio" / "elevenlabs-sfx"

# Key beat-locked frame anchors (1 beat = 28.80f, 1 bar = 115.20f)
F_T1_START = 192        # 3.20s: sharp fx.split into Standard vs Word-by-word Aha! contrast
F_T1_END = 214
F_AHA_FLIP = 290        # 4.83s (Beat 10): Standard line sync -> Word-by-word Karaoke punch!
F_T2_START = 450        # 7.50s: fx.bands polarity slam onto bright warm paper (Two Honest Paths)
F_T2_END = 462
F_AUDIO_SYNC_LOCK = 562 # 9.37s: Karaoke Studio Audio Sync waveform word-lock pulse!
F_T3_START = 685        # 11.42s: 100ms breath dip into cellular fx.Front Bar 7 Concert Drop!
F_BAR7_DROP = 691       # 11.52s (Bar 7 / Beat 24): Euphoric melodic house drop!
F_T3_END = 706
F_LANDSCAPE = 884       # 14.73s: Seamless physical shrink-into-titanium-bezel Landscape Standby Phone!
F_T4_START = 1087       # 18.12s: Converging shutter slam dead-on Bar 10.5!
F_FINALE_LAND = 1094    # 18.23s: End Mark punches out
F_T4_END = 1102
F_SETTLED = 1154        # 19.23s -> 2.07s completely stationary, 100% music-only hold!

HERO_STILLS = [
    ("01-stage-wake-dots", 76),
    ("02-word-karaoke-aha", 342),
    ("03-elrc-and-studio-sync", 614),
    ("04-bar7-concert-drop", 796),
    ("05-landscape-standby", 968),
    ("06-end-mark", 1236),
]

_SURF_A = surfaces.make_surface()
_SURF_B = surfaces.make_surface()
_SETTLED_FINALE_RGB: np.ndarray | None = None


def _dist_words(words: list[str], t0: float, t1: float) -> list[tuple[str, float, float]]:
    weights = [max(2.0, float(len(w))) for w in words]
    tot = sum(weights)
    span = max(0.25, t1 - t0)
    cur = t0
    out: list[tuple[str, float, float]] = []
    for w, wt in zip(words, weights):
        d = span * (wt / tot)
        out.append((w, round(cur, 3), round(cur + d, 3)))
        cur += d
    return out


# Hook / Aha stage lines (0.00s..7.50s)
HOOK_LINES = [
    {"start": 0.00, "words": _dist_words(["The", "lights", "drop", "low", "across", "the", "room"], 0.68, 2.95)},
    {"start": 3.20, "words": _dist_words(["Every", "word", "lifts", "right", "off", "the", "beat"], 4.82, 7.20)},
    {"start": 7.40, "words": _dist_words(["And", "keeps", "the", "melody", "alive"], 7.50, 9.40)},
]

# Bar 7 Concert -> Landscape Standby lines (stage_t = t - F_BAR7_DROP/FPS, 0..6.7s)
CONCERT_LINES = [
    {"start": 0.00, "words": _dist_words(["The", "city", "settles", "into", "blue"], 0.14, 1.82)},
    {"start": 1.92, "words": _dist_words(["A", "little", "light", "comes", "drifting", "through"], 1.96, 3.68)},
    {"start": 3.84, "words": _dist_words(["We", "take", "the", "long", "way", "home", "tonight"], 3.88, 6.48)},
]


def build_edit_manifest() -> list[dict]:
    return [
        {
            "frame": 0, "kind": "product",
            "label": "Opens directly inside dark nocturnal /stage canvas as ambient concert light and KaraokeInterludeDots wake into 60fps word sweep",
            "line": "Fullscreen Lyric Stage.", "role": "promise",
            "feature": "Fullscreen Nocturnal Lyric Stage", "motion": "snap",
            "carry": "animated interlude dots counting into 60fps word-by-word sweep",
            "readable": 16, "read_until": F_T1_START - 2, "sample": 76,
        },
        {
            "frame": F_T1_START, "kind": "action",
            "label": "fx.split + macro 1.14x punch contrasts flat Standard line sync against 60fps Word-by-word Karaoke with optical DOF bokeh",
            "line": "Standard line sync -> Word-by-word Karaoke.", "role": "proof",
            "feature": "60fps Word-by-Word Karaoke Highlight", "motion": "split",
            "carry": "1.06x active-word optical lift and linear-light syllable bloom",
            "readable": F_T1_END + 4, "read_until": F_T2_START - 2, "sample": 342,
        },
        {
            "frame": F_T2_START, "kind": "result",
            "label": "Bright warm-paper split proof of the two real timing paths: .elrc Local Files (Instant · Free) and Karaoke Studio Audio Sync (2 Free Starter Credits · Pay-Per-Use · No Subscription)",
            "line": "Two honest ways to power word timing.", "role": "proof",
            "feature": "Enhanced .elrc & Karaoke Studio Audio Sync Credits", "motion": "bands",
            "carry": "local .elrc syntax paired with local-audio waveform alignment lock",
            "readable": F_T2_END + 8, "read_until": F_T3_START - 2, "sample": 614,
        },
        {
            "frame": F_T3_START, "kind": "effect",
            "label": "100ms musical breath dip erupts via cellular fx.Front dead-on Bar 7 melodic house drop into full concert lighting",
            "motion": "erupt", "carry": "emerald cellular wave blooming into indigo/violet/amber stage",
            "sample": F_BAR7_DROP + 6,
        },
        {
            "frame": F_T3_END, "kind": "action",
            "label": "Dynamic full-bleed concert Karaoke stage shifting emerald -> midnight indigo/violet/amber on Bar 7-8 chorus",
            "feature": "Dynamic Concert Lighting Stage", "motion": "punch",
            "carry": "88px monumental sweeping karaoke lyrics with depth-of-field rows",
            "readable": F_T3_END + 8, "read_until": F_LANDSCAPE - 1, "sample": 796,
        },
        {
            "frame": F_LANDSCAPE, "kind": "result",
            "label": "Seamless physical shrink-into-titanium-bezel match-cut frames live Karaoke Stage inside horizontal Android Standby phone on desk",
            "line": "Fullscreen Karaoke Stage.", "role": "proof",
            "feature": "Landscape Standby / Desk Mode", "motion": "dolly",
            "carry": "live full-bleed OLED concert stage shrinking directly into horizontal hardware",
            "readable": F_LANDSCAPE + 16, "read_until": F_T4_START - 2, "sample": 968,
        },
        {
            "frame": F_T4_START, "kind": "brand",
            "label": "Converging shutter slam reveals sculptural Floating Lyrics End Mark with 2.07s 100% music-only stationary hold",
            "line": "Every word. Right on the beat.", "role": "lockup",
            "motion": "slam", "carry": "converging shutters collapsing onto optically centered mark",
            "readable": F_T4_END + 18, "read_until": TOTAL_FRAMES, "sample": 1236,
        },
    ]


# ── Act 1 (f0..191): Open directly inside dark /stage + KaraokeInterludeDots wake! ──
def _render_act1_stage_wake(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    wake = st.arrive(t, 0.0, 0.42)
    rgb = cinema.draw_v4_karaoke_stage(
        surface, t, t, frame,
        lines=HOOK_LINES,
        track_title="Small Hours",
        artist="Floating Lyrics  ·  Stage",
        stage_duration=7.2,
        palette_shift=0.0,
        flat_line_mode=False,
        compare_pill_alpha=0.0,
        show_beat_dots=(frame < 62),
        punch_zoom=1.06 - 0.06 * wake,
    )
    # Subtle top-center editorial intro title fading out smoothly before Act 2
    if frame < 178:
        a = st.arrive(t, 0.08, 0.34) * (1.0 - st.travel(t, 2.40, 2.95) if t >= 2.40 else 1.0)
        if a > 0.02:
            s_ov = surfaces.make_surface()
            s_ov.canvas.drawImage(sk.Image.fromarray(np.dstack([rgb, np.full((tokens.HEIGHT, tokens.WIDTH), 255, dtype=np.uint8)]), sk.ColorType.kRGBA_8888_ColorType), 0, 0)
            typography.draw_two_tone_headline(
                s_ov.canvas, "Fullscreen", "Lyric Stage.", tokens.WIDTH / 2.0, 224.0 + 10.0 * (1.0 - a), 62.0,
                tokens.argb("#FFFFFF", a), tokens.argb("#6EE7B7", a), tokens.FONT_BOLD, tracking=-0.036,
            )
            rgb = s_ov.to_rgb()
    return rgb


# ── Act 2 (f192..449): Sharp Aha! Contrast (Standard line sync -> Word-by-word Karaoke!) ──
def _render_act2_aha_contrast(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    is_word = frame >= F_AHA_FLIP
    flip_glow = math.sin(math.pi * (frame - F_AHA_FLIP) / 18.0) if F_AHA_FLIP <= frame <= F_AHA_FLIP + 18 else 0.0
    cmp_in = st.arrive(t, F_T1_START / FPS, (F_T1_START + 16) / FPS)
    if frame < F_AHA_FLIP:
        punch_z = 1.0
    elif frame < F_AHA_FLIP + 48:
        p_in = st.arrive(t, F_AHA_FLIP / FPS, (F_AHA_FLIP + 12) / FPS)
        p_rel = st.travel(t, (F_AHA_FLIP + 18) / FPS, (F_AHA_FLIP + 48) / FPS)
        punch_z = 1.0 + 0.14 * p_in * (1.0 - 0.85 * p_rel)
    else:
        punch_z = 1.02

    rgb = cinema.draw_v4_karaoke_stage(
        surface, t, t, frame,
        lines=HOOK_LINES,
        track_title="Small Hours",
        artist="Floating Lyrics  ·  Stage",
        stage_duration=7.4,
        palette_shift=st.travel(t, F_AHA_FLIP / FPS, F_T2_START / FPS) * 0.25 if is_word else 0.0,
        flat_line_mode=not is_word,
        compare_pill_alpha=cmp_in,
        compare_is_karaoke=is_word,
        compare_flip_glow=flip_glow,
        show_beat_dots=(F_AHA_FLIP <= frame < F_AHA_FLIP + 40),
        punch_zoom=punch_z,
    )
    if F_AHA_FLIP <= frame <= F_AHA_FLIP + 6:
        rgb = transitions.chromatic_edge_split(rgb, shift_px=5)
    return rgb


# ── Act 3 (f450..690): Two Honest Paths (.elrc Local Files + Karaoke Studio Audio Sync Credits) ──
def _render_act3_two_paths(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    cinema.fill_studio_paper(surface)
    c = surface.canvas

    p_in = st.arrive(t, F_T2_END / FPS, (F_T2_END + 16) / FPS)
    typography.draw_two_tone_headline(
        c, "Two ways to power", "word-level timing.", tokens.WIDTH / 2.0, 140.0 + 12.0 * (1.0 - p_in), 70.0,
        tokens.argb(tokens.INK, p_in), tokens.argb(tokens.BRAND_GREEN, p_in), tokens.FONT_BOLD, tracking=-0.036,
    )
    typography.draw_text(
        c, "Bring enhanced .elrc files free — or sync your own local audio with pay-per-use credits.",
        tokens.WIDTH / 2.0, 214.0, 23.0, tokens.argb(tokens.MUTED, 0.94 * p_in), tokens.FONT_REGULAR, align=0.5, center_y=True,
    )

    cw, ch, gap = 752.0, 646.0, 44.0
    xl = (tokens.WIDTH - (2 * cw + gap)) / 2.0
    xr = xl + cw + gap
    cy = 276.0

    is_locked = frame >= F_AUDIO_SYNC_LOCK
    p_l = st.arrive(t, F_T2_END / FPS, (F_T2_END + 18) / FPS)
    p_r = st.arrive(t, (F_T2_END + 8) / FPS, (F_T2_END + 26) / FPS)

    # Left Card: .elrc Local Files (Instant · Free)
    c.save()
    c.translate(0, 18.0 * (1.0 - p_l))
    cinema.draw_glass_card(c, xl, cy, cw, ch, radius=40.0, dark=True, shadow_strength=1.18, emerald_rim=0.45)
    r_free = surfaces.draw_pill(
        c, xl + 42, cy + 40, "INSTANT  ·  FREE   ",
        bg_color=tokens.argb("#0E3C2D", 0.96), text_color=tokens.argb("#6EE7B7", 1.0),
        border_color=tokens.argb("#34D399", 0.72), size=15.0, height=36.0, pad_x=18.0,
    )
    cinema.draw_checkmark(c, r_free[2] - 18, cy + 58, 11.5, tokens.argb("#34D399", 1.0), stroke=2.5)
    typography.draw_text(c, ".elrc Local Files", xl + 42, cy + 128, 44.0, tokens.argb("#FFFFFF", 1.0), tokens.FONT_BOLD, tracking=-0.028, center_y=True)
    typography.draw_text(c, "Drop enhanced .elrc files from your device for", xl + 42, cy + 184, 21.0, tokens.argb("#A9C4B9", 0.94), tokens.FONT_REGULAR, center_y=True)
    typography.draw_text(c, "instant 60fps word-by-word karaoke highlighting.", xl + 42, cy + 214, 21.0, tokens.argb("#A9C4B9", 0.94), tokens.FONT_REGULAR, center_y=True)

    # Code-like .elrc preview box
    bx, by, bw, bh = xl + 42, cy + 266, cw - 84, 232.0
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bx, by, bw, bh), 24.0, 24.0), sk.Paint(AntiAlias=True, Color=tokens.argb("#0A1512", 0.95)))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bx, by, bw, bh), 24.0, 24.0), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.3, Color=tokens.argb("#34D399", 0.35)))
    typography.draw_text(c, "small_hours.elrc", bx + 26, by + 40, 17.0, tokens.argb("#6EE7B7", 0.92), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(c, "[00:12.40] <00:12.40>The <00:12.68>city", bx + 26, by + 98, 21.0, tokens.argb("#E6FFF3", 0.95), tokens.FONT_SEMIBOLD, center_y=True, tnum=True)
    typography.draw_text(c, "<00:13.02>settles <00:13.45>into <00:13.80>blue", bx + 26, by + 136, 21.0, tokens.argb("#86EFAC", 0.88), tokens.FONT_SEMIBOLD, center_y=True, tnum=True)
    typography.draw_text(c, "Parsed locally  ·  Works offline immediately", bx + 26, by + 194, 16.5, tokens.argb("#8DA89E", 0.90), tokens.FONT_REGULAR, center_y=True)

    surfaces.draw_pill(
        c, xl + 42, cy + 542, "100% Free  ·  On-device .elrc support",
        bg_color=tokens.argb("#112F25", 0.96), text_color=tokens.argb("#A7F3D0", 1.0),
        border_color=tokens.argb("#34D399", 0.55), size=17.5, height=44.0, pad_x=20.0, dot_color=tokens.argb("#34D399", 1.0),
    )
    c.restore()

    # Right Card: Karaoke Studio Audio Sync (Your Own Local Audio · Pay-Per-Use Credits · No Subscription!)
    c.save()
    c.translate(0, 18.0 * (1.0 - p_r))
    cinema.draw_glass_card(c, xr, cy, cw, ch, radius=40.0, dark=True, shadow_strength=1.18, emerald_rim=0.86 if is_locked else 0.28)
    surfaces.draw_pill(
        c, xr + 42, cy + 40, "LOCAL AUDIO ALIGNMENT  ·  NO SUBSCRIPTION",
        bg_color=tokens.argb("#132842", 0.96), text_color=tokens.argb("#93C5FD", 1.0),
        border_color=tokens.argb("#60A5FA", 0.65), size=14.5, height=36.0, pad_x=18.0, dot_color=tokens.argb("#60A5FA", 1.0),
    )
    typography.draw_text(c, "Karaoke Studio Sync", xr + 42, cy + 128, 44.0, tokens.argb("#FFFFFF", 1.0), tokens.FONT_BOLD, tracking=-0.028, center_y=True)
    typography.draw_text(c, "Align your own local audio file + lyrics into", xr + 42, cy + 184, 21.0, tokens.argb("#B6C8DF", 0.94), tokens.FONT_REGULAR, center_y=True)
    typography.draw_text(c, "millisecond-exact word timestamps.", xr + 42, cy + 214, 21.0, tokens.argb("#B6C8DF", 0.94), tokens.FONT_REGULAR, center_y=True)

    # Waveform word-alignment visual box
    rx_b, ry_b = xr + 42, cy + 266
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx_b, ry_b, bw, bh), 24.0, 24.0), sk.Paint(AntiAlias=True, Color=tokens.argb("#0B1420", 0.95)))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx_b, ry_b, bw, bh), 24.0, 24.0), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.3, Color=tokens.argb("#34D399" if is_locked else "#60A5FA", 0.45)))
    typography.draw_text(c, "small_hours.flac  ->  Word-level Karaoke", rx_b + 26, ry_b + 40, 17.0, tokens.argb("#93C5FD" if not is_locked else "#6EE7B7", 0.95), tokens.FONT_BOLD, center_y=True)

    # Animated waveform bars + locked word pills
    n_b = 34
    step_b = (bw - 52) / n_b
    for bi in range(n_b):
        amp = 10.0 + 22.0 * abs(math.sin(bi * 0.55 + t * 5.2))
        col_b = "#34D399" if is_locked else "#60A5FA"
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx_b + 26 + bi * step_b, ry_b + 114 - amp, 6.0, amp * 2.0), 3.0, 3.0), sk.Paint(AntiAlias=True, Color=tokens.argb(col_b, 0.82)))

    wx = rx_b + 26
    for w_lbl in ("The", "city", "settles", "into", "blue"):
        w_adv, _ = typography.measure_text(w_lbl, 16.0, tokens.FONT_BOLD)
        w_p = w_adv + 28.0
        surfaces.draw_pill(
            c, wx, ry_b + 174, w_lbl,
            bg_color=tokens.argb("#0E3D2E" if is_locked else "#17273C", 0.96),
            text_color=tokens.argb("#A7F3D0" if is_locked else "#BFDBFE", 1.0),
            border_color=tokens.argb("#34D399" if is_locked else "#60A5FA", 0.72),
            size=16.0, height=34.0, pad_x=14.0,
        )
        wx += w_p + 10.0

    # Honest pay-per-use credits pill (ZERO subscription / ZERO PRO!)
    surfaces.draw_pill(
        c, xr + 42, cy + 542, "2 Free Starter Credits  ·  Pay-Per-Use  ·  No Subscription",
        bg_color=tokens.argb("#112942", 0.96), text_color=tokens.argb("#DBEAFE", 1.0),
        border_color=tokens.argb("#60A5FA", 0.65), size=16.5, height=44.0, pad_x=18.0, dot_color=tokens.argb("#34D399", 1.0),
    )
    c.restore()

    rgb = surface.to_rgb()
    if F_AUDIO_SYNC_LOCK <= frame <= F_AUDIO_SYNC_LOCK + 22:
        u = (frame - F_AUDIO_SYNC_LOCK) / 22.0
        rgb = transitions.emerald_contact_spill(rgb, (round(xr), round(cy), round(xr + cw), round(cy + ch)), math.sin(math.pi * u) * 0.85, radius=36.0, corner_radius=40.0)
    return rgb


# ── Act 4A (f691..883): Dynamic Concert Lighting Karaoke Stage (Bar 7 Drop!) ──
def _render_act4a_concert_stage(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    stage_t = max(0.0, t - F_BAR7_DROP / FPS)
    pal_shift = st.travel(t, (F_BAR7_DROP + 30) / FPS, (F_LANDSCAPE - 4) / FPS, power=1.25) if frame >= F_BAR7_DROP + 30 else 0.0
    return cinema.draw_v4_karaoke_stage(
        surface, t, stage_t, frame,
        lines=CONCERT_LINES,
        track_title="Small Hours",
        artist="Floating Lyrics  ·  Concert Stage",
        stage_duration=6.7,
        palette_shift=pal_shift,
        flat_line_mode=False,
        compare_pill_alpha=0.0,
        show_beat_dots=False,
        punch_zoom=1.03,
    )


# ── Act 4B (f884..1086): Seamless Physical Shrink-Into-Titanium-Bezel Landscape Standby Phone! ──
def _render_act4b_landscape(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    stage_t = max(0.0, t - F_BAR7_DROP / FPS)
    pull_p = st.arrive(t, F_LANDSCAPE / FPS, (F_LANDSCAPE + 38) / FPS)
    text_p = st.arrive(t, (F_LANDSCAPE + 12) / FPS, (F_LANDSCAPE + 36) / FPS)
    return cinema.draw_landscape_android_phone_stage(
        surface, t, stage_t, frame, lines=CONCERT_LINES, pull_p=pull_p, text_p=text_p,
    )


# ── Act 5 (f1094..1278): Sculptural Brand End Mark (2.07s stationary music-only hold!) ──
def _render_act5_finale(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    global _SETTLED_FINALE_RGB
    if frame >= F_SETTLED and _SETTLED_FINALE_RGB is not None:
        return _SETTLED_FINALE_RGB
    rgb = cinema.draw_sculptural_finale(
        surface, t, t_land=F_FINALE_LAND / FPS, t_settled=F_SETTLED / FPS,
        tagline="Every word. Right on the beat.",
    )
    if frame >= F_SETTLED:
        _SETTLED_FINALE_RGB = rgb.copy()
    return rgb


def scene(t: float, frame: int) -> np.ndarray:
    if frame < F_T1_START:
        return _render_act1_stage_wake(_SURF_A, t, frame)
    if frame < F_T1_END:
        p = st.travel(t, F_T1_START / FPS, F_T1_END / FPS, power=2.0)
        return fx.split(_render_act1_stage_wake(_SURF_A, t, frame), _render_act2_aha_contrast(_SURF_B, t, frame), p, axis="x", pivot=0.5, bend=0.28, roll=0.30)
    if frame < F_T2_START:
        return _render_act2_aha_contrast(_SURF_A, t, frame)
    if frame < F_T2_END:
        p = st.travel(t, F_T2_START / FPS, F_T2_END / FPS, power=1.9)
        return fx.bands(_render_act2_aha_contrast(_SURF_A, t, frame), _render_act3_two_paths(_SURF_B, t, frame), p, cuts=[260, 540, 820], order=[0.0, 0.24, 0.12, 0.36], lag=0.30, blur=30, direction=1, axis="x")
    if frame < F_T3_START:
        return _render_act3_two_paths(_SURF_A, t, frame)
    if frame < F_T3_END:
        p = st.travel(t, F_T3_START / FPS, F_T3_END / FPS, power=2.1)
        front = cinema.build_stage_eruption_front()
        cover, rim = front.at(p, softness=0.030, width=0.042)
        out = fx.matte(_render_act3_two_paths(_SURF_A, t, frame), _render_act4a_concert_stage(_SURF_B, t, frame), cover)
        out = fx.spill(out, rim, tokens.rgb("#4ADE80"), radius=38.0, gain=0.82)
        if F_BAR7_DROP - 1 <= frame <= F_BAR7_DROP + 7:
            out = transitions.chromatic_edge_split(out, shift_px=6)
        return out
    if frame < F_LANDSCAPE:
        return _render_act4a_concert_stage(_SURF_A, t, frame)
    if frame < F_T4_START:
        return _render_act4b_landscape(_SURF_A, t, frame)
    if frame < F_T4_END:
        p = st.travel(t, F_T4_START / FPS, F_T4_END / FPS, power=2.0)
        return transitions.converging_shutter_slam(_render_act4b_landscape(_SURF_A, t, frame), _render_act5_finale(_SURF_B, t, frame), p)
    return _render_act5_finale(_SURF_A, t, frame)


def build_audio_plan(work_dir: Path):
    # Single seamless bar-locked splice on 125.0 BPM ElevenLabs Music v2.5:
    #   f0   (0.00s, Bar 1) -> source 0.0089s (warm melodic house pulse waking on beat 1)
    #   f691 (11.52s, Bar 7) -> source 23.0489s (soaring euphoric chorus -> silky resolving chord decay 19.2..21.3s!)
    raw_bed = st.music_cut(
        str(BGM_PATH),
        [(0, 0.0089), (F_BAR7_DROP, 23.0489)],
        seconds=SECONDS,
        fps=FPS,
        overlap=0.025,
    )
    bed = pro_audio.apply_breath_drops(
        raw_bed, FPS,
        drops=[
            (F_T2_START, F_T2_START + 5, 0.25),
            (F_T3_START, F_BAR7_DROP, 0.22),  # 100ms breath dip into Bar 7 Concert Drop!
        ],
    )
    clips = pro_audio.prepare_elevenlabs_sfx(ELEVENLABS_SFX_DIR, work_dir / "elevenlabs_sfx")
    c_path = lambda k: str(clips[k][0])
    c_hit = lambda k: clips[k][1]
    c_dur = lambda k: clips[k][2]

    # 16 restrained bespoke ElevenLabs studio cues (0.75/s; ZERO SFX after f920 -> 100% music-only End Mark!)
    cues = [
        st.Cue(c_path("tap_soft"), 12, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -13.2, "Interlude dot 1 wakes (el-tap-soft)", pan=-0.20),
        st.Cue(c_path("tap_soft"), 26, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -13.2, "Interlude dot 2 wakes (el-tap-soft)", pan=0.0),
        st.Cue(c_path("tap_soft"), 40, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.6, "Interlude dot 3 into first sweep (el-tap-soft)", pan=0.20),
        st.Cue(c_path("whoosh_fast"), F_T1_START + 5, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -10.0, "fx.split into Standard vs Karaoke contrast (el-whoosh-fast)", pan=0.0),
        st.Cue(c_path("shutter_snap"), F_AHA_FLIP, c_hit("shutter_snap"), 0.0, c_dur("shutter_snap"), -9.6, "1.14x punch into Word-by-word Karaoke Aha! (el-shutter-snap)", pan=0.0),
        st.Cue(c_path("tap_soft"), F_AHA_FLIP + 48, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -13.0, "Syllable glow pulse accent (el-tap-soft)", pan=0.14),
        st.Cue(c_path("whoosh_fast"), F_T2_START + 5, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.6, "fx.bands onto warm paper Two Paths (el-whoosh-fast)", pan=0.0),
        st.Cue(c_path("tap_soft"), F_T2_END + 14, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.2, ".elrc Instant Free card settles (el-tap-soft)", pan=-0.24),
        st.Cue(c_path("sync_lock"), F_AUDIO_SYNC_LOCK, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -9.2, "Karaoke Studio Audio Sync waveform word-lock (el-sync-lock)", pan=0.24),
        st.Cue(c_path("tap_soft"), F_AUDIO_SYNC_LOCK + 34, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.6, "Pay-per-use starter credits badge settles (el-tap-soft)", pan=0.24),
        st.Cue(c_path("drop_impact"), F_BAR7_DROP, c_hit("drop_impact"), 0.0, c_dur("drop_impact"), -8.6, "Bar 7 cellular fx.Front Karaoke Concert Drop! (el-drop-impact)", pan=0.0),
        st.Cue(c_path("tap_soft"), F_BAR7_DROP + 115, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.8, "Bar 8 indigo/violet/amber concert palette shift (el-tap-soft)", pan=0.0),
        st.Cue(c_path("whoosh_short"), F_LANDSCAPE + 4, c_hit("whoosh_short"), 0.0, c_dur("whoosh_short"), -10.2, "Seamless shrink-into-bezel Landscape Standby dolly-out (el-whoosh-short)", pan=0.0),
        st.Cue(c_path("shutter_snap"), F_LANDSCAPE + 36, c_hit("shutter_snap"), 0.0, c_dur("shutter_snap"), -10.4, "Horizontal titanium bezel settles on desk (el-shutter-snap)", pan=0.0),
        # Final 6.0s (including entire 3.07s End Mark + 2.07s hold): 100% MUSIC ONLY!
    ]
    ducks = [
        (F_T1_START + 5, 0.03, 0.10, 2.0),
        (F_AHA_FLIP, 0.03, 0.10, 2.2),
        (F_T2_START + 5, 0.03, 0.11, 2.4),
        (F_AUDIO_SYNC_LOCK, 0.03, 0.10, 2.2),
        (F_BAR7_DROP, 0.03, 0.12, 3.0),
        (F_LANDSCAPE + 4, 0.03, 0.10, 2.0),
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
    cv2.putText(sheet, f"Floating Lyrics 04-lyric-stage-karaoke | 125.0 BPM ElevenLabs BGM+SFX | 1920x1080@60 | {SECONDS:.2f}s", (pad + 4, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (235, 245, 240), 2, cv2.LINE_AA)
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
    parser = argparse.ArgumentParser(description="Build Floating Lyrics 04-lyric-stage-karaoke (V8 Cinema)")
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

    cuts = sorted(set([F_T1_START, F_T1_END, F_AHA_FLIP, F_T2_START, F_T2_END, F_T3_START, F_T3_END, F_LANDSCAPE, F_T4_START, F_T4_END]))
    pic_mp4 = work_dir / "picture.mp4"
    if not args.audio_only:
        if pic_mp4.exists():
            pic_mp4.unlink()
        print(f"Rendering 04-lyric-stage-karaoke ({TOTAL_FRAMES} frames @ 1920x1080 60fps Rec.709)...")
        st.render(scene, str(pic_mp4), SECONDS, fps=FPS, cuts=cuts, samples=1, crf=16, threads=4)

    final_mp4 = out_dir / "floating-lyrics-karaoke-stage-1080p60.mp4"
    if final_mp4.exists():
        final_mp4.unlink()
    bed, cues, ducks = build_audio_plan(work_dir)
    st.finish(str(pic_mp4), str(final_mp4), SECONDS, FPS, bed=bed, cues=cues, ducks=ducks, fade=0.30, lufs=-14.3, log=str(work_dir / "cues.json"))
    matches = st.sync_cues(str(final_mp4), cues, fps=FPS)
    (work_dir / "matches.json").write_text(json.dumps(matches, indent=2), encoding="utf-8")
    save_stills(out_dir)
    save_contact_sheet(final_mp4, out_dir / "contact-sheet.png")
    print(f"04-lyric-stage-karaoke complete: {final_mp4}")


if __name__ == "__main__":
    main()
