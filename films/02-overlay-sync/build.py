"""Floating Lyrics — Film 02: Floating Overlay & Instant Sync (02-overlay-sync)
1920x1080 @ 60fps progressive Rec.709 H.264 MP4 + 48kHz stereo AAC | 22.90s | 126.05 BPM.

V8 Cinema + Match-Cut Arc (ElevenLabs Music v2.5 + Shared Bespoke ElevenLabs SFX v3 Pack):
  - Hook (0.00-2.87s): Raw noisy title 'Midnight Drive (Official MV) [4K Remaster]' strips
    junk tokens in-place via kinetic.SharedText into clean 'Midnight Drive' + live lyric snap.
  - Over Any App + Multi-Player Freedom (2.87-8.57s): fx.split + 2.5D phone swing into Chat,
    1.16x macro punch-in onto Maps turn-banner dodge, fx.bands Left->Right slam on Article
    with live Spotify -> YouTube Music -> Local FLAC switching.
  - Macro Timing Nudge (8.57-12.90s): 83ms breath dip + vertical whip polarity slam onto warm
    paper; scrolling 126 BPM beat-grid snaps -0.6s early -> ON BEAT with emerald shockwave.
  - Quick Lyric Switcher + Media App Filter (12.90-19.88s): 3-card Lyric Switcher snap
    (Live Mix -> Acoustic -> Studio Master ✓) flowing into authentic Media App Filter toggles
    (Spotify ✓, YouTube Music ✓, Apple Music ✓, Podcasts ✕).
  - Sculptural End Mark (20.00-22.90s): Converging shutter slam -> optically centered mark +
    1.95s completely stationary, 100% music-only resolving chord hold.

Usage:
    python films/02-overlay-sync/build.py --stills-only
    python films/02-overlay-sync/build.py
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from functools import lru_cache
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
import kinetic  # noqa: E402
import lettering  # noqa: E402
import stage as st  # noqa: E402

# ── Exact Beat Grid: ElevenLabs Music v2.5 (126.05 BPM, b0=0.0121s, unbroken 22.90s) ──
BPM = 126.05
BEAT_ZERO_S = 0.0121
SECONDS = 22.90
FPS = tokens.FPS
TOTAL_FRAMES = round(SECONDS * FPS)  # 1374 frames

BGM_PATH = FILM_DIR / "audio" / "downloads" / "02-overlay-sync-126bpm.mp3"
ELEVENLABS_SFX_DIR = FILMS_ROOT / "shared" / "audio" / "elevenlabs-sfx"

# Key beat-locked frame anchors (1 beat = 28.56f, 1 bar = 114.24f)
F_STRIP_START = 54      # 0.90s (Beat 2): kinetic.SharedText noise strip!
F_STRIP_END = 90        # 1.50s: clean 'Midnight Drive' locked + live lyric snaps
F_T1_START = 172        # 2.87s (Beat 6): fx.split + 2.5D phone swing
F_T1_END = 196
F_MAPS = 272            # 4.53s (Beat 9.5): 1.16x macro Maps punch-in
F_T2_START = 372        # 6.20s (Beat 13): fx.bands Left -> Right slam
F_T2_END = 382
F_YT_FLIP = 428         # 7.13s (Beat 15): Spotify -> YouTube Music
F_FLAC_FLIP = 472       # 7.87s (Beat 16.5): YouTube Music -> Local FLAC
F_T3_START = 514        # 8.57s (Beat 18): 83ms breath dip + vertical whip slam
F_T3_HIT = 519
F_T3_END = 526
F_SYNC_SNAP = 629       # 10.48s (Beat 22): +0.6s emerald shockwave lock!
F_T4_START = 774        # 12.90s (Beat 27): 83ms breath dip + fx.bands into Lyric Switcher
F_T4_HIT = 779
F_T4_END = 786
F_SW_ACOUSTIC = 832     # 13.87s (Beat 29): Live Mix -> Acoustic
F_SW_STUDIO = 884       # 14.73s (Beat 31): Acoustic -> Studio Master ✓
F_T5_START = 944        # 15.73s (Beat 33): elastic bands into Media App Filter
F_T5_END = 954
F_PODCAST_OFF = 1022    # 17.03s (Beat 35.75): Podcasts toggle flips OFF ✕!
F_T6_START = 1193       # 19.88s: converging shutter slam dead-on Beat 42!
F_FINALE_LAND = 1200    # 20.00s (Beat 42): End Mark punches out
F_T6_END = 1208
F_SETTLED = 1257        # 20.95s -> 1.95s completely stationary, 100% music-only hold!

HERO_STILLS = [
    ("01-dirty-title-strip", 124),
    ("02-maps-macro-dodge", 326),
    ("03-multi-player-flac", 492),
    ("04-one-tap-waveform-lock", 688),
    ("05-switcher-and-app-filter", 1076),
    ("06-end-mark", 1330),
]

_SURF_A = surfaces.make_surface()
_SURF_B = surfaces.make_surface()
_SETTLED_FINALE_RGB: np.ndarray | None = None


@lru_cache(maxsize=1)
def _build_shared_title() -> kinetic.SharedText:
    """Exact kinetic.SharedText morph stripping '(Official MV) [4K Remaster]' off 'Midnight Drive'."""
    old = lettering.shape(
        tokens.FONT_BOLD, "Midnight Drive (Official MV) [4K Remaster]", tracking=-0.025
    ).place(54.0, tokens.WIDTH / 2.0, 418.0, align=0.5, center_ink=True)
    new = lettering.shape(
        tokens.FONT_BOLD, "Midnight Drive", tracking=-0.036
    ).place(112.0, tokens.WIDTH / 2.0, 396.0, align=0.5, center_ink=True)
    return kinetic.SharedText(old, new, "Midnight Drive")


def build_edit_manifest() -> list[dict]:
    return [
        {
            "frame": 0, "kind": "action",
            "label": "Messy raw title 'Midnight Drive (Official MV) [4K Remaster]' strips noise tokens in-place via kinetic.SharedText into clean 'Midnight Drive' + instant synced lyric",
            "line": "Any player. Clean match.", "role": "promise",
            "feature": "Clean Metadata Matching", "motion": "snap",
            "carry": "kinetic.SharedText stripping junk tokens into clean emerald match",
            "readable": 14, "read_until": F_T1_START - 2, "sample": 124,
        },
        {
            "frame": F_T1_START, "kind": "product",
            "label": "fx.split + 2.5D perspective swing reveals sculptural Android phone in live Chat with slim translucent lyric strip",
            "line": "On your phone. Over any app.", "role": "proof",
            "feature": "Mobile Floating Overlay", "motion": "swing",
            "carry": "slim dark-glass lyric strip floating above live Chat",
            "readable": F_T1_START + 18, "read_until": F_MAPS + 4, "sample": 228,
        },
        {
            "frame": F_MAPS, "kind": "action",
            "label": "Macro 1.16x punch-in onto Maps turn-by-turn navigation while touch-ripple glides lyric strip below turn banner",
            "line": "Never in your way.", "role": "proof",
            "feature": "Minimal-Disruption Overlay", "motion": "punch",
            "carry": "lyric strip gliding clear of Maps banner",
            "readable": F_MAPS + 14, "read_until": F_T2_START - 2, "sample": 326,
        },
        {
            "frame": F_T2_START, "kind": "action",
            "label": "Staggered fx.bands shifts phone Left -> Right on scrolling Article cycling Spotify -> YouTube Music -> Local FLAC",
            "line": "Switch players. Stay in sync.", "role": "proof",
            "feature": "Universal Multi-Player Continuity", "motion": "bands",
            "carry": "live player chip switching Spotify -> YT Music -> Local FLAC",
            "readable": F_T2_END, "read_until": F_T3_START - 2, "sample": 492,
        },
        {
            "frame": F_T3_START, "kind": "action",
            "label": "83ms breath dip + vertical whip slam onto bright paper: '-0.6s early' snaps to ON BEAT via +0.6s emerald shockwave",
            "line": "Off-beat lyrics? Locked in one tap.", "role": "proof",
            "feature": "One-Tap Timing Nudge", "motion": "whip",
            "carry": "live 126 BPM scrolling waveform snapping onto playhead",
            "readable": F_T3_END + 2, "read_until": F_T4_START - 2, "sample": 688,
        },
        {
            "frame": F_T4_START, "kind": "action",
            "label": "Kinetic 3-card Lyric Switcher snaps Live Mix -> Acoustic -> Studio Master ✓ on beat",
            "line": "Pick the exact version.", "role": "proof",
            "feature": "Quick Lyric Switcher", "motion": "eject",
            "carry": "three dark-glass version cards locking onto Studio Master",
            "readable": F_T4_END + 4, "read_until": F_T5_START - 2, "sample": 910,
        },
        {
            "frame": F_T5_START, "kind": "result",
            "label": "Authentic Media App Filter enables Spotify, YouTube Music & Apple Music while disabling Podcasts & Audiobooks",
            "line": "Choose which apps trigger lyrics.", "role": "proof",
            "feature": "Media App Filter", "motion": "bands",
            "carry": "whitelist/blacklist switches muting Podcasts cleanly",
            "readable": F_T5_END + 6, "read_until": F_T6_START - 2, "sample": 1076,
        },
        {
            "frame": F_T6_START, "kind": "brand",
            "label": "Converging shutter slam reveals sculptural Floating Lyrics End Mark with 1.95s 100% music-only stationary hold",
            "line": "Any player. Any app. Always on beat.", "role": "lockup",
            "motion": "slam", "carry": "converging shutters landing on optically centered mark",
            "readable": F_T6_END + 18, "read_until": TOTAL_FRAMES, "sample": 1330,
        },
    ]


# ── Act 1 (f0..171): Dirty Metadata Strip Hook via kinetic.SharedText ──
def _render_act1_metadata_strip(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    orbs = [
        (960.0 + 140.0 * math.sin(t * 2.1), 420.0, 820.0, "#105844" if frame >= F_STRIP_START else "#473114", 0.56),
        (520.0, 260.0, 560.0, "#1A325C", 0.38),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    p_strip = st.travel(t, F_STRIP_START / FPS, F_STRIP_END / FPS, power=2.2) if frame >= F_STRIP_START else 0.0
    is_clean = p_strip >= 0.85

    # Top editorial hook
    h_in = st.arrive(t, 0.0, 0.20)
    typography.draw_two_tone_headline(
        c, "Any player.", "Clean match.", tokens.WIDTH / 2.0, 184.0 + 10.0 * (1.0 - h_in), 76.0,
        tokens.argb("#FFFFFF", h_in), tokens.argb("#6EE7B7", h_in),
        tokens.FONT_BOLD, tracking=-0.036,
    )

    # Status pill directly above kinetic.SharedText line
    if is_clean:
        st_lbl = "CLEAN MATCH  ·  SYNCED   "
        adv, _ = typography.measure_text(st_lbl, 16.5, tokens.FONT_BOLD)
        pw = adv + 46.0
        pr = surfaces.draw_pill(
            c, (tokens.WIDTH - pw) / 2.0, 274.0, st_lbl,
            bg_color=tokens.argb("#0E3C2D", 0.96), text_color=tokens.argb("#6EE7B7", 1.0),
            border_color=tokens.argb("#34D399", 0.78), size=16.5, height=40.0, pad_x=20.0,
        )
        cinema.draw_checkmark(c, pr[2] - 20.0, 294.0, 12.5, tokens.argb("#34D399", 1.0), stroke=2.6)
    else:
        st_lbl = "RAW MEDIA TITLE  ·  NOISE TOKENS DETECTED"
        adv, _ = typography.measure_text(st_lbl, 16.0, tokens.FONT_BOLD)
        pw = adv + 54.0
        surfaces.draw_pill(
            c, (tokens.WIDTH - pw) / 2.0, 274.0, st_lbl,
            bg_color=tokens.argb("#44280D", 0.94), text_color=tokens.argb("#FCD34D", 1.0),
            border_color=tokens.argb("#F59E0B", 0.72), size=16.0, height=40.0, pad_x=18.0,
            dot_color=tokens.argb("#F59E0B", 1.0),
        )

    # Real kinetic.SharedText wipe!
    st_obj = _build_shared_title()
    junk_paint = sk.Paint(AntiAlias=True, Color=tokens.argb("#FBBF24", 0.84))
    keep_paint = sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF", 1.0))
    st_obj.draw(c, p_strip, junk_paint, accent=keep_paint)

    # Live synced floating lyric bar snapping in right after clean match!
    if frame >= F_STRIP_END - 8:
        lp = st.arrive(t, (F_STRIP_END - 8) / FPS, (F_STRIP_END + 14) / FPS)
        cw, ch = 1040.0, 198.0
        cx = (tokens.WIDTH - cw) / 2.0
        cy = 556.0 + 28.0 * (1.0 - lp)
        c.save()
        c.translate(tokens.WIDTH / 2.0, cy + ch / 2.0)
        sc = 0.94 + 0.06 * lp
        c.scale(sc, sc)
        c.translate(-tokens.WIDTH / 2.0, -(cy + ch / 2.0))
        cinema.draw_glass_card(c, cx, cy, cw, ch, radius=32.0, dark=True, shadow_strength=1.1, emerald_rim=0.52 * lp)
        surfaces.draw_pill(
            c, cx + 32, cy + 26, "Live Lyric Match  ·  0.0s",
            bg_color=tokens.argb("#0E3C2D", 0.95 * lp), text_color=tokens.argb("#6EE7B7", lp),
            border_color=tokens.argb("#34D399", 0.65 * lp), size=15.0, height=34.0, pad_x=16.0,
            dot_color=tokens.argb("#34D399", lp),
        )
        typography.draw_text(
            c, "Headlights flicker down the avenue", cx + 36, cy + 104, 42.0,
            tokens.argb("#E6FFF3", lp), tokens.FONT_BOLD, tracking=-0.025, center_y=True,
        )
        typography.draw_text(
            c, "Every quiet mile brings us closer home", cx + 36, cy + 154, 24.0,
            tokens.argb("#9CB5AA", 0.72 * lp), tokens.FONT_SEMIBOLD, center_y=True,
        )
        c.restore()

    rgb = surface.to_rgb()
    if F_STRIP_END - 4 <= frame <= F_STRIP_END + 22:
        u = (frame - (F_STRIP_END - 4)) / 26.0
        rgb = transitions.emerald_contact_spill(rgb, (480, 340, 1440, 460), math.sin(math.pi * u) * 0.92, radius=42.0, corner_radius=24.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 2A (f172..371): Phone LEFT Chat -> Macro 1.16x Maps Dodge ──
def _render_act2a_chat_maps(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    f0 = F_T1_START
    fm = F_MAPS
    local_t = max(0.0, t - f0 / FPS)
    is_maps = frame >= fm
    orbs = [
        (640.0 + 48.0 * math.sin(local_t * 0.9), 480.0, 780.0, "#0E4C68" if is_maps else "#105242", 0.56),
        (1460.0, 280.0, 620.0, "#152647", 0.36),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    if frame < fm:
        app_from, app_to, swipe_p, app_lt = 0, 0, 0.0, max(0.0, t - (f0 + 18) / FPS)
    elif frame < fm + 16:
        app_from, app_to, swipe_p, app_lt = 0, 1, st.travel(t, fm / FPS, (fm + 16) / FPS, power=2.3), 0.0
    else:
        app_from, app_to, swipe_p, app_lt = 1, 1, 0.0, max(0.0, t - (fm + 16) / FPS)

    ov_in = st.arrive(t, (f0 + 10) / FPS, (f0 + 28) / FPS)
    if frame < fm + 20:
        ov_y, drag_touch_p = 108.0 - 20.0 * (1.0 - ov_in), 0.0
    elif frame < fm + 50:
        dp = st.travel(t, (fm + 22) / FPS, (fm + 46) / FPS, power=2.1)
        ov_y = st.mix(108.0, 186.0, dp)
        drag_touch_p = math.sin(math.pi * st.phase(t, (fm + 20) / FPS, (fm + 50) / FPS))
    else:
        ov_y, drag_touch_p = 186.0, 0.0

    lines_seq = [
        "Headlights flicker down the avenue",
        "Every quiet mile brings us closer home",
        "Keep the rhythm steady through the rain",
    ]
    l_idx = 0 if frame < fm - 18 else (1 if frame < fm + 38 else 2)
    strip_rect = cinema.draw_sculptural_android_phone(
        c, 668.0, 540.0, w=424.0, h=906.0,
        app_from=app_from, app_to=app_to, swipe_p=swipe_p, app_local_t=app_lt,
        overlay_y_rel=ov_y, overlay_alpha=ov_in, overlay_source=("Spotify", "#1DB954"),
        active_line=lines_seq[l_idx], next_line=lines_seq[min(2, l_idx + 1)],
        line_slide_dy=0.0, drag_touch_p=drag_touch_p, t=t,
    )

    tx = 1044.0
    if f0 + 14 <= frame < fm + 10:
        p1 = st.arrive(t, (f0 + 14) / FPS, (f0 + 30) / FPS)
        p2 = st.arrive(t, (f0 + 24) / FPS, (f0 + 40) / FPS)
        ex = 1.0 - st.travel(t, (fm - 4) / FPS, (fm + 10) / FPS)
        a1, a2 = p1 * ex, p2 * ex
        if a1 > 0.01:
            typography.draw_text(c, "On your phone.", tx, 454.0 + 18.0 * (1.0 - p1), 76.0, tokens.argb("#FFFFFF", a1), tokens.FONT_BOLD, tracking=-0.036, center_y=True)
        if a2 > 0.01:
            typography.draw_text(c, "Over any app.", tx, 542.0 + 18.0 * (1.0 - p2), 76.0, tokens.argb("#6EE7B7", a2), tokens.FONT_BOLD, tracking=-0.036, center_y=True)
            typography.draw_text(c, "Stay in Chat while synced lyrics float cleanly.", tx, 620.0, 23.5, tokens.argb("#9CB5AA", 0.92 * a2), tokens.FONT_REGULAR, center_y=True)
            surfaces.draw_pill(c, tx, 668.0, "Playing from Spotify", bg_color=tokens.argb("#11261E", 0.92 * a2), text_color=tokens.argb("#A7F3D0", a2), border_color=tokens.argb("#1DB954", 0.55 * a2), size=17.0, height=42.0, pad_x=20.0, dot_color=tokens.argb("#1DB954", a2))
    elif frame >= fm + 10:
        p1 = st.arrive(t, (fm + 10) / FPS, (fm + 24) / FPS)
        p2 = st.arrive(t, (fm + 20) / FPS, (fm + 34) / FPS)
        if p1 > 0.01:
            typography.draw_text(c, "Never in", tx, 388.0 + 18.0 * (1.0 - p1), 72.0, tokens.argb("#FFFFFF", p1), tokens.FONT_BOLD, tracking=-0.036, center_y=True)
        if p2 > 0.01:
            typography.draw_text(c, "your way.", tx, 470.0 + 18.0 * (1.0 - p2), 72.0, tokens.argb("#6EE7B7", p2), tokens.FONT_BOLD, tracking=-0.036, center_y=True)
            typography.draw_text(c, "Glides smoothly below Maps turn banners.", tx, 542.0, 22.5, tokens.argb("#9CB5AA", 0.92 * p2), tokens.FONT_REGULAR, center_y=True)
            surfaces.draw_pill(c, tx, 590.0, "Zero obstruction on Maps", bg_color=tokens.argb("#0E2532", 0.92 * p2), text_color=tokens.argb("#BAE6FD", p2), border_color=tokens.argb("#38BDF8", 0.50 * p2), size=16.5, height=40.0, pad_x=18.0, dot_color=tokens.argb("#38BDF8", p2))

    rgb = surface.to_rgb()
    if fm + 44 <= frame <= fm + 64:
        u = (frame - (fm + 44)) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in strip_rect), math.sin(math.pi * u) * 0.78, radius=26.0, corner_radius=20.0)
    if frame >= fm:
        pz = st.arrive(t, fm / FPS, (fm + 22) / FPS)
        rgb = transitions.zoom_crop_plate(rgb, zoom=1.0 + 0.16 * pz, cx=860.0, cy=360.0)
        if fm <= frame <= fm + 12:
            rgb = transitions.directional_motion_blur(rgb, dx=22.0 * math.sin(math.pi * (frame - fm) / 12.0), dy=0.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 2B (f382..513): Phone RIGHT — Spotify -> YouTube Music -> Local FLAC! ──
def _render_act2b_multiplayer(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    local_t = max(0.0, t - F_T2_START / FPS)
    orbs = [
        (1260.0 + 40.0 * math.sin(local_t * 0.8), 520.0, 780.0, "#145A48", 0.56),
        (420.0, 320.0, 620.0, "#1E294E", 0.40),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    if frame >= F_FLAC_FLIP:
        ov_src = ("Local FLAC", "#2DD4BF")
        pl_lbl, pl_col, pl_bg, pl_fg = "Playing Local FLAC / MP3", "#2DD4BF", "#0F2F2E", "#CCFBF1"
        active_idx = 2
    elif frame >= F_YT_FLIP:
        ov_src = ("YouTube Music", "#FF2D46")
        pl_lbl, pl_col, pl_bg, pl_fg = "Switched to YouTube Music", "#FF2D46", "#2C1217", "#FECDD3"
        active_idx = 1
    else:
        ov_src = ("Spotify", "#1DB954")
        pl_lbl, pl_col, pl_bg, pl_fg = "Playing from Spotify", "#1DB954", "#11261E", "#A7F3D0"
        active_idx = 0

    strip_rect = cinema.draw_sculptural_android_phone(
        c, 1252.0, 540.0, w=424.0, h=906.0,
        app_from=2, app_to=2, swipe_p=0.0, app_local_t=local_t,
        overlay_y_rel=54.0, overlay_alpha=1.0, overlay_source=ov_src,
        active_line="Keep the rhythm steady through the rain",
        next_line="Midnight lights glow soft along the lane",
        line_slide_dy=0.0, drag_touch_p=0.0, t=t,
    )

    tx = 188.0
    p1 = st.arrive(t, (F_T2_START + 6) / FPS, (F_T2_START + 22) / FPS)
    p2 = st.arrive(t, (F_T2_START + 16) / FPS, (F_T2_START + 32) / FPS)
    typography.draw_text(c, "Switch players.", tx, 392.0 + 16.0 * (1.0 - p1), 74.0, tokens.argb("#FFFFFF", p1), tokens.FONT_BOLD, tracking=-0.036, center_y=True)
    typography.draw_text(c, "Stay in sync.", tx, 476.0 + 16.0 * (1.0 - p2), 74.0, tokens.argb("#6EE7B7", p2), tokens.FONT_BOLD, tracking=-0.036, center_y=True)
    typography.draw_text(c, "Streaming or local files — lyrics follow automatically.", tx, 554.0, 23.0, tokens.argb("#9CB5AA", 0.92 * p2), tokens.FONT_REGULAR, center_y=True)

    # 3-player switcher row proving live source continuity
    px = tx
    for idx, (lbl, col) in enumerate([("Spotify", "#1DB954"), ("YouTube Music", "#FF2D46"), ("Local FLAC", "#2DD4BF")]):
        sel = idx == active_idx
        rr = surfaces.draw_pill(
            c, px, 608.0, lbl,
            bg_color=tokens.argb(pl_bg if sel else "#141D1B", 0.95 * p2),
            text_color=tokens.argb(pl_fg if sel else "#8DA49B", p2),
            border_color=tokens.argb(col if sel else "#FFFFFF", (0.80 if sel else 0.14) * p2),
            size=16.5, height=42.0, pad_x=18.0,
            dot_color=tokens.argb(col, p2 if sel else 0.45 * p2),
        )
        px = rr[2] + 12.0

    surfaces.draw_pill(
        c, tx, 672.0, pl_lbl,
        bg_color=tokens.argb(pl_bg, 0.94 * p2), text_color=tokens.argb(pl_fg, p2),
        border_color=tokens.argb(pl_col, 0.68 * p2), size=17.5, height=44.0, pad_x=20.0,
        dot_color=tokens.argb(pl_col, p2),
    )

    rgb = surface.to_rgb()
    for fl_f, hex_c in ((F_YT_FLIP, "#FF4D6D"), (F_FLAC_FLIP, "#2DD4BF")):
        if fl_f <= frame <= fl_f + 18:
            u = (frame - fl_f) / 18.0
            rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in strip_rect), math.sin(math.pi * u) * 0.85, color_hex=hex_c, radius=26.0, corner_radius=20.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 3 (f526..773): Macro Timing Nudge (-0.6s early -> ON BEAT!) ──
def _render_act3_timing_nudge(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    cinema.fill_studio_paper(surface)
    c = surface.canvas

    snap_f = F_SYNC_SNAP
    is_locked = frame >= snap_f
    lock_p = st.arrive(t, snap_f / FPS, (snap_f + 12) / FPS) if is_locked else 0.0
    dolly_p = st.arrive(t, F_T3_HIT / FPS, (F_T3_HIT + 28) / FPS)
    sc = 1.04 - 0.04 * dolly_p

    h_in = st.arrive(t, (F_T3_HIT + 2) / FPS, (F_T3_HIT + 18) / FPS)
    if not is_locked:
        typography.draw_two_tone_headline(
            c, "Off-beat", "lyrics?", tokens.WIDTH / 2.0, 136.0 + 14.0 * (1.0 - h_in), 74.0,
            tokens.argb("#B45309", h_in), tokens.argb(tokens.INK, h_in), tokens.FONT_BOLD, tracking=-0.036,
        )
    else:
        hp = st.arrive(t, snap_f / FPS, (snap_f + 12) / FPS)
        typography.draw_two_tone_headline(
            c, "Locked in", "one tap.", tokens.WIDTH / 2.0, 136.0 + 12.0 * (1.0 - hp), 74.0,
            tokens.argb(tokens.INK, hp), tokens.argb(tokens.BRAND_GREEN, hp), tokens.FONT_BOLD, tracking=-0.036,
        )

    card_w, card_h = 1480.0, 660.0
    card_x = (tokens.WIDTH - card_w) / 2.0
    card_y = 228.0

    c.save()
    c.translate(tokens.WIDTH / 2.0, card_y + card_h / 2.0)
    c.scale(sc, sc)
    c.translate(-tokens.WIDTH / 2.0, -(card_y + card_h / 2.0))

    emerald_charge = math.sin(math.pi * (frame - snap_f) / 22.0) if snap_f <= frame <= snap_f + 22 else 0.0
    rrect = cinema.draw_glass_card(c, card_x, card_y, card_w, card_h, radius=44.0, dark=True, shadow_strength=1.18, emerald_rim=0.24 + 0.76 * emerald_charge)

    c.save()
    c.clipRRect(rrect, doAntiAlias=True)

    surfaces.draw_app_icon(c, card_x + 48, card_y + 34, 48, shadow=False)
    typography.draw_text(c, "Midnight Drive", card_x + 114, card_y + 49, 26.0, tokens.argb("#F2FAF6", 0.96), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(c, "Live Lyric Timing  ·  126 BPM", card_x + 114, card_y + 76, 16.0, tokens.argb("#91ABA0", 0.85), tokens.FONT_SEMIBOLD, center_y=True)

    if is_locked:
        st_lbl = "On beat   "
        st_adv, _ = typography.measure_text(st_lbl, 20.0, tokens.FONT_BOLD)
        st_r = surfaces.draw_pill(
            c, card_x + card_w - 48 - (st_adv + 52.0), card_y + 36, st_lbl,
            bg_color=tokens.argb("#0E3D2E", 0.98), text_color=tokens.argb("#6EE7B7", 1.0),
            border_color=tokens.argb("#34D399", 0.80), size=20.0, height=48.0, pad_x=24.0,
        )
        cinema.draw_checkmark(c, st_r[2] - 24.0, card_y + 60.0, 15.0, tokens.argb("#34D399", 1.0), stroke=3.0)
    else:
        st_lbl = "-0.6s early"
        st_adv, _ = typography.measure_text(st_lbl, 20.0, tokens.FONT_BOLD)
        surfaces.draw_pill(
            c, card_x + card_w - 48 - (st_adv + 64.0), card_y + 36, st_lbl,
            bg_color=tokens.argb("#44280D", 0.98), text_color=tokens.argb("#FCD34D", 1.0),
            border_color=tokens.argb("#F59E0B", 0.72), size=20.0, height=48.0, pad_x=22.0, dot_color=tokens.argb("#F59E0B", 1.0),
        )

    c.drawLine(card_x + 44, card_y + 108, card_x + card_w - 44, card_y + 108, sk.Paint(Color=tokens.argb("#FFFFFF", 0.09), StrokeWidth=1.4))

    wf_x, wf_y, wf_w, wf_h = card_x + 48, card_y + 128, card_w - 96, 152.0
    wf_rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(wf_x, wf_y, wf_w, wf_h), 24.0, 24.0)
    c.drawRRect(wf_rr, sk.Paint(AntiAlias=True, Color=tokens.argb("#0A1210", 0.95)))
    c.drawRRect(wf_rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.3, Color=tokens.argb("#FFFFFF", 0.09)))

    c.save()
    c.clipRRect(wf_rr, doAntiAlias=True)
    playhead_x = wf_x + wf_w * 0.50
    beat_px = 186.0
    scroll_px = ((t * BPM / 60.0) % 1.0) * beat_px
    for bi in range(-5, 6):
        gx = playhead_x + bi * beat_px - scroll_px * 0.25
        if wf_x < gx < wf_x + wf_w:
            c.drawLine(gx, wf_y + 12, gx, wf_y + wf_h - 12, sk.Paint(Color=tokens.argb("#FFFFFF", 0.07), StrokeWidth=1.2))

    shock_u = (frame - snap_f) / 22.0 if snap_f <= frame <= snap_f + 22 else -1.0
    shock_rad = shock_u * (wf_w * 0.58) if shock_u >= 0.0 else -1.0
    n_bars = 58
    bar_step = (wf_w - 48.0) / n_bars
    wf_mid = wf_y + 108.0
    for i in range(n_bars):
        bx = wf_x + 24.0 + i * bar_step
        phase = i * 0.42 + t * 5.8
        dist_ph = abs(bx - playhead_x)
        crest = 1.0 + 0.50 * math.exp(-(dist_ph / 140.0) ** 2)
        amp = (9.0 + 19.0 * abs(math.sin(phase) * math.cos(phase * 0.47))) * crest
        if shock_rad >= 0.0:
            amp += 16.0 * math.exp(-((dist_ph - shock_rad) / 68.0) ** 2) * (1.0 - shock_u)
        amp = min(33.0, amp)
        passed = bx <= playhead_x
        bcol = tokens.argb("#34D399" if passed else "#3B5950", 0.92 if passed else 0.48) if is_locked else tokens.argb("#F59E0B" if passed else "#4B4436", 0.72 if passed else 0.40)
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bx, wf_mid - amp, 6.5, amp * 2.0), 3.25, 3.25), sk.Paint(AntiAlias=True, Color=bcol))

    if 0.0 < shock_u < 1.0:
        ring_a = (1.0 - shock_u) ** 1.4
        c.drawCircle(playhead_x, wf_y + wf_h * 0.5, shock_rad, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=5.0 * ring_a + 1.5, Color=tokens.argb("#6EE7B7", 0.92 * ring_a)))

    blk_x = playhead_x - 246.0 * (1.0 - lock_p)
    blk_w = 196.0 if not is_locked else 218.0
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(blk_x, wf_y + 12.0, blk_w, 32.0), 9.0, 9.0), sk.Paint(AntiAlias=True, Color=tokens.argb("#124A37" if is_locked else "#523010", 0.96)))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(blk_x, wf_y + 12.0, blk_w, 32.0), 9.0, 9.0), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8, Color=tokens.argb("#34D399" if is_locked else "#F59E0B", 0.95)))
    typography.draw_text(
        c, "LYRIC  ·  ON BEAT" if is_locked else "LYRIC  ·  -0.6s EARLY",
        blk_x + blk_w / 2.0, wf_y + 28.0, 13.5, tokens.argb("#A7F3D0" if is_locked else "#FDE68A", 1.0),
        tokens.FONT_BOLD, align=0.5, tracking=0.04, center_y=True,
    )
    ph_col = "#6EE7B7" if is_locked else "#FFFFFF"
    c.drawLine(playhead_x, wf_y + 4, playhead_x, wf_y + wf_h - 4, sk.Paint(AntiAlias=True, Color=tokens.argb(ph_col, 0.96), StrokeWidth=3.0))
    c.restore()

    band_l, band_t, band_r, band_b = card_x + 48, card_y + 314, card_x + card_w - 48, card_y + 448
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(band_l, band_t, band_r, band_b), 24.0, 24.0), sk.Paint(AntiAlias=True, Color=tokens.argb("#34D399" if is_locked else "#F59E0B", 0.14 if is_locked else 0.10)))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(band_l + 6, band_t + 18, band_l + 15, band_b - 18), 4.5, 4.5), sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7" if is_locked else "#FBBF24", 0.98)))
    drift_dx = -18.0 * (1.0 - lock_p)
    typography.draw_text(c, "Headlights flicker down the avenue", card_x + 102 + drift_dx, band_t + 54, 54.0, tokens.argb("#E6FFF3" if is_locked else "#FDE68A", 1.0), tokens.FONT_BOLD, tracking=-0.028, center_y=True)
    typography.draw_text(c, "Locked dead-on to vocal beat  ·  Saved per track" if is_locked else "Arriving 0.6s ahead of the vocal...", card_x + 102 + drift_dx, band_t + 104, 20.0, tokens.argb("#86EFAC" if is_locked else "#FCD34D", 0.88), tokens.FONT_SEMIBOLD, center_y=True)

    rail_y = card_y + card_h - 118
    c.drawLine(card_x + 44, rail_y, card_x + card_w - 44, rail_y, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.5))
    py = rail_y + 28
    px = card_x + 48
    r_m = surfaces.draw_pill(c, px, py, "-0.6s", bg_color=tokens.argb("#20302B", 0.95), text_color=tokens.argb("#A9BEB5", 0.85), size=21.0, height=58.0, pad_x=24.0)
    r_plus = surfaces.draw_pill(
        c, r_m[2] + 16, py, "+0.6s",
        bg_color=tokens.argb("#10A37F" if is_locked else "#253933", 0.98),
        text_color=tokens.argb("#FFFFFF", 1.0),
        border_color=tokens.argb("#6EE7B7", 0.95 if is_locked else 0.35),
        size=22.0, height=58.0, pad_x=28.0,
    )
    typography.draw_text(c, "Saved per track" if is_locked else "Tap to nudge timing", r_plus[2] + 22, py + 29.0, 19.5, tokens.argb("#9CB5AA", 0.92), tokens.FONT_SEMIBOLD, center_y=True)
    c.restore()
    c.restore()

    rgb = surface.to_rgb()
    if snap_f <= frame <= snap_f + 30:
        u = (frame - snap_f) / 30.0
        rgb = transitions.emerald_contact_spill(rgb, (round(band_l), round(band_t), round(band_r), round(band_b)), math.sin(math.pi * u) * 0.95, radius=38.0, corner_radius=24.0)
    return rgb


# ── Act 4A (f786..943): Quick Lyric Switcher (3-Card Kinetic Snap!) ──
def _render_act4a_lyric_switcher(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    local_t = max(0.0, t - F_T4_START / FPS)
    orbs = [
        (960.0 + 140.0 * math.sin(local_t * 1.3), 380.0, 820.0, "#105844", 0.58),
        (1460.0, 760.0, 640.0, "#19325E", 0.44),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1412", base_bot="#060A0A", orbs=orbs)
    c = surface.canvas

    h_in = st.arrive(t, F_T4_START / FPS, (F_T4_START + 16) / FPS)
    typography.draw_two_tone_headline(
        c, "Pick the", "exact version.", tokens.WIDTH / 2.0, 146.0 + 14.0 * (1.0 - h_in), 72.0,
        tokens.argb("#FFFFFF", h_in), tokens.argb("#6EE7B7", h_in), tokens.FONT_BOLD, tracking=-0.036,
    )
    typography.draw_text(
        c, "Quick Lyric Switcher  ·  Swap recordings without leaving your song",
        tokens.WIDTH / 2.0, 214.0, 22.0, tokens.argb("#9CB5AA", 0.90 * h_in), tokens.FONT_SEMIBOLD, align=0.5, center_y=True,
    )

    active_idx = 2 if frame >= F_SW_STUDIO else (1 if frame >= F_SW_ACOUSTIC else 0)
    cards = [
        ("Live Mix", "03:42  ·  Concert bootleg", "Headlights flicker (crowd intro)", "#F59E0B"),
        ("Acoustic", "03:18  ·  Unplugged session", "Headlights flicker down the avenue", "#60A5FA"),
        ("Studio Master", "03:24  ·  Exact beat match", "Headlights flicker down the avenue", "#34D399"),
    ]
    cw, ch, gap = 472.0, 340.0, 36.0
    total_w = 3 * cw + 2 * gap
    x0 = (tokens.WIDTH - total_w) / 2.0
    base_y = 296.0
    active_rect = (0, 0, 10, 10)

    for idx, (title, meta, preview, col) in enumerate(cards):
        sel = idx == active_idx
        cx = x0 + idx * (cw + gap)
        lift = -18.0 if sel else 8.0
        sc = 1.04 if sel else 0.96
        card_in = st.arrive(t, (F_T4_START + 4 + idx * 5) / FPS, (F_T4_START + 20 + idx * 5) / FPS)
        cy = base_y + lift + 26.0 * (1.0 - card_in)
        c.save()
        c.translate(cx + cw / 2.0, cy + ch / 2.0)
        c.scale(sc, sc)
        c.translate(-(cx + cw / 2.0), -(cy + ch / 2.0))
        cinema.draw_glass_card(c, cx, cy, cw, ch, radius=32.0, dark=True, shadow_strength=1.18 if sel else 0.72, emerald_rim=0.88 if sel else 0.08)
        badge = "ACTIVE  ·  LOCKED   " if (sel and idx == 2) else ("PREVIEWING" if sel else "AVAILABLE")
        b_bg = "#0E3D2E" if (sel and idx == 2) else ("#162A3E" if sel else "#16211E")
        b_fg = "#6EE7B7" if (sel and idx == 2) else ("#BAE6FD" if sel else "#8DA49B")
        br = surfaces.draw_pill(
            c, cx + 28, cy + 28, badge,
            bg_color=tokens.argb(b_bg, 0.96 * card_in), text_color=tokens.argb(b_fg, card_in),
            border_color=tokens.argb(col if sel else "#FFFFFF", (0.78 if sel else 0.14) * card_in),
            size=14.0, height=34.0, pad_x=16.0,
        )
        if sel and idx == 2:
            cinema.draw_checkmark(c, br[2] - 18.0, cy + 45.0, 11.5, tokens.argb("#34D399", card_in), stroke=2.5)
        typography.draw_text(c, title, cx + 28, cy + 114, 38.0, tokens.argb("#FFFFFF" if sel else "#A9BDB5", card_in), tokens.FONT_BOLD, tracking=-0.025, center_y=True)
        typography.draw_text(c, meta, cx + 28, cy + 158, 17.5, tokens.argb(col if sel else "#7B9389", 0.92 * card_in), tokens.FONT_SEMIBOLD, center_y=True)
        c.drawLine(cx + 28, cy + 196, cx + cw - 28, cy + 196, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10 * card_in), StrokeWidth=1.2))
        typography.draw_text(c, preview, cx + 28, cy + 252, 20.5, tokens.argb("#E6FFF3" if sel else "#8BA299", 0.92 * card_in), tokens.FONT_SEMIBOLD, center_y=True)
        c.restore()
        if sel:
            active_rect = (round(cx), round(cy), round(cx + cw), round(cy + ch))

    # Live bottom confirmation strip
    bot_w, bot_h = 1120.0, 124.0
    bx, by = (tokens.WIDTH - bot_w) / 2.0, 728.0
    cinema.draw_glass_card(c, bx, by, bot_w, bot_h, radius=28.0, dark=True, shadow_strength=0.95, emerald_rim=0.58 if active_idx == 2 else 0.18)
    lbl_now = cards[active_idx][0]
    typography.draw_text(c, f"Now showing:  {lbl_now}", bx + 36, by + 40, 18.0, tokens.argb("#6EE7B7" if active_idx == 2 else "#93C5FD", 0.95), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(c, cards[active_idx][2], bx + 36, by + 84, 34.0, tokens.argb("#FFFFFF", 0.98), tokens.FONT_BOLD, tracking=-0.02, center_y=True)

    rgb = surface.to_rgb()
    if F_SW_STUDIO <= frame <= F_SW_STUDIO + 22:
        u = (frame - F_SW_STUDIO) / 22.0
        rgb = transitions.emerald_contact_spill(rgb, active_rect, math.sin(math.pi * u) * 0.92, radius=38.0, corner_radius=32.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 4B (f954..1192): Authentic Media App Filter (Spotify/YT/Apple ON, Podcasts OFF!) ──
def _render_act4b_app_filter(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    local_t = max(0.0, t - F_T5_START / FPS)
    orbs = [
        (680.0 + 90.0 * math.sin(local_t * 1.1), 460.0, 780.0, "#105844", 0.56),
        (1420.0, 700.0, 620.0, "#1D2C56", 0.42),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1412", base_bot="#060A0A", orbs=orbs)
    c = surface.canvas

    p_in = st.arrive(t, F_T5_START / FPS, (F_T5_START + 18) / FPS)
    # Left editorial copy
    tx = 156.0
    typography.draw_text(c, "Choose which apps", tx, 386.0 + 14.0 * (1.0 - p_in), 66.0, tokens.argb("#FFFFFF", p_in), tokens.FONT_BOLD, tracking=-0.036, center_y=True)
    typography.draw_text(c, "trigger lyrics.", tx, 464.0 + 14.0 * (1.0 - p_in), 66.0, tokens.argb("#6EE7B7", p_in), tokens.FONT_BOLD, tracking=-0.036, center_y=True)
    typography.draw_text(c, "Keep music apps active and silence podcasts or audiobooks.", tx, 540.0, 22.5, tokens.argb("#9CB5AA", 0.92 * p_in), tokens.FONT_REGULAR, center_y=True)

    pod_off = frame >= F_PODCAST_OFF
    surfaces.draw_pill(
        c, tx, 594.0,
        "Podcasts & Audiobooks excluded" if pod_off else "Media App Filter  ·  Allow / Exclude",
        bg_color=tokens.argb("#0E3C2D" if pod_off else "#162420", 0.95 * p_in),
        text_color=tokens.argb("#A7F3D0" if pod_off else "#C8DED5", p_in),
        border_color=tokens.argb("#34D399" if pod_off else "#FFFFFF", (0.72 if pod_off else 0.18) * p_in),
        size=17.5, height=44.0, pad_x=20.0,
        dot_color=tokens.argb("#34D399" if pod_off else "#9CB5AA", p_in),
    )

    # Right sculptural Media App Filter card
    cw, ch = 780.0, 624.0
    cx, cy = 984.0, 228.0 + 18.0 * (1.0 - p_in)
    cinema.draw_glass_card(c, cx, cy, cw, ch, radius=38.0, dark=True, shadow_strength=1.18, emerald_rim=0.38)
    typography.draw_text(c, "Media App Filter", cx + 40, cy + 52, 28.0, tokens.argb("#FFFFFF", 0.96), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(c, "Only show floating lyrics for selected players", cx + 40, cy + 84, 16.5, tokens.argb("#8DA89E", 0.88), tokens.FONT_REGULAR, center_y=True)
    c.drawLine(cx + 36, cy + 116, cx + cw - 36, cy + 116, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.3))

    pod_p = st.travel(t, F_PODCAST_OFF / FPS, (F_PODCAST_OFF + 12) / FPS, power=2.0) if pod_off else 0.0
    rows = [
        ("Spotify", "Music streaming", "#1DB954", 1.0),
        ("YouTube Music", "Music streaming", "#FF2D46", 1.0),
        ("Apple Music", "Music streaming", "#FA4D6C", 1.0),
        ("Podcasts & Audiobooks", "Spoken audio  ·  Skip overlay", "#94A3B8", 1.0 - pod_p),
    ]
    pod_rect = (0, 0, 10, 10)
    ry = cy + 144.0
    for idx, (name, sub, dot_c, sw_val) in enumerate(rows):
        row_h = 104.0
        is_pod = idx == 3
        bg_a = 0.08 if (is_pod and pod_off) else 0.12
        c.drawRRect(
            sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(cx + 32, ry, cw - 64, row_h - 14), 22.0, 22.0),
            sk.Paint(AntiAlias=True, Color=tokens.argb("#0E2A22" if sw_val > 0.5 else "#1B1F24", 0.72 + bg_a)),
        )
        c.drawRRect(
            sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(cx + 32, ry, cw - 64, row_h - 14), 22.0, 22.0),
            sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.4, Color=tokens.argb("#34D399" if sw_val > 0.5 else "#64748B", 0.42 if sw_val > 0.5 else 0.30)),
        )
        c.drawCircle(cx + 76, ry + 45, 16.0, sk.Paint(AntiAlias=True, Color=tokens.argb(dot_c, 0.95 if sw_val > 0.5 else 0.45)))
        typography.draw_text(c, name, cx + 114, ry + 33, 23.0, tokens.argb("#F4FBF8" if sw_val > 0.5 else "#94A3B8", 1.0), tokens.FONT_BOLD, center_y=True)
        typography.draw_text(c, sub, cx + 114, ry + 61, 15.5, tokens.argb("#8DA89E" if sw_val > 0.5 else "#64748B", 0.90), tokens.FONT_REGULAR, center_y=True)

        # Clean animated toggle switch
        sw_x, sw_y, sw_w, sw_h = cx + cw - 122, ry + 28, 66.0, 34.0
        track_col = "#10A37F" if sw_val > 0.5 else "#334155"
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sw_x, sw_y, sw_w, sw_h), 17.0, 17.0), sk.Paint(AntiAlias=True, Color=tokens.argb(track_col, 0.96)))
        kx = sw_x + 17.0 + sw_val * (sw_w - 34.0)
        c.drawCircle(kx, sw_y + 17.0, 13.0, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF", 0.98)))

        # Status text left of toggle
        st_txt = "ON" if sw_val > 0.5 else "OFF"
        typography.draw_text(c, st_txt, sw_x - 16, ry + 45, 15.5, tokens.argb("#6EE7B7" if sw_val > 0.5 else "#94A3B8", 0.95), tokens.FONT_BOLD, align=1.0, center_y=True)
        if is_pod:
            pod_rect = (round(cx + 32), round(ry), round(cx + cw - 32), round(ry + row_h - 14))
        ry += row_h + 6.0

    rgb = surface.to_rgb()
    if F_PODCAST_OFF <= frame <= F_PODCAST_OFF + 20:
        u = (frame - F_PODCAST_OFF) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, pod_rect, math.sin(math.pi * u) * 0.72, color_hex="#38BDF8", radius=28.0, corner_radius=22.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 5 (f1200..1374): Sculptural Brand End Mark (1.95s stationary music-only hold!) ──
def _render_act5_finale(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    global _SETTLED_FINALE_RGB
    if frame >= F_SETTLED and _SETTLED_FINALE_RGB is not None:
        return _SETTLED_FINALE_RGB
    rgb = cinema.draw_sculptural_finale(
        surface, t, t_land=F_FINALE_LAND / FPS, t_settled=F_SETTLED / FPS,
        tagline="Any player. Any app. Always on beat.",
    )
    if frame >= F_SETTLED:
        _SETTLED_FINALE_RGB = rgb.copy()
    return rgb


def scene(t: float, frame: int) -> np.ndarray:
    if frame < F_T1_START:
        return _render_act1_metadata_strip(_SURF_A, t, frame)
    if frame < F_T1_END:
        p = st.travel(t, F_T1_START / FPS, F_T1_END / FPS, power=2.1)
        pa = _render_act1_metadata_strip(_SURF_A, t, frame)
        pb = _render_act2a_chat_maps(_SURF_B, t, frame)
        pb_3d = transitions.perspective_25d_swing(pb, yaw_deg=14.0 * (1.0 - p), zoom=1.0 + 0.16 * math.sin(math.pi * p), blur_x=18.0 * math.sin(math.pi * p))
        out = fx.split(pa, pb_3d, p, axis="x", pivot=0.5, bend=0.32, roll=0.38)
        if F_T1_START + 6 <= frame <= F_T1_START + 18:
            out = transitions.chromatic_edge_split(out, shift_px=round(6.0 * math.sin(math.pi * (frame - (F_T1_START + 6)) / 12.0)))
        return out
    if frame < F_T2_START:
        return _render_act2a_chat_maps(_SURF_A, t, frame)
    if frame < F_T2_END:
        p = st.travel(t, F_T2_START / FPS, F_T2_END / FPS, power=1.9)
        out = fx.bands(_render_act2a_chat_maps(_SURF_A, t, frame), _render_act2b_multiplayer(_SURF_B, t, frame), p, cuts=[260, 540, 820], order=[0.0, 0.25, 0.12, 0.38], lag=0.32, blur=32, direction=1, axis="x")
        return transitions.chromatic_edge_split(out, shift_px=5)
    if frame < F_T3_START:
        return _render_act2b_multiplayer(_SURF_A, t, frame)
    if frame < F_T3_END:
        p = st.travel(t, F_T3_START / FPS, F_T3_END / FPS, power=1.9)
        return transitions.vertical_whip_slam(_render_act2b_multiplayer(_SURF_A, t, frame), _render_act3_timing_nudge(_SURF_B, t, frame), p)
    if frame < F_T4_START:
        return _render_act3_timing_nudge(_SURF_A, t, frame)
    if frame < F_T4_END:
        p = st.travel(t, F_T4_START / FPS, F_T4_END / FPS, power=1.9)
        return fx.bands(_render_act3_timing_nudge(_SURF_A, t, frame), _render_act4a_lyric_switcher(_SURF_B, t, frame), p, cuts=[300, 620, 860], order=[0.1, 0.0, 0.28, 0.18], lag=0.30, blur=30, direction=-1, axis="x")
    if frame < F_T5_START:
        return _render_act4a_lyric_switcher(_SURF_A, t, frame)
    if frame < F_T5_END:
        p = st.travel(t, F_T5_START / FPS, F_T5_END / FPS, power=2.0)
        return fx.bands(_render_act4a_lyric_switcher(_SURF_A, t, frame), _render_act4b_app_filter(_SURF_B, t, frame), p, cuts=[340, 720], order=[0.0, 0.22, 0.10], lag=0.28, blur=30, direction=1, axis="x")
    if frame < F_T6_START:
        return _render_act4b_app_filter(_SURF_A, t, frame)
    if frame < F_T6_END:
        p = st.travel(t, F_T6_START / FPS, F_T6_END / FPS, power=2.0)
        return transitions.converging_shutter_slam(_render_act4b_app_filter(_SURF_A, t, frame), _render_act5_finale(_SURF_B, t, frame), p)
    return _render_act5_finale(_SURF_A, t, frame)


def build_audio_plan(work_dir: Path):
    raw_bed = pro_audio.load_unbroken_bgm(BGM_PATH, SECONDS, offset_s=0.0, fade_in_s=0.008, fade_out_s=0.35)
    bed = pro_audio.apply_breath_drops(
        raw_bed, FPS,
        drops=[
            (F_T3_START, F_T3_HIT, 0.24),
            (F_T4_START, F_T4_HIT, 0.24),
        ],
    )
    clips = pro_audio.prepare_elevenlabs_sfx(ELEVENLABS_SFX_DIR, work_dir / "elevenlabs_sfx")
    c_path = lambda k: str(clips[k][0])
    c_hit = lambda k: clips[k][1]
    c_dur = lambda k: clips[k][2]

    # 19 restrained bespoke ElevenLabs studio cues (0.83/s; ZERO SFX after f1022 -> 100% music-only End Mark!)
    cues = [
        st.Cue(c_path("whoosh_short"), F_STRIP_START, c_hit("whoosh_short"), 0.0, c_dur("whoosh_short"), -10.8, "Noise tokens strip off Midnight Drive (el-whoosh-short)", pan=0.0),
        st.Cue(c_path("sync_lock"), F_STRIP_END, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -9.8, "Clean title matched & synced lyric snaps (el-sync-lock)", pan=0.0),
        st.Cue(c_path("whoosh_fast"), F_T1_START + 6, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.6, "fx.split + 2.5D Android phone arrival (el-whoosh-fast)", pan=-0.18),
        st.Cue(c_path("whoosh_short"), F_MAPS, c_hit("whoosh_short"), 0.0, c_dur("whoosh_short"), -10.6, "Macro 1.16x Maps punch-in (el-whoosh-short)", pan=-0.20),
        st.Cue(c_path("tap_soft"), F_MAPS + 44, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.6, "Lyric strip docks below Maps banner (el-tap-soft)", pan=-0.22),
        st.Cue(c_path("whoosh_fast"), F_T2_START + 4, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.6, "fx.bands shifts phone Left->Right (el-whoosh-fast)", pan=0.28),
        st.Cue(c_path("tap_soft"), F_YT_FLIP, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -11.6, "Player flips to YouTube Music (el-tap-soft)", pan=0.30),
        st.Cue(c_path("tap_soft"), F_FLAC_FLIP, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -11.4, "Player flips to Local FLAC (el-tap-soft)", pan=0.30),
        st.Cue(c_path("whoosh_fast"), F_T3_HIT, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.4, "Vertical whip slam into One-Tap Sync (el-whoosh-fast)", pan=0.0),
        st.Cue(c_path("sync_lock"), F_SYNC_SNAP, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -8.8, "+0.6s emerald shockwave beat lock (el-sync-lock)", pan=0.0),
        st.Cue(c_path("whoosh_fast"), F_T4_HIT, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.8, "fx.bands into Quick Lyric Switcher (el-whoosh-fast)", pan=0.0),
        st.Cue(c_path("tap_soft"), F_SW_ACOUSTIC, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -11.6, "Lyric Switcher previews Acoustic (el-tap-soft)", pan=0.0),
        st.Cue(c_path("shutter_snap"), F_SW_STUDIO, c_hit("shutter_snap"), 0.0, c_dur("shutter_snap"), -9.6, "Lyric Switcher locks Studio Master ✓ (el-shutter-snap)", pan=0.26),
        st.Cue(c_path("whoosh_short"), F_T5_START + 4, c_hit("whoosh_short"), 0.0, c_dur("whoosh_short"), -10.4, "Slide into Media App Filter (el-whoosh-short)", pan=0.22),
        st.Cue(c_path("tap_soft"), F_T5_END + 14, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -13.0, "Music apps enabled (el-tap-soft)", pan=0.20),
        st.Cue(c_path("shutter_snap"), F_PODCAST_OFF, c_hit("shutter_snap"), 0.0, c_dur("shutter_snap"), -10.2, "Podcasts & Audiobooks excluded (el-shutter-snap)", pan=0.24),
        # Final 5.8s (including entire 2.9s End Mark + 1.95s hold): 100% MUSIC ONLY!
    ]
    ducks = [
        (F_STRIP_END, 0.03, 0.10, 2.0),
        (F_T1_START + 6, 0.03, 0.11, 2.2),
        (F_T2_START + 4, 0.03, 0.10, 2.0),
        (F_T3_HIT, 0.03, 0.12, 2.6),
        (F_SYNC_SNAP, 0.03, 0.11, 2.5),
        (F_T4_HIT, 0.03, 0.11, 2.2),
        (F_SW_STUDIO, 0.03, 0.10, 2.0),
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
    cv2.putText(sheet, f"Floating Lyrics 02-overlay-sync | 126.05 BPM ElevenLabs BGM+SFX | 1920x1080@60 | {SECONDS:.2f}s", (pad + 4, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (235, 245, 240), 2, cv2.LINE_AA)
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
    parser = argparse.ArgumentParser(description="Build Floating Lyrics 02-overlay-sync (V8 Cinema)")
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

    cuts = sorted(set([F_STRIP_START, F_STRIP_END, F_T1_START, F_T1_END, F_MAPS, F_T2_START, F_T2_END, F_T3_START, F_T3_END, F_T4_START, F_T4_END, F_T5_START, F_T5_END, F_T6_START, F_T6_END]))
    pic_mp4 = work_dir / "picture.mp4"
    if not args.audio_only:
        if pic_mp4.exists():
            pic_mp4.unlink()
        print(f"Rendering 02-overlay-sync ({TOTAL_FRAMES} frames @ 1920x1080 60fps Rec.709)...")
        st.render(scene, str(pic_mp4), SECONDS, fps=FPS, cuts=cuts, samples=1, crf=16, threads=4)

    final_mp4 = out_dir / "floating-lyrics-overlay-sync-1080p60.mp4"
    if final_mp4.exists():
        final_mp4.unlink()
    bed, cues, ducks = build_audio_plan(work_dir)
    st.finish(str(pic_mp4), str(final_mp4), SECONDS, FPS, bed=bed, cues=cues, ducks=ducks, fade=0.30, lufs=-14.3, log=str(work_dir / "cues.json"))
    matches = st.sync_cues(str(final_mp4), cues, fps=FPS)
    (work_dir / "matches.json").write_text(json.dumps(matches, indent=2), encoding="utf-8")
    save_stills(out_dir)
    save_contact_sheet(final_mp4, out_dir / "contact-sheet.png")
    print(f"02-overlay-sync complete: {final_mp4}")


if __name__ == "__main__":
    main()
