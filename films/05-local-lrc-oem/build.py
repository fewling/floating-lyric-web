"""Floating Lyrics — Film 05: Local .lrc Library & OEM Health Troubleshooter (05-local-lrc-oem)
1920x1080 @ 60fps progressive Rec.709 H.264 MP4 + 48kHz stereo AAC | 20.00s | 120.0 BPM.

V8 Cinema + Match-Cut Arc (ElevenLabs Music v2.5 + Shared Bespoke ElevenLabs SFX v3 Pack):
  - Hook (0.00-3.20s): File-to-stage imprint — raw timestamped .lrc/.elrc source lines stamp
    directly into the searchable Local Lyrics Library ('Bring your own .lrc library.').
  - Bulletproof Local Import (3.20-8.50s): Warm-paper dynamic proof cards showcasing real
    local-library wins: Auto-Encoding Repair (UTF-8 / Shift-JIS / GBK / EUC-KR), Album-Aware
    Track Matching, and Untimed Text Fallback ('Works even without timestamps').
  - 'Why Did Lyrics Stop?' 5-Check OEM Health Troubleshooter (8.50-16.88s): fx.split + 2.5D
    swing into sculptural Android phone + authentic 5-check Health Troubleshooter flipping
    Xiaomi/Samsung Battery Survival & Background Autostart from amber to crisp 5/5 Emerald Green
    via Play-safe system deep links ('Rock-solid on every Android.').
  - Sculptural End Mark (17.00-20.00s): Converging shutter slam -> optically centered mark +
    2.00s completely stationary, 100% music-only resolving tail hold.

Usage:
    python films/05-local-lrc-oem/build.py --stills-only
    python films/05-local-lrc-oem/build.py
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

# ── Exact Beat Grid: ElevenLabs Music v2.5 (120.0 BPM, b0=0.0054s, 20.00s) ──
BPM = 120.0
BEAT_ZERO_S = 0.0054
SECONDS = 20.00
FPS = tokens.FPS
TOTAL_FRAMES = round(SECONDS * FPS)  # 1200 frames

BGM_PATH = FILM_DIR / "audio" / "downloads" / "05-local-lrc-oem-120bpm.mp3"
ELEVENLABS_SFX_DIR = FILMS_ROOT / "shared" / "audio" / "elevenlabs-sfx"

# Key beat-locked frame anchors (1 beat = 30f = 0.50s, 1 bar = 120f = 2.00s)
F_STAMP_LIB = 74        # 1.23s: Raw .lrc lines stamp cleanly into Local Lyrics Library card!
F_T1_START = 192        # 3.20s: fx.bands onto warm studio paper (Bulletproof Local Import)
F_T1_END = 204
F_FIX_ENC = 268         # 4.47s: Auto-Encoding Repair fixes mojibake -> clean Japanese!
F_FIX_ALBUM = 348       # 5.80s: Album-Aware Track Matching locks Studio vs Acoustic!
F_FIX_UNTIMED = 428     # 7.13s: Untimed Text Fallback locks cleanly!
F_T2_START = 504        # 8.40s: 100ms breath dip + fx.split + 2.5D swing into OEM Troubleshooter!
F_T2_HIT = 510          # 8.50s (Beat 17)
F_T2_END = 532
F_OEM_FIX_1 = 690       # 11.50s (Beat 23): Xiaomi / Samsung Battery Survival flips AMBER -> GREEN!
F_OEM_FIX_2 = 810       # 13.50s (Beat 27): Background Autostart flips AMBER -> GREEN -> 5/5 READY ✓!
F_T3_START = 1013       # 16.88s: Converging shutter slam
F_FINALE_LAND = 1020    # 17.00s (Beat 34): Sculptural End Mark punches out
F_T3_END = 1028
F_SETTLED = 1080        # 18.00s (dead-on resolving crash!) -> 2.00s static music-only hold!

HERO_STILLS = [
    ("01-lrc-imprint-library", 132),
    ("02-bulletproof-import", 468),
    ("03-oem-before-fix", 612),
    ("04-oem-5of5-ready", 884),
    ("05-end-mark", 1158),
]

_SURF_A = surfaces.make_surface()
_SURF_B = surfaces.make_surface()
_SETTLED_FINALE_RGB: np.ndarray | None = None


def build_edit_manifest() -> list[dict]:
    return [
        {
            "frame": 0, "kind": "action",
            "label": "Raw timestamped .lrc/.elrc source lines stamp directly into searchable Local Lyrics Library",
            "line": "Bring your own .lrc library.", "role": "promise",
            "feature": "Local .lrc / .elrc Library", "motion": "snap",
            "carry": "timestamped .lrc lines imprinting into clean library cards",
            "readable": 14, "read_until": F_T1_START - 2, "sample": 132,
        },
        {
            "frame": F_T1_START, "kind": "result",
            "label": "Bright studio-paper macro cards prove Auto-Encoding Repair (UTF-8/Shift-JIS/GBK/EUC-KR), Album-Aware Track Matching, and Untimed Text Fallback",
            "line": "Zero garbled text. Exact track match.", "role": "proof",
            "feature": "Auto-Encoding Repair, Album-Aware IDs & Untimed Fallback", "motion": "bands",
            "carry": "mojibake flipping to crisp CJK and album-aware matching locking cleanly",
            "readable": F_T1_END + 6, "read_until": F_T2_START - 2, "sample": 468,
        },
        {
            "frame": F_T2_START, "kind": "product",
            "label": "fx.split + 2.5D perspective swing into sculptural Android phone & authentic 'Why did lyrics stop?' 5-Check OEM Health Troubleshooter",
            "line": "Why did lyrics stop? Fixed in two taps.", "role": "proof",
            "feature": "5-Check OEM Health Troubleshooter", "motion": "swing",
            "carry": "two amber OEM battery/autostart flags flipping cleanly to 5/5 Emerald Ready",
            "readable": F_T2_END + 6, "read_until": F_T3_START - 2, "sample": 884,
        },
        {
            "frame": F_T3_START, "kind": "brand",
            "label": "Converging shutter slam reveals sculptural Floating Lyrics End Mark with 2.00s 100% music-only stationary hold",
            "line": "Your files. Rock-solid on every Android.", "role": "lockup",
            "motion": "slam", "carry": "converging shutters collapsing onto optically centered mark",
            "readable": F_T3_END + 18, "read_until": TOTAL_FRAMES, "sample": 1158,
        },
    ]


# ── Act 1 (f0..191): File-to-Stage .lrc / .elrc Imprint into Local Lyrics Library ──
def _render_act1_lrc_imprint(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    orbs = [
        (960.0 + 130.0 * math.sin(t * 2.0), 430.0, 820.0, "#105844", 0.58),
        (520.0, 260.0, 560.0, "#1A325C", 0.40),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1412", base_bot="#060A0A", orbs=orbs)
    c = surface.canvas

    h_in = st.arrive(t, 0.0, 0.20)
    typography.draw_two_tone_headline(
        c, "Bring your own", ".lrc library.", tokens.WIDTH / 2.0, 152.0 + 12.0 * (1.0 - h_in), 78.0,
        tokens.argb("#FFFFFF", h_in), tokens.argb("#6EE7B7", h_in), tokens.FONT_BOLD, tracking=-0.036,
    )
    typography.draw_text(
        c, "Import .lrc and .elrc files directly from your device — searchable & instant.",
        tokens.WIDTH / 2.0, 224.0, 23.0, tokens.argb("#9CB5AA", 0.92 * h_in), tokens.FONT_REGULAR, align=0.5, center_y=True,
    )

    p_st = st.travel(t, F_STAMP_LIB / FPS, (F_STAMP_LIB + 26) / FPS, power=2.1) if frame >= F_STAMP_LIB else 0.0

    # Left raw .lrc file card (shifts cleanly left as Library card imprints on right!)
    lx = st.mix(470.0, 146.0, p_st)
    lw, lh, ly = 780.0, 560.0, 294.0
    cinema.draw_glass_card(c, lx, ly, lw, lh, radius=36.0, dark=True, shadow_strength=1.15, emerald_rim=0.28 + 0.35 * (1.0 - p_st))
    surfaces.draw_pill(
        c, lx + 36, ly + 34, "midnight_drive.lrc  ·  LOCAL FILE",
        bg_color=tokens.argb("#122B24", 0.96), text_color=tokens.argb("#6EE7B7", 1.0),
        border_color=tokens.argb("#34D399", 0.55), size=15.0, height=36.0, pad_x=18.0, dot_color=tokens.argb("#34D399", 1.0),
    )
    c.drawLine(lx + 36, ly + 92, lx + lw - 36, ly + 92, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.2))
    raw_lines = [
        ("[ti:Midnight Drive]", "#8DA89E"),
        ("[al:Small Hours (Studio)]", "#8DA89E"),
        ("[00:04.20] Headlights flicker down the avenue", "#E6FFF3"),
        ("[00:08.15] Every quiet mile brings us closer home", "#A7F3D0"),
        ("[00:12.40] <00:12.40>The <00:12.68>city <00:13.02>settles", "#6EE7B7"),
        ("[00:16.05] And keep the quiet in our sight", "#D2ECE2"),
    ]
    ry = ly + 144.0
    for idx, (txt, col) in enumerate(raw_lines):
        lp = st.arrive(t, (4 + idx * 5) / FPS, (18 + idx * 5) / FPS)
        typography.draw_text(c, txt, lx + 38, ry + 10.0 * (1.0 - lp), 22.5, tokens.argb(col, lp), tokens.FONT_SEMIBOLD, center_y=True, tnum=True)
        ry += 62.0

    # Right Local Lyrics Library card imprinting cleanly!
    lib_rect = (0, 0, 10, 10)
    if p_st > 0.02:
        rx = st.mix(1120.0, 994.0, p_st)
        rw, rh = 780.0, 560.0
        c.save()
        c.translate(rx + rw / 2.0, ly + rh / 2.0)
        sc = 0.92 + 0.08 * p_st
        c.scale(sc, sc)
        c.translate(-(rx + rw / 2.0), -(ly + rh / 2.0))
        cinema.draw_glass_card(c, rx, ly, rw, rh, radius=36.0, dark=True, shadow_strength=1.18, emerald_rim=0.78 * p_st)
        r_ok = surfaces.draw_pill(
            c, rx + 36, ly + 34, "LOCAL LYRICS LIBRARY  ·  IMPORTED   ",
            bg_color=tokens.argb("#0E3C2D", 0.96 * p_st), text_color=tokens.argb("#6EE7B7", p_st),
            border_color=tokens.argb("#34D399", 0.78 * p_st), size=14.5, height=36.0, pad_x=18.0,
        )
        cinema.draw_checkmark(c, r_ok[2] - 18, ly + 52, 11.5, tokens.argb("#34D399", p_st), stroke=2.5)
        # Search bar mockup
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx + 36, ly + 92, rw - 72, 48), 16, 16), sk.Paint(AntiAlias=True, Color=tokens.argb("#0A1311", 0.94 * p_st)))
        typography.draw_text(c, "Search local .lrc & .elrc library...", rx + 58, ly + 116, 17.0, tokens.argb("#8DA89E", 0.85 * p_st), tokens.FONT_REGULAR, center_y=True)

        entries = [
            ("Midnight Drive", "Small Hours (Studio)  ·  .elrc Word-Synced", "#34D399"),
            ("夜風が窓を叩く", "Tokyo Night EP  ·  UTF-8 Auto-Repaired", "#60A5FA"),
            ("Late Train Acoustic", "Unplugged Sessions  ·  Untimed Fallback", "#A78BFA"),
        ]
        ey = ly + 174.0
        for idx_e, (et, esub, ecol) in enumerate(entries):
            c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx + 36, ey, rw - 72, 98), 22, 22), sk.Paint(AntiAlias=True, Color=tokens.argb("#11221D" if idx_e == 0 else "#121A18", 0.92 * p_st)))
            c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx + 36, ey, rw - 72, 98), 22, 22), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.4, Color=tokens.argb(ecol if idx_e == 0 else "#FFFFFF", (0.65 if idx_e == 0 else 0.12) * p_st)))
            fp = tokens.FONT_JP_BOLD if idx_e == 1 else tokens.FONT_BOLD
            typography.draw_text(c, et, rx + 62, ey + 34, 24.0, tokens.argb("#FFFFFF", p_st), fp, center_y=True)
            typography.draw_text(c, esub, rx + 62, ey + 68, 16.0, tokens.argb(ecol, 0.92 * p_st), tokens.FONT_SEMIBOLD, center_y=True)
            ey += 118.0
        c.restore()
        lib_rect = (round(rx), round(ly), round(rx + rw), round(ly + rh))

    rgb = surface.to_rgb()
    if F_STAMP_LIB + 14 <= frame <= F_STAMP_LIB + 38:
        u = (frame - (F_STAMP_LIB + 14)) / 24.0
        rgb = transitions.emerald_contact_spill(rgb, lib_rect, math.sin(math.pi * u) * 0.85, radius=36.0, corner_radius=36.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 2 (f192..509): Bulletproof Local Import (3 Engineering Wins on Warm Paper!) ──
def _render_act2_bulletproof_import(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    cinema.fill_studio_paper(surface)
    c = surface.canvas

    p_in = st.arrive(t, F_T1_END / FPS, (F_T1_END + 16) / FPS)
    typography.draw_two_tone_headline(
        c, "Zero garbled text.", "Exact track match.", tokens.WIDTH / 2.0, 140.0 + 12.0 * (1.0 - p_in), 70.0,
        tokens.argb(tokens.INK, p_in), tokens.argb(tokens.BRAND_GREEN, p_in), tokens.FONT_BOLD, tracking=-0.036,
    )
    typography.draw_text(
        c, "Bulletproof local .lrc parsing engineered for real-world music libraries.",
        tokens.WIDTH / 2.0, 212.0, 23.0, tokens.argb(tokens.MUTED, 0.94 * p_in), tokens.FONT_REGULAR, align=0.5, center_y=True,
    )

    enc_ok = frame >= F_FIX_ENC
    alb_ok = frame >= F_FIX_ALBUM
    unt_ok = frame >= F_FIX_UNTIMED

    cw, ch, gap = 504.0, 624.0, 36.0
    x0 = (tokens.WIDTH - (3 * cw + 2 * gap)) / 2.0
    cy = 282.0

    # Card 1: Auto-Encoding Repair
    c1x = x0
    cinema.draw_glass_card(c, c1x, cy, cw, ch, radius=36.0, dark=True, shadow_strength=1.14, emerald_rim=0.78 if enc_ok else 0.18)
    surfaces.draw_pill(c, c1x + 32, cy + 36, "AUTO-ENCODING REPAIR", bg_color=tokens.argb("#0E3C2D" if enc_ok else "#44280D", 0.96), text_color=tokens.argb("#6EE7B7" if enc_ok else "#FCD34D", 1.0), border_color=tokens.argb("#34D399" if enc_ok else "#F59E0B", 0.72), size=14.0, height=34.0, pad_x=16.0, dot_color=tokens.argb("#34D399" if enc_ok else "#F59E0B", 1.0))
    typography.draw_text(c, "Clean CJK & Latin", c1x + 32, cy + 120, 34.0, tokens.argb("#FFFFFF", 1.0), tokens.FONT_BOLD, tracking=-0.024, center_y=True)
    typography.draw_text(c, "Detects UTF-8, Shift-JIS, GBK,", c1x + 32, cy + 168, 18.5, tokens.argb("#A5BEB4", 0.92), tokens.FONT_REGULAR, center_y=True)
    typography.draw_text(c, "and EUC-KR automatically.", c1x + 32, cy + 196, 18.5, tokens.argb("#A5BEB4", 0.92), tokens.FONT_REGULAR, center_y=True)

    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(c1x + 32, cy + 244, cw - 64, 240), 24, 24), sk.Paint(AntiAlias=True, Color=tokens.argb("#0A1311", 0.95)))
    if enc_ok:
        typography.draw_text(c, "Shift-JIS  ->  UTF-8 Repaired", c1x + 56, cy + 286, 16.0, tokens.argb("#6EE7B7", 0.96), tokens.FONT_BOLD, center_y=True)
        typography.draw_text(c, "夜風が窓を叩く", c1x + 56, cy + 356, 36.0, tokens.argb("#F5FFF9", 1.0), tokens.FONT_JP_BOLD, center_y=True)
        typography.draw_text(c, "Zero mojibake characters", c1x + 56, cy + 432, 16.5, tokens.argb("#86EFAC", 0.92), tokens.FONT_SEMIBOLD, center_y=True)
    else:
        typography.draw_text(c, "Legacy Shift-JIS file detected...", c1x + 56, cy + 286, 16.0, tokens.argb("#FCD34D", 0.96), tokens.FONT_BOLD, center_y=True)
        typography.draw_text(c, "–é•—‚ª‘‹‚ð’@‚­", c1x + 56, cy + 356, 32.0, tokens.argb("#FDE68A", 0.85), tokens.FONT_SEMIBOLD, center_y=True)
        typography.draw_text(c, "Repairing character table...", c1x + 56, cy + 432, 16.5, tokens.argb("#F59E0B", 0.92), tokens.FONT_SEMIBOLD, center_y=True)
    surfaces.draw_pill(c, c1x + 32, cy + 528, "UTF-8 · Shift-JIS · GBK · EUC-KR", bg_color=tokens.argb("#112821", 0.95), text_color=tokens.argb("#A7F3D0", 1.0), border_color=tokens.argb("#34D399", 0.45), size=15.0, height=40.0, pad_x=16.0)

    # Card 2: Album-Aware Track Matching
    c2x = x0 + cw + gap
    cinema.draw_glass_card(c, c2x, cy, cw, ch, radius=36.0, dark=True, shadow_strength=1.14, emerald_rim=0.78 if alb_ok else 0.14)
    surfaces.draw_pill(c, c2x + 32, cy + 36, "ALBUM-AWARE MATCHING", bg_color=tokens.argb("#112D44" if alb_ok else "#18242B", 0.96), text_color=tokens.argb("#93C5FD", 1.0), border_color=tokens.argb("#60A5FA", 0.70 if alb_ok else 0.30), size=14.0, height=34.0, pad_x=16.0, dot_color=tokens.argb("#60A5FA", 1.0))
    typography.draw_text(c, "Zero Collisions", c2x + 32, cy + 120, 34.0, tokens.argb("#FFFFFF", 1.0), tokens.FONT_BOLD, tracking=-0.024, center_y=True)
    typography.draw_text(c, "Separates remasters, live sets,", c2x + 32, cy + 168, 18.5, tokens.argb("#A5BEB4", 0.92), tokens.FONT_REGULAR, center_y=True)
    typography.draw_text(c, "and acoustic editions cleanly.", c2x + 32, cy + 196, 18.5, tokens.argb("#A5BEB4", 0.92), tokens.FONT_REGULAR, center_y=True)

    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(c2x + 32, cy + 244, cw - 64, 240), 24, 24), sk.Paint(AntiAlias=True, Color=tokens.argb("#0B141F", 0.95)))
    rows_a = [
        ("Small Hours", "Album: Studio Master (2026)", alb_ok, "#34D399"),
        ("Small Hours", "Album: Live in Tokyo (2025)", False, "#64748B"),
    ]
    ay = cy + 272.0
    for rt, ra, matched, mcol in rows_a:
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(c2x + 52, ay, cw - 104, 84), 18, 18), sk.Paint(AntiAlias=True, Color=tokens.argb("#0E3529" if matched else "#141D28", 0.95)))
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(c2x + 52, ay, cw - 104, 84), 18, 18), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.6, Color=tokens.argb(mcol, 0.78 if matched else 0.28)))
        typography.draw_text(c, rt, c2x + 74, ay + 29, 20.5, tokens.argb("#FFFFFF" if matched else "#94A3B8", 1.0), tokens.FONT_BOLD, center_y=True)
        typography.draw_text(c, ra, c2x + 74, ay + 57, 14.5, tokens.argb("#A7F3D0" if matched else "#64748B", 0.92), tokens.FONT_SEMIBOLD, center_y=True)
        if matched:
            cinema.draw_checkmark(c, c2x + cw - 76, ay + 42, 13.0, tokens.argb("#34D399", 1.0), stroke=2.8)
        ay += 102.0
    surfaces.draw_pill(c, c2x + 32, cy + 528, "Artist + Title + Album Key", bg_color=tokens.argb("#11263B", 0.95), text_color=tokens.argb("#BFDBFE", 1.0), border_color=tokens.argb("#60A5FA", 0.45), size=15.0, height=40.0, pad_x=16.0)

    # Card 3: Untimed Text Fallback
    c3x = x0 + 2 * (cw + gap)
    cinema.draw_glass_card(c, c3x, cy, cw, ch, radius=36.0, dark=True, shadow_strength=1.14, emerald_rim=0.78 if unt_ok else 0.14)
    surfaces.draw_pill(c, c3x + 32, cy + 36, "UNTIMED TEXT FALLBACK", bg_color=tokens.argb("#231A44" if unt_ok else "#1A1B24", 0.96), text_color=tokens.argb("#DDD6FE", 1.0), border_color=tokens.argb("#A78BFA", 0.72 if unt_ok else 0.30), size=14.0, height=34.0, pad_x=16.0, dot_color=tokens.argb("#A78BFA", 1.0))
    typography.draw_text(c, "Always Readable", c3x + 32, cy + 120, 34.0, tokens.argb("#FFFFFF", 1.0), tokens.FONT_BOLD, tracking=-0.024, center_y=True)
    typography.draw_text(c, "Works even without timestamps", c3x + 32, cy + 168, 18.5, tokens.argb("#A5BEB4", 0.92), tokens.FONT_REGULAR, center_y=True)
    typography.draw_text(c, "using smooth lyric scrolling.", c3x + 32, cy + 196, 18.5, tokens.argb("#A5BEB4", 0.92), tokens.FONT_REGULAR, center_y=True)

    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(c3x + 32, cy + 244, cw - 64, 240), 24, 24), sk.Paint(AntiAlias=True, Color=tokens.argb("#110E1F", 0.95)))
    u_lines = ["The city settles into blue", "A little light comes drifting through", "We take the long way home tonight", "And keep the quiet in our sight"]
    uy = cy + 286.0
    for idx_u, ul in enumerate(u_lines):
        hi = unt_ok and idx_u == 1
        typography.draw_text(c, ul, c3x + 56, uy, 19.0, tokens.argb("#FFFFFF" if hi else "#A8A2C6", 1.0 if hi else 0.72), tokens.FONT_BOLD if hi else tokens.FONT_REGULAR, center_y=True)
        uy += 50.0
    surfaces.draw_pill(c, c3x + 32, cy + 528, "Plain .txt / Untimed .lrc Ready", bg_color=tokens.argb("#231A44", 0.95), text_color=tokens.argb("#DDD6FE", 1.0), border_color=tokens.argb("#A78BFA", 0.48), size=15.0, height=40.0, pad_x=16.0)

    rgb = surface.to_rgb()
    for hf, hx, hc in ((F_FIX_ENC, c1x, "#34D399"), (F_FIX_ALBUM, c2x, "#60A5FA"), (F_FIX_UNTIMED, c3x, "#A78BFA")):
        if hf <= frame <= hf + 20:
            u = (frame - hf) / 20.0
            rgb = transitions.emerald_contact_spill(rgb, (round(hx), round(cy), round(hx + cw), round(cy + ch)), math.sin(math.pi * u) * 0.80, color_hex=hc, radius=32.0, corner_radius=36.0)
    return rgb


# ── Act 3 (f510..1012): 'Why Did Lyrics Stop?' 5-Check OEM Health Troubleshooter! ──
def _render_act3_oem_health(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    fix1 = frame >= F_OEM_FIX_1
    fix2 = frame >= F_OEM_FIX_2
    all_ready = fix1 and fix2
    local_t = max(0.0, t - F_T2_HIT / FPS)
    orbs = [
        (560.0 + 40.0 * math.sin(local_t * 1.0), 480.0, 780.0, "#105A44" if all_ready else "#463112", 0.58),
        (1460.0, 320.0, 620.0, "#15325A", 0.40),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    # Sculptural obsidian Android phone on LEFT showing live uninterrupted lyrics!
    cinema._draw_phone_shell_with_custom_overlay(
        c, 456.0, 540.0, w=416.0, h=890.0,
        overlay_x_rel=14.0, overlay_y_rel=122.0, overlay_w=364.0, overlay_h=126.0,
        overlay_kwargs=dict(
            bg_hex="#0F201C", bg_opacity=0.94, show_border=True,
            border_hex="#34D399" if all_ready else "#F59E0B",
            text_hex="#EAFFF5", font_size=18.0, alignment="left", show_progress=True,
        ),
        t=t,
    )

    # Right authentic 'Why did lyrics stop?' 5-Check OEM Health Troubleshooter!
    rx = 768.0
    p_in = st.arrive(t, F_T2_HIT / FPS, (F_T2_HIT + 18) / FPS)
    if all_ready:
        typography.draw_two_tone_headline(
            c, "Rock-solid on", "every Android.", rx + 496.0, 128.0, 66.0,
            tokens.argb("#FFFFFF", 1.0), tokens.argb("#6EE7B7", 1.0), tokens.FONT_BOLD, tracking=-0.036,
        )
    else:
        typography.draw_two_tone_headline(
            c, "Why did lyrics", "stop?", rx + 496.0, 128.0 + 12.0 * (1.0 - p_in), 66.0,
            tokens.argb("#FCD34D", p_in), tokens.argb("#FFFFFF", p_in), tokens.FONT_BOLD, tracking=-0.036,
        )

    card_w, card_h = 1004.0, 742.0
    card_x, card_y = rx, 198.0 + 16.0 * (1.0 - p_in)
    cinema.draw_glass_card(c, card_x, card_y, card_w, card_h, radius=38.0, dark=True, shadow_strength=1.18, emerald_rim=0.88 if all_ready else 0.22)

    # Header bar inside Troubleshooter card
    typography.draw_text(c, "Health Troubleshooter", card_x + 40, card_y + 48, 28.0, tokens.argb("#FFFFFF", 0.98), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(c, "5-check live diagnostic  ·  Play-safe Android system deep links", card_x + 40, card_y + 78, 16.0, tokens.argb("#8DA89E", 0.90), tokens.FONT_REGULAR, center_y=True)

    score = 5 if all_ready else (4 if fix1 else 3)
    sc_lbl = f"{score} / 5  All Systems Ready   " if all_ready else f"{score} / 5  Checks Passed"
    sc_adv, _ = typography.measure_text(sc_lbl, 17.5, tokens.FONT_BOLD)
    sc_r = surfaces.draw_pill(
        c, card_x + card_w - 40 - (sc_adv + 48.0), card_y + 38, sc_lbl,
        bg_color=tokens.argb("#0E3D2E" if all_ready else "#44280D", 0.98),
        text_color=tokens.argb("#6EE7B7" if all_ready else "#FCD34D", 1.0),
        border_color=tokens.argb("#34D399" if all_ready else "#F59E0B", 0.80),
        size=17.5, height=44.0, pad_x=20.0,
    )
    if all_ready:
        cinema.draw_checkmark(c, sc_r[2] - 20.0, card_y + 60.0, 13.0, tokens.argb("#34D399", 1.0), stroke=2.8)

    c.drawLine(card_x + 36, card_y + 108, card_x + card_w - 36, card_y + 108, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.3))

    checks = [
        ("Notification Access", "Reads active track metadata from any music player", True, "READY"),
        ("Floating Overlay Permission", "Allows translucent lyrics over other apps", True, "READY"),
        ("Media Session Active", "Live playback controller detected", True, "READY"),
        ("Xiaomi / Samsung Battery Survival", "Unrestricted background execution · Zero OEM kill", fix1, "PROTECTED" if fix1 else "FIX IN 1 TAP ->"),
        ("Background Autostart", "Keeps lyric service alive across standby & sleep", fix2, "PROTECTED" if fix2 else "FIX IN 1 TAP ->"),
    ]

    ry = card_y + 132.0
    fix_rects: dict[int, tuple[int, int, int, int]] = {}
    for idx, (title, sub, ok, badge) in enumerate(checks):
        rh = 104.0
        bg_c = "#0E2A22" if ok else "#38220B"
        bd_c = "#34D399" if ok else "#F59E0B"
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(card_x + 36, ry, card_w - 72, rh - 14), 22.0, 22.0), sk.Paint(AntiAlias=True, Color=tokens.argb(bg_c, 0.88)))
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(card_x + 36, ry, card_w - 72, rh - 14), 22.0, 22.0), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.6, Color=tokens.argb(bd_c, 0.55 if ok else 0.78)))

        # Left traffic-light indicator circle
        c.drawCircle(card_x + 76, ry + 45, 16.0, sk.Paint(AntiAlias=True, Color=tokens.argb("#10A37F" if ok else "#F59E0B", 0.96)))
        if ok:
            cinema.draw_checkmark(c, card_x + 76, ry + 45, 11.5, tokens.argb("#FFFFFF", 1.0), stroke=2.6)
        else:
            typography.draw_text(c, "!", card_x + 76, ry + 45, 18.0, tokens.argb("#1B1206", 1.0), tokens.FONT_BOLD, align=0.5, center_y=True)

        typography.draw_text(c, title, card_x + 112, ry + 33, 22.5, tokens.argb("#F4FBF8", 1.0), tokens.FONT_BOLD, center_y=True)
        typography.draw_text(c, sub, card_x + 112, ry + 61, 15.5, tokens.argb("#9AC0B2" if ok else "#FCD34D", 0.92), tokens.FONT_REGULAR, center_y=True)

        b_adv, _ = typography.measure_text(badge, 15.0, tokens.FONT_BOLD)
        bw = b_adv + 36.0
        surfaces.draw_pill(
            c, card_x + card_w - 56 - bw, ry + 26, badge,
            bg_color=tokens.argb("#104434" if ok else "#5A330F", 0.98),
            text_color=tokens.argb("#6EE7B7" if ok else "#FDE68A", 1.0),
            border_color=tokens.argb(bd_c, 0.78),
            size=15.0, height=38.0, pad_x=18.0,
        )
        fix_rects[idx] = (round(card_x + 36), round(ry), round(card_x + card_w - 36), round(ry + rh - 14))
        ry += rh + 8.0

    rgb = surface.to_rgb()
    if F_OEM_FIX_1 <= frame <= F_OEM_FIX_1 + 22:
        u = (frame - F_OEM_FIX_1) / 22.0
        rgb = transitions.emerald_contact_spill(rgb, fix_rects[3], math.sin(math.pi * u) * 0.92, radius=30.0, corner_radius=22.0)
    if F_OEM_FIX_2 <= frame <= F_OEM_FIX_2 + 28:
        u = (frame - F_OEM_FIX_2) / 28.0
        rgb = transitions.emerald_contact_spill(rgb, (round(card_x), round(card_y), round(card_x + card_w), round(card_y + card_h)), math.sin(math.pi * u) * 0.88, radius=40.0, corner_radius=38.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 4 (f1020..1200): Sculptural Brand End Mark (2.00s stationary music-only hold!) ──
def _render_act4_finale(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    global _SETTLED_FINALE_RGB
    if frame >= F_SETTLED and _SETTLED_FINALE_RGB is not None:
        return _SETTLED_FINALE_RGB
    rgb = cinema.draw_sculptural_finale(
        surface, t, t_land=F_FINALE_LAND / FPS, t_settled=F_SETTLED / FPS,
        tagline="Your files. Rock-solid on every Android.",
    )
    if frame >= F_SETTLED:
        _SETTLED_FINALE_RGB = rgb.copy()
    return rgb


def scene(t: float, frame: int) -> np.ndarray:
    if frame < F_T1_START:
        return _render_act1_lrc_imprint(_SURF_A, t, frame)
    if frame < F_T1_END:
        p = st.travel(t, F_T1_START / FPS, F_T1_END / FPS, power=1.9)
        return fx.bands(_render_act1_lrc_imprint(_SURF_A, t, frame), _render_act2_bulletproof_import(_SURF_B, t, frame), p, cuts=[260, 540, 820], order=[0.0, 0.25, 0.12, 0.38], lag=0.30, blur=30, direction=1, axis="x")
    if frame < F_T2_START:
        return _render_act2_bulletproof_import(_SURF_A, t, frame)
    if frame < F_T2_END:
        p = st.travel(t, F_T2_START / FPS, F_T2_END / FPS, power=2.1)
        pa = _render_act2_bulletproof_import(_SURF_A, t, frame)
        pb = _render_act3_oem_health(_SURF_B, t, frame)
        pb_3d = transitions.perspective_25d_swing(pb, yaw_deg=14.0 * (1.0 - p), zoom=1.0 + 0.14 * math.sin(math.pi * p), blur_x=16.0 * math.sin(math.pi * p))
        out = fx.split(pa, pb_3d, p, axis="x", pivot=0.5, bend=0.30, roll=0.36)
        if F_T2_HIT <= frame <= F_T2_HIT + 10:
            out = transitions.chromatic_edge_split(out, shift_px=5)
        return out
    if frame < F_T3_START:
        return _render_act3_oem_health(_SURF_A, t, frame)
    if frame < F_T3_END:
        p = st.travel(t, F_T3_START / FPS, F_T3_END / FPS, power=2.0)
        return transitions.converging_shutter_slam(_render_act3_oem_health(_SURF_A, t, frame), _render_act4_finale(_SURF_B, t, frame), p)
    return _render_act4_finale(_SURF_A, t, frame)


def build_audio_plan(work_dir: Path):
    # Clean 1-bar beat-locked extension at 120.0 BPM so the 16.0s resolving crash lands DEAD-ON f1080 (18.00s)
    # and rings out silkily across the 2.00s completely stationary, 100% music-only End Mark hold!
    raw_bed = st.music_cut(
        str(BGM_PATH),
        [(0, 0.0054), (360, 4.0054)],
        seconds=SECONDS,
        fps=FPS,
        overlap=0.025,
    )
    bed = pro_audio.apply_breath_drops(
        raw_bed, FPS,
        drops=[
            (F_T1_START, F_T1_START + 5, 0.25),
            (F_T2_START, F_T2_HIT, 0.22),  # 100ms breath dip into OEM Health Troubleshooter!
        ],
    )
    clips = pro_audio.prepare_elevenlabs_sfx(ELEVENLABS_SFX_DIR, work_dir / "elevenlabs_sfx")
    c_path = lambda k: str(clips[k][0])
    c_hit = lambda k: clips[k][1]
    c_dur = lambda k: clips[k][2]

    # 15 restrained bespoke ElevenLabs SFX cues (0.75/s; ZERO SFX after f810 -> 100% music-only End Mark!)
    cues = [
        st.Cue(c_path("tap_soft"), 10, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -13.0, "Raw .lrc line 1 appears (el-tap-soft)", pan=-0.20),
        st.Cue(c_path("tap_soft"), 26, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -13.2, "Raw .lrc line 3 appears (el-tap-soft)", pan=-0.10),
        st.Cue(c_path("whoosh_short"), F_STAMP_LIB, c_hit("whoosh_short"), 0.0, c_dur("whoosh_short"), -10.6, ".lrc file slides & imprints into Library (el-whoosh-short)", pan=0.0),
        st.Cue(c_path("sync_lock"), F_STAMP_LIB + 24, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -9.6, "Local Lyrics Library imported ✓ (el-sync-lock)", pan=0.22),
        st.Cue(c_path("whoosh_fast"), F_T1_START + 5, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.6, "fx.bands onto warm paper Local Import cards (el-whoosh-fast)", pan=0.0),
        st.Cue(c_path("sync_lock"), F_FIX_ENC, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -9.8, "Auto-Encoding Repair fixes mojibake -> clean CJK (el-sync-lock)", pan=-0.28),
        st.Cue(c_path("tap_soft"), F_FIX_ALBUM, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -11.4, "Album-Aware Track Matching locks Studio edition (el-tap-soft)", pan=0.0),
        st.Cue(c_path("shutter_snap"), F_FIX_UNTIMED, c_hit("shutter_snap"), 0.0, c_dur("shutter_snap"), -10.4, "Untimed Text Fallback ready (el-shutter-snap)", pan=0.28),
        st.Cue(c_path("whoosh_fast"), F_T2_HIT, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.4, "fx.split + 2.5D swing into OEM Health Troubleshooter (el-whoosh-fast)", pan=0.0),
        st.Cue(c_path("tap_soft"), F_T2_END + 16, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.6, "Troubleshooter diagnostic scan complete (el-tap-soft)", pan=0.20),
        st.Cue(c_path("sync_lock"), F_OEM_FIX_1, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -9.0, "Xiaomi / Samsung Battery Survival fixed -> Green! (el-sync-lock)", pan=0.18),
        st.Cue(c_path("drop_impact"), F_OEM_FIX_2, c_hit("drop_impact"), 0.0, c_dur("drop_impact"), -9.4, "Background Autostart fixed -> 5/5 All Systems Ready ✓ (el-drop-impact)", pan=0.18),
        st.Cue(c_path("shutter_snap"), F_OEM_FIX_2 + 2, c_hit("shutter_snap"), 0.0, c_dur("shutter_snap"), -10.2, "5/5 Emerald lock confirmation (el-shutter-snap)", pan=0.18),
        # Final 6.5s (including entire 3.0s End Mark + 2.00s hold): 100% MUSIC ONLY!
    ]
    ducks = [
        (F_STAMP_LIB + 24, 0.03, 0.10, 2.0),
        (F_T1_START + 5, 0.03, 0.10, 2.2),
        (F_FIX_ENC, 0.03, 0.10, 2.0),
        (F_T2_HIT, 0.03, 0.11, 2.4),
        (F_OEM_FIX_1, 0.03, 0.10, 2.2),
        (F_OEM_FIX_2, 0.03, 0.12, 2.8),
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
    cv2.putText(sheet, f"Floating Lyrics 05-local-lrc-oem | 120.0 BPM ElevenLabs BGM+SFX | 1920x1080@60 | {SECONDS:.2f}s", (pad + 4, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.70, (235, 245, 240), 2, cv2.LINE_AA)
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
    parser = argparse.ArgumentParser(description="Build Floating Lyrics 05-local-lrc-oem (V8 Cinema)")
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

    cuts = sorted(set([F_STAMP_LIB, F_T1_START, F_T1_END, F_FIX_ENC, F_FIX_ALBUM, F_FIX_UNTIMED, F_T2_START, F_T2_END, F_OEM_FIX_1, F_OEM_FIX_2, F_T3_START, F_T3_END]))
    pic_mp4 = work_dir / "picture.mp4"
    if not args.audio_only:
        if pic_mp4.exists():
            pic_mp4.unlink()
        print(f"Rendering 05-local-lrc-oem ({TOTAL_FRAMES} frames @ 1920x1080 60fps Rec.709)...")
        st.render(scene, str(pic_mp4), SECONDS, fps=FPS, cuts=cuts, samples=1, crf=16, threads=4)

    final_mp4 = out_dir / "floating-lyrics-local-lrc-oem-1080p60.mp4"
    if final_mp4.exists():
        final_mp4.unlink()
    bed, cues, ducks = build_audio_plan(work_dir)
    st.finish(str(pic_mp4), str(final_mp4), SECONDS, FPS, bed=bed, cues=cues, ducks=ducks, fade=0.30, lufs=-14.3, log=str(work_dir / "cues.json"))
    matches = st.sync_cues(str(final_mp4), cues, fps=FPS)
    (work_dir / "matches.json").write_text(json.dumps(matches, indent=2), encoding="utf-8")
    save_stills(out_dir)
    save_contact_sheet(final_mp4, out_dir / "contact-sheet.png")
    print(f"05-local-lrc-oem complete: {final_mp4}")


if __name__ == "__main__":
    main()
