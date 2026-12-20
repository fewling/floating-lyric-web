"""Floating Lyrics — Film 03: Built-in AI Translation (03-ai-translation)
1920x1080 @ 60fps progressive Rec.709 H.264 MP4 + 48kHz stereo AAC | 21.70s | 121.95 BPM.

V8 Cinema + Match-Cut Arc (ElevenLabs Music v2.5 + Shared Bespoke ElevenLabs SFX v3 Pack):
  - Hook (0.00-2.95s): Nocturnal studio rapid beat-locked 3-script exact-baseline stack cycling
    JA ('夜風が窓を叩く') -> KO ('밤하늘 아래 불빛이 번져') -> ZH ('星光落進窗邊') with 'Sing every language.'
  - Signature Glass-Prism Beam (2.95-7.38s): Vertical emerald optical scanner beam sweeps L->R
    across Japanese with stereo L->R panned SFX, blooming fluent English AI translation live underneath.
  - Chromatic fx.Transfer Morph (7.38-11.65s): Explosive ink-particle morph on exact baseline into
    Korean Hangul -> English, then crisp shimmer into Traditional Chinese -> English.
  - Real Android Overlay Modes & Languages (11.81-15.75s, Bar 7 Chorus Lift!): fx.bands polarity slam
    into sculptural Android phone toggling live Stacked <-> Side-by-Side layout + Preferred Language
    picker (English · 繁體中文 · 日本語 · 한국어 · Español).
  - Instant Speed & Privacy Guarantee (15.92-18.58s): Bright studio-paper split proof:
    'Shared Instant Cache' (public catalog loads in ms) + 'Private Local .lrc Protected' (stays private).
    ZERO Pro subscription pricing, ZERO BYOK, ZERO Offline Pronunciation!
  - Sculptural End Mark (18.70-21.70s): Converging shutter slam -> optically centered mark +
    2.00s completely stationary, 100% music-only resolving chord hold.

Usage:
    python films/03-ai-translation/build.py --stills-only
    python films/03-ai-translation/build.py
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
import stage as st  # noqa: E402

# ── Exact Beat Grid: ElevenLabs Music v2.5 (121.95 BPM, b0=0.0038s, 21.70s) ──
BPM = 121.95
BEAT_ZERO_S = 0.0038
SECONDS = 21.70
FPS = tokens.FPS
TOTAL_FRAMES = round(SECONDS * FPS)  # 1302 frames

BGM_PATH = FILM_DIR / "audio" / "downloads" / "03-ai-translation-122bpm.mp3"
ELEVENLABS_SFX_DIR = FILMS_ROOT / "shared" / "audio" / "elevenlabs-sfx"

# Exact beat-locked frame anchors (1 beat = 29.52f, 1 bar = 118.08f)
F_HOOK_KO = 59          # 0.98s (Beat 2): JA -> KO stack flip
F_HOOK_ZH = 118         # 1.97s (Beat 4): KO -> ZH stack flip
F_PRISM_SCENE = 177     # 2.95s (Beat 6): Lock onto Japanese for prism beam
F_BEAM_START = 207      # 3.45s (Beat 7): Luminous emerald prism beam launches L->R!
F_BEAM_END = 295        # 4.92s (Beat 10): Full English translation bloomed underneath
F_MORPH_KR = 443        # 7.38s (Beat 15): Chromatic fx.Transfer JA -> KO!
F_MORPH_ZH = 576        # 9.60s (Beat 19.5): Crisp fx.Transfer KO -> ZH!
F_T1_START = 703        # 11.72s: 100ms breath dip + fx.bands DEAD-ON Bar 7 Chorus Lift!
F_BAR7_HIT = 709        # 11.82s (Bar 7 / Beat 24): Chorus lift slams sculptural Android phone!
F_T1_END = 716
F_MODE_SIDE = 827       # 13.78s (Beat 28): Live Stacked -> Side-by-Side toggle!
F_T2_START = 945        # 15.75s (Beat 32): Vertical whip slam onto bright studio paper
F_T2_END = 957
F_CACHE_HIT = 994       # 16.57s: Shared Instant Cache '18 ms' badge locks
F_PRIV_LOCK = 1034      # 17.23s: Private Local .lrc shield locks (final SFX cue!)
F_T3_START = 1115       # 18.58s: Converging shutter slam dead-on Beat 38!
F_FINALE_LAND = 1122    # 18.70s (Beat 38): Sculptural End Mark punches out
F_T3_END = 1130
F_SETTLED = 1182        # 19.70s -> 2.00s completely stationary, 100% music-only hold!

HERO_STILLS = [
    ("01-3script-hook-zh", 148),
    ("02-jp-prism-beam", 252),
    ("03-kr-ink-morph", 518),
    ("04-android-side-by-side", 884),
    ("05-cache-and-privacy", 1072),
    ("06-end-mark", 1262),
]

_SURF_A = surfaces.make_surface()
_SURF_B = surfaces.make_surface()
_SETTLED_FINALE_RGB: np.ndarray | None = None


def _rasterize_mask(text: str, size: float, font_path: str, cw: int, ch: int, cx: float, cy: float, tracking: float = -0.02) -> np.ndarray:
    return cinema._rasterize_text_alpha(text, size, font_path, cw, ch, cx, cy, align=0.5, tracking=tracking)


@lru_cache(maxsize=1)
def _build_tri_script_transfers() -> dict[str, object]:
    """Build exact-baseline JA -> KO -> ZH ink-particle fx.Transfer maps with crisp native CJK fonts."""
    cw, ch = 1520, 440
    ox = (tokens.WIDTH - cw) // 2
    oy = 290

    m_jp = _rasterize_mask("夜風が窓を叩く", 104.0, tokens.FONT_JP_BOLD, cw, ch, cw / 2.0, 126.0, tracking=0.01)
    m_kr = _rasterize_mask("밤하늘 아래 불빛이 번져", 90.0, tokens.FONT_KR_BOLD, cw, ch, cw / 2.0, 126.0, tracking=-0.01)
    m_zh = _rasterize_mask("星光落進窗邊", 106.0, tokens.FONT_ZH_BOLD, cw, ch, cw / 2.0, 126.0, tracking=0.04)

    m_jp_en = _rasterize_mask("A night breeze taps the glass", 44.0, tokens.FONT_ITALIC, cw, ch, cw / 2.0, 294.0, tracking=-0.01)
    m_kr_en = _rasterize_mask("Beneath the night sky, city lights bloom", 44.0, tokens.FONT_ITALIC, cw, ch, cw / 2.0, 294.0, tracking=-0.01)
    m_zh_en = _rasterize_mask("Starlight spills beside the window", 44.0, tokens.FONT_ITALIC, cw, ch, cw / 2.0, 294.0, tracking=-0.01)

    return {
        "origin": (ox, oy),
        "m_jp": m_jp, "m_kr": m_kr, "m_zh": m_zh,
        "m_jp_en": m_jp_en, "m_kr_en": m_kr_en, "m_zh_en": m_zh_en,
        "t_jp_kr": fx.Transfer(m_jp, m_kr, count=4200, seed=17, stagger=0.22, bend=(0, 26), spread=7),
        "t_jp_kr_en": fx.Transfer(m_jp_en, m_kr_en, count=3000, seed=29, stagger=0.20, bend=(0, 18), spread=5),
        "t_kr_zh": fx.Transfer(m_kr, m_zh, count=4200, seed=41, stagger=0.22, bend=(0, -24), spread=7),
        "t_kr_zh_en": fx.Transfer(m_kr_en, m_zh_en, count=3000, seed=53, stagger=0.20, bend=(0, -16), spread=5),
    }


def build_edit_manifest() -> list[dict]:
    return [
        {
            "frame": 0, "kind": "copy",
            "label": "Nocturnal 3-script exact-baseline stack cycles JA -> KO -> ZH with 'Sing every language.' hook",
            "line": "Sing every language.", "role": "promise",
            "feature": "Multilingual Lyric Recognition", "motion": "snap",
            "carry": "Japanese, Korean, and Traditional Chinese locking on exact baseline",
            "readable": 12, "read_until": F_PRISM_SCENE - 2, "sample": 148,
        },
        {
            "frame": F_PRISM_SCENE, "kind": "action",
            "label": "Vertical emerald glass-prism laser sweeps L->R across Japanese revealing fluent English AI translation live",
            "line": "Built-in AI translation. Zero setup.", "role": "proof",
            "feature": "Built-in AI Translation", "motion": "matchcut",
            "carry": "luminous emerald scanner beam revealing bilingual lyric underneath",
            "readable": F_BEAM_START + 24, "read_until": F_MORPH_KR - 2, "sample": 252,
        },
        {
            "frame": F_MORPH_KR, "kind": "result",
            "label": "Explosive chromatic fx.Transfer ink-particle morph transforms JA -> KO -> ZH with instant English translations",
            "line": "Understand every line as it plays.", "role": "proof",
            "feature": "Live Cross-Script AI Translation", "motion": "erupt",
            "carry": "ink particles reforming directly into Korean Hangul and Traditional Chinese",
            "readable": F_MORPH_KR + 26, "read_until": F_T1_START - 2, "sample": 518,
        },
        {
            "frame": F_T1_START, "kind": "product",
            "label": "Bar 7 chorus slam into sculptural Android phone toggling live Stacked <-> Side-by-Side overlay & Preferred Language picker",
            "line": "Stacked or Side-by-Side.", "role": "proof",
            "feature": "Translation Display Modes & Language Picker", "motion": "bands",
            "carry": "live bilingual overlay reflowing inside floating Android window",
            "readable": F_T1_END + 6, "read_until": F_T2_START - 2, "sample": 884,
        },
        {
            "frame": F_T2_START, "kind": "result",
            "label": "Bright studio-paper architectural proof: Shared Instant Cache for public songs + Private Local .lrc files stay private",
            "line": "Instant speed. Private files.", "role": "proof",
            "feature": "Shared Instant Cache & Private Local .lrc Protection", "motion": "whip",
            "carry": "18ms shared cache hit paired with private local .lrc shield",
            "readable": F_T2_END + 8, "read_until": F_T3_START - 2, "sample": 1072,
        },
        {
            "frame": F_T3_START, "kind": "brand",
            "label": "Converging shutter slam reveals sculptural Floating Lyrics End Mark with 2.00s 100% music-only hold",
            "line": "Every language. Built right in.", "role": "lockup",
            "motion": "slam", "carry": "converging shutters collapsing onto optically centered mark",
            "readable": F_T3_END + 18, "read_until": TOTAL_FRAMES, "sample": 1262,
        },
    ]


# ── Act 1 (f0..176): Rapid Beat-Locked 3-Script Baseline Hook (JA -> KO -> ZH) ──
def _render_act1_3script_hook(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    idx = 2 if frame >= F_HOOK_ZH else (1 if frame >= F_HOOK_KO else 0)
    orbs_cols = ["#105A44", "#154A6A", "#2C2E6B"]
    orbs = [
        (960.0 + 140.0 * math.sin(t * 2.0), 460.0, 840.0, orbs_cols[idx], 0.60),
        (520.0, 260.0, 560.0, "#143554", 0.40),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1413", base_bot="#060A0A", orbs=orbs)
    c = surface.canvas

    h_in = st.arrive(t, 0.0, 0.18)
    typography.draw_two_tone_headline(
        c, "Sing", "every language.", tokens.WIDTH / 2.0, 224.0 + 10.0 * (1.0 - h_in), 84.0,
        tokens.argb("#FFFFFF", h_in), tokens.argb("#6EE7B7", h_in), tokens.FONT_BOLD, tracking=-0.038,
    )

    scripts = [
        (0, "夜風が窓を叩く", tokens.FONT_JP_BOLD, 114.0, "JA  ·  Japanese", "#34D399", "#0E3C2D", "#A7F3D0"),
        (F_HOOK_KO, "밤하늘 아래 불빛이 번져", tokens.FONT_KR_BOLD, 98.0, "KO  ·  Korean", "#60A5FA", "#122A44", "#BFDBFE"),
        (F_HOOK_ZH, "星光落進窗邊", tokens.FONT_ZH_BOLD, 116.0, "ZH  ·  Traditional Chinese", "#A78BFA", "#231A44", "#DDD6FE"),
    ]
    f_start, txt, font_p, sz, pill_lbl, col, bg, fg = scripts[idx]
    p_s = st.arrive(t, f_start / FPS, (f_start + 12) / FPS)
    sc = 1.08 - 0.08 * p_s

    c.save()
    c.translate(tokens.WIDTH / 2.0, 526.0)
    c.scale(sc, sc)
    typography.draw_text(
        c, txt, 0.0, 0.0, sz, tokens.argb("#F5FFF9", p_s), font_p,
        align=0.5, tracking=0.02, center_y=True, blur_sigma=4.0 * (1.0 - p_s),
    )
    c.restore()

    # Exact baseline underline accent + 3 script indicator pills
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(440, 626, 1480, 632), 3.0, 3.0),
        sk.Paint(AntiAlias=True, Color=tokens.argb(col, 0.72)),
    )

    # Bottom 3-script switcher row highlighting active script
    labels = [("JA  ·  日本語", tokens.FONT_JP_BOLD, "#34D399"), ("KO  ·  한국어", tokens.FONT_KR_BOLD, "#60A5FA"), ("ZH  ·  繁體中文", tokens.FONT_ZH_BOLD, "#A78BFA")]
    pill_ws = [typography.measure_text(lb, 18.0, fp)[0] + 54.0 for lb, fp, _ in labels]
    total_w = sum(pill_ws) + 28.0 * 2
    px = (tokens.WIDTH - total_w) / 2.0
    for i, ((lb, fp, cl), pw) in enumerate(zip(labels, pill_ws)):
        sel = i == idx
        rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(px, 686.0, pw, 48.0), 24.0, 24.0)
        c.drawRRect(rr, sk.Paint(AntiAlias=True, Color=tokens.argb("#12362A" if sel else "#121C1A", 0.94)))
        c.drawRRect(rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8 if sel else 1.1, Color=tokens.argb(cl if sel else "#FFFFFF", 0.85 if sel else 0.14)))
        c.drawCircle(px + 20.0, 710.0, 5.0, sk.Paint(AntiAlias=True, Color=tokens.argb(cl, 1.0 if sel else 0.35)))
        typography.draw_text(c, lb, px + 34.0, 710.0, 18.0, tokens.argb("#FFFFFF" if sel else "#8DA49B", 1.0), fp, center_y=True)
        px += pw + 28.0

    rgb = surface.to_rgb()
    if f_start <= frame <= f_start + 8 and frame > 0:
        rgb = transitions.chromatic_edge_split(rgb, shift_px=round(5.0 * math.sin(math.pi * (frame - f_start) / 8.0)))
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 2 (f177..442): Signature Glass-Prism Beam Sweeping JA -> EN ──
def _render_act2_prism_jp(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    local_t = max(0.0, t - F_PRISM_SCENE / FPS)
    orbs = [
        (960.0 + 130.0 * math.sin(local_t * 1.1), 420.0, 820.0, "#105844", 0.58),
        (1440.0, 760.0, 640.0, "#1A3260", 0.46),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0C1715", base_bot="#070C0C", orbs=orbs)
    c = surface.canvas

    typography.draw_two_tone_headline(
        c, "Built-in AI translation.", "Zero setup.", tokens.WIDTH / 2.0, 140.0, 62.0,
        tokens.argb("#FFFFFF", 1.0), tokens.argb("#6EE7B7", 1.0), tokens.FONT_BOLD, tracking=-0.036,
    )
    lbl = "JA  ->  EN   ·   Built-in AI Translation"
    l_adv, _ = typography.measure_text(lbl, 16.5, tokens.FONT_SEMIBOLD)
    surfaces.draw_pill(
        c, (tokens.WIDTH - (l_adv + 54.0)) / 2.0, 200.0, lbl,
        bg_color=tokens.argb("#10352A", 0.94), text_color=tokens.argb("#A7F3D0", 1.0),
        border_color=tokens.argb("#34D399", 0.62), size=16.5, height=38.0, pad_x=20.0,
        dot_color=tokens.argb("#34D399", 1.0),
    )

    bar_rect = (320, 496, 1600, 504)
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(*bar_rect), 4.0, 4.0), sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.52)))

    # Bottom 3 clean feature pills (NO PRO / NO BYOK / NO Offline Pronunciation!)
    pills = [
        ("Built-in AI Translation", "#103A2D", "#7AE5BA", "#34D399"),
        ("Zero API Keys Needed", "#143734", "#C8F5E3", "#6EE7B7"),
        ("Fluent Natural Phrasing", "#172A42", "#93C5FD", "#60A5FA"),
    ]
    p_in = st.arrive(t, (F_BEAM_START + 20) / FPS, (F_BEAM_START + 46) / FPS) if frame >= F_BEAM_START + 20 else 0.0
    if p_in > 0.01:
        pws = [typography.measure_text(lb, 17.5, tokens.FONT_SEMIBOLD)[0] + 56.0 for lb, _, _, _ in pills]
        px = (tokens.WIDTH - (sum(pws) + 20.0 * 2)) / 2.0
        for (lb, bg, fg, bd), pw in zip(pills, pws):
            surfaces.draw_pill(c, px, 766.0 + 14.0 * (1.0 - p_in), lb, bg_color=tokens.argb(bg, 0.94 * p_in), text_color=tokens.argb(fg, p_in), border_color=tokens.argb(bd, 0.62 * p_in), size=17.5, height=44.0, pad_x=20.0, dot_color=tokens.argb(bd, p_in))
            px += pw + 20.0

    rgb = surface.to_rgb()
    tri = _build_tri_script_transfers()
    ox, oy = tri["origin"]
    rgb = cinema.composite_ink_mask(rgb, tri["m_jp"], (ox, oy), "#F5FFF9", alpha=1.0)

    # Reveal English translation cleanly strictly to the LEFT of the L->R glass prism beam!
    if frame >= F_BEAM_START:
        if frame < F_BEAM_END:
            u = st.travel(t, F_BEAM_START / FPS, F_BEAM_END / FPS, power=1.22)
            beam_x = st.mix(120.0, 1840.0, u)
            xx = np.arange(tri["m_jp_en"].shape[1], dtype=np.float32)[None, :] + ox
            reveal = np.clip((beam_x - xx) / 36.0, 0.0, 1.0)
            rgb = cinema.composite_ink_mask(rgb, tri["m_jp_en"] * reveal, (ox, oy), "#A7F3D0", alpha=0.98)
            beam_int = 1.18 * (math.sin(math.pi * min(1.0, max(0.05, u))) ** 0.42)
            rgb = cinema.apply_glass_prism_beam(rgb, beam_x, y_top=240, y_bot=740, intensity=beam_int)
        else:
            rgb = cinema.composite_ink_mask(rgb, tri["m_jp_en"], (ox, oy), "#A7F3D0", alpha=0.98)

    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 3 (f443..702): Chromatic fx.Transfer Ink Morph (JA -> KO -> ZH!) ──
def _render_act3_ink_morph(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    is_zh = frame >= F_MORPH_ZH
    local_t = max(0.0, t - F_MORPH_KR / FPS)
    orbs = [
        (960.0 + 130.0 * math.sin(local_t * 1.1), 410.0, 820.0, "#2A2C6B" if is_zh else "#144A68", 0.58),
        (1460.0 - 90.0 * math.cos(local_t * 0.9), 760.0, 680.0, "#105844", 0.48),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0C1715", base_bot="#070C0C", orbs=orbs)
    c = surface.canvas

    typography.draw_two_tone_headline(
        c, "Understand every line", "as it plays.", tokens.WIDTH / 2.0, 140.0, 62.0,
        tokens.argb("#FFFFFF", 1.0), tokens.argb("#6EE7B7", 1.0), tokens.FONT_BOLD, tracking=-0.036,
    )
    if is_zh:
        lbl, col, bg, fg = "ZH  ->  EN   ·   Built-in AI Translation", "#A78BFA", "#231A44", "#DDD6FE"
    else:
        lbl, col, bg, fg = "KO  ->  EN   ·   Built-in AI Translation", "#60A5FA", "#132942", "#BFDBFE"
    l_adv, _ = typography.measure_text(lbl, 16.5, tokens.FONT_SEMIBOLD)
    surfaces.draw_pill(
        c, (tokens.WIDTH - (l_adv + 54.0)) / 2.0, 200.0, lbl,
        bg_color=tokens.argb(bg, 0.94), text_color=tokens.argb(fg, 1.0),
        border_color=tokens.argb(col, 0.62), size=16.5, height=38.0, pad_x=20.0, dot_color=tokens.argb(col, 1.0),
    )

    bar_rect = (320, 496, 1600, 504)
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(*bar_rect), 4.0, 4.0), sk.Paint(AntiAlias=True, Color=tokens.argb(col, 0.62)))

    pills = [
        ("Japanese  ·  日本語", tokens.FONT_JP_BOLD, not is_zh and False, "#34D399"),
        ("Korean  ·  한국어", tokens.FONT_KR_BOLD, not is_zh, "#60A5FA"),
        ("Chinese  ·  繁體中文", tokens.FONT_ZH_BOLD, is_zh, "#A78BFA"),
    ]
    pws = [typography.measure_text(lb, 17.5, fp)[0] + 54.0 for lb, fp, _, _ in pills]
    px = (tokens.WIDTH - (sum(pws) + 20.0 * 2)) / 2.0
    for (lb, fp, sel, cl), pw in zip(pills, pws):
        rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(px, 766.0, pw, 44.0), 22.0, 22.0)
        c.drawRRect(rr, sk.Paint(AntiAlias=True, Color=tokens.argb("#172B42" if sel else "#111D1B", 0.94)))
        c.drawRRect(rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8 if sel else 1.1, Color=tokens.argb(cl if sel else "#FFFFFF", 0.85 if sel else 0.14)))
        c.drawCircle(px + 20.0, 788.0, 5.0, sk.Paint(AntiAlias=True, Color=tokens.argb(cl, 1.0 if sel else 0.40)))
        typography.draw_text(c, lb, px + 34.0, 788.0, 17.5, tokens.argb("#FFFFFF" if sel else "#8DA49B", 1.0), fp, center_y=True)
        px += pw + 20.0

    rgb = surface.to_rgb()
    tri = _build_tri_script_transfers()
    ox, oy = tri["origin"]

    if not is_zh:
        mp = st.travel(t, F_MORPH_KR / FPS, (F_MORPH_KR + 32) / FPS, power=1.7)
        cov_m = tri["t_jp_kr"].at(mp, sigma=1.15, gain=1.40) if mp < 1.0 else tri["m_kr"]
        tp = st.travel(t, (F_MORPH_KR + 4) / FPS, (F_MORPH_KR + 36) / FPS, power=1.7)
        cov_t = tri["t_jp_kr_en"].at(tp, sigma=1.12, gain=1.34) if tp < 1.0 else tri["m_kr_en"]
    else:
        mp = st.travel(t, F_MORPH_ZH / FPS, (F_MORPH_ZH + 32) / FPS, power=1.7)
        cov_m = tri["t_kr_zh"].at(mp, sigma=1.15, gain=1.40) if mp < 1.0 else tri["m_zh"]
        tp = st.travel(t, (F_MORPH_ZH + 4) / FPS, (F_MORPH_ZH + 36) / FPS, power=1.7)
        cov_t = tri["t_kr_zh_en"].at(tp, sigma=1.12, gain=1.34) if tp < 1.0 else tri["m_zh_en"]

    rgb = cinema.composite_ink_mask(rgb, cov_m, (ox, oy), "#F5FFF9", alpha=1.0)
    rgb = cinema.composite_ink_mask(rgb, cov_t, (ox, oy), "#A7F3D0", alpha=0.98)

    for mf in (F_MORPH_KR, F_MORPH_ZH):
        if mf + 4 <= frame <= mf + 20:
            rgb = transitions.chromatic_edge_split(rgb, shift_px=round(5.5 * math.sin(math.pi * (frame - (mf + 4)) / 16.0)))
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 4 (f709..944, Bar 7 Chorus Lift!): Android Stacked <-> Side-by-Side + Language Picker ──
def _render_act4_android_modes(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    local_t = max(0.0, t - F_BAR7_HIT / FPS)
    is_side = frame >= F_MODE_SIDE
    orbs = [
        (600.0 + 40.0 * math.sin(local_t * 1.0), 480.0, 780.0, "#125846" if not is_side else "#164A6A", 0.58),
        (1460.0, 320.0, 620.0, "#1E2C58", 0.42),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    # Sculptural Android phone anchored LEFT showing live bilingual floating overlay!
    phone_cx, phone_cy, pw, ph = 520.0, 540.0, 424.0, 906.0
    ov_rect = cinema._draw_phone_shell_with_custom_overlay(
        c, phone_cx, phone_cy, w=pw, h=ph,
        overlay_x_rel=14.0,
        overlay_y_rel=126.0,
        overlay_w=372.0,
        overlay_h=152.0 if not is_side else 118.0,
        overlay_kwargs={
            "bg_hex": "#13221E",
            "bg_opacity": 0.94,
            "show_border": True,
            "border_hex": "#6EE7B7",
            "text_hex": "#E8FFF5",
            "font_size": 18.0 if not is_side else 15.5,
            "alignment": "center",
            "show_millis": False,
            "show_progress": True,
            "show_translation": True,
            "trans_mode": "side_by_side" if is_side else "stacked",
        },
        t=t,
    )

    # Right editorial headline + Display Mode + Preferred Language control card
    rx = 886.0
    p_in = st.arrive(t, F_BAR7_HIT / FPS, (F_BAR7_HIT + 16) / FPS)
    typography.draw_two_tone_headline(
        c, "Stacked or", "Side-by-Side.", rx + 390.0, 176.0 + 12.0 * (1.0 - p_in), 68.0,
        tokens.argb("#FFFFFF", p_in), tokens.argb("#6EE7B7", p_in), tokens.FONT_BOLD, tracking=-0.036,
    )
    typography.draw_text(
        c, "Switch bilingual layout live inside your floating overlay.",
        rx + 390.0, 238.0, 22.0, tokens.argb("#9CB5AA", 0.92 * p_in), tokens.FONT_REGULAR, align=0.5, center_y=True,
    )

    card_w, card_h = 840.0, 610.0
    card_x, card_y = rx, 286.0 + 18.0 * (1.0 - p_in)
    cinema.draw_glass_card(c, card_x, card_y, card_w, card_h, radius=38.0, dark=True, shadow_strength=1.18, emerald_rim=0.45)

    # Section 1: Display Mode selector
    typography.draw_text(c, "Translation Display Mode", card_x + 42, card_y + 54, 24.0, tokens.argb("#FFFFFF", 0.96), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(c, "Reflows the floating window instantly without leaving playback", card_x + 42, card_y + 86, 16.0, tokens.argb("#8DA89E", 0.88), tokens.FONT_REGULAR, center_y=True)

    mode_cards = [
        ("Stacked", "Original line above translation", not is_side, card_x + 42),
        ("Side-by-Side", "Original & translation in two columns", is_side, card_x + 432),
    ]
    for title, desc, sel, mx in mode_cards:
        mw, mh = 366.0, 148.0
        my = card_y + 116.0
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(mx, my, mw, mh), 24.0, 24.0), sk.Paint(AntiAlias=True, Color=tokens.argb("#0E3C2D" if sel else "#15201D", 0.94)))
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(mx, my, mw, mh), 24.0, 24.0), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.2 if sel else 1.2, Color=tokens.argb("#34D399" if sel else "#FFFFFF", 0.88 if sel else 0.14)))
        typography.draw_text(c, title, mx + 26, my + 44, 26.0, tokens.argb("#FFFFFF" if sel else "#A5BAB1", 1.0), tokens.FONT_BOLD, center_y=True)
        typography.draw_text(c, desc, mx + 26, my + 80, 15.5, tokens.argb("#A7F3D0" if sel else "#7C9389", 0.92), tokens.FONT_REGULAR, center_y=True)
        if sel:
            cinema.draw_checkmark(c, mx + mw - 36, my + 44, 15.0, tokens.argb("#34D399", 1.0), stroke=3.0)
        # Mini schematic bar inside mode card
        if title == "Stacked":
            c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(mx + 26, my + 106, 140, 8), 4, 4), sk.Paint(Color=tokens.argb("#FFFFFF", 0.72 if sel else 0.28)))
            c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(mx + 26, my + 120, 190, 7), 3.5, 3.5), sk.Paint(Color=tokens.argb("#6EE7B7", 0.82 if sel else 0.24)))
        else:
            c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(mx + 26, my + 112, 130, 9), 4.5, 4.5), sk.Paint(Color=tokens.argb("#FFFFFF", 0.72 if sel else 0.28)))
            c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(mx + 172, my + 112, 150, 9), 4.5, 4.5), sk.Paint(Color=tokens.argb("#6EE7B7", 0.82 if sel else 0.24)))

    c.drawLine(card_x + 42, card_y + 296, card_x + card_w - 42, card_y + 296, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.3))

    # Section 2: Preferred Language Picker (native CJK + Latin fonts!)
    typography.draw_text(c, "Preferred Translation Language", card_x + 42, card_y + 340, 24.0, tokens.argb("#FFFFFF", 0.96), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(c, "Auto-detects source lyrics and translates into your language", card_x + 42, card_y + 372, 16.0, tokens.argb("#8DA89E", 0.88), tokens.FONT_REGULAR, center_y=True)

    langs = [
        ("English", tokens.FONT_SEMIBOLD, True),
        ("繁體中文", tokens.FONT_ZH_BOLD, False),
        ("日本語", tokens.FONT_JP_BOLD, False),
        ("한국어", tokens.FONT_KR_BOLD, False),
        ("Español", tokens.FONT_SEMIBOLD, False),
    ]
    lx, ly = card_x + 42, card_y + 412
    for idx_l, (lb, fp, sel) in enumerate(langs):
        adv, _ = typography.measure_text(lb, 19.0, fp)
        lw = adv + 46.0
        if lx + lw > card_x + card_w - 36:
            lx = card_x + 42
            ly += 62.0
        rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(lx, ly, lw, 48.0), 24.0, 24.0)
        c.drawRRect(rr, sk.Paint(AntiAlias=True, Color=tokens.argb("#104434" if sel else "#162220", 0.96)))
        c.drawRRect(rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.0 if sel else 1.2, Color=tokens.argb("#34D399" if sel else "#FFFFFF", 0.85 if sel else 0.16)))
        typography.draw_text(c, lb, lx + lw / 2.0, ly + 24.0, 19.0, tokens.argb("#A7F3D0" if sel else "#CBDCD5", 1.0), fp, align=0.5, center_y=True)
        lx += lw + 14.0

    # Clean bottom note (zero PRO / zero BYOK!)
    surfaces.draw_pill(
        c, card_x + 42, card_y + 536, "Built-in AI Translator  ·  Zero API keys or setup",
        bg_color=tokens.argb("#103227", 0.95), text_color=tokens.argb("#6EE7B7", 1.0),
        border_color=tokens.argb("#34D399", 0.55), size=16.5, height=40.0, pad_x=18.0, dot_color=tokens.argb("#34D399", 1.0),
    )

    rgb = surface.to_rgb()
    if F_MODE_SIDE <= frame <= F_MODE_SIDE + 20:
        u = (frame - F_MODE_SIDE) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in ov_rect), math.sin(math.pi * u) * 0.90, radius=30.0, corner_radius=20.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 5 (f957..1114): Instant Speed & Privacy Guarantee (Bright Warm Paper Split Proof!) ──
def _render_act5_cache_privacy(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    cinema.fill_studio_paper(surface)
    c = surface.canvas

    p_in = st.arrive(t, F_T2_END / FPS, (F_T2_END + 16) / FPS)
    typography.draw_two_tone_headline(
        c, "Instant speed.", "Private files.", tokens.WIDTH / 2.0, 148.0 + 12.0 * (1.0 - p_in), 76.0,
        tokens.argb(tokens.INK, p_in), tokens.argb(tokens.BRAND_GREEN, p_in), tokens.FONT_BOLD, tracking=-0.036,
    )
    typography.draw_text(
        c, "Fast shared caching for public songs — strict isolation for your local files.",
        tokens.WIDTH / 2.0, 224.0, 24.0, tokens.argb(tokens.MUTED, 0.94 * p_in), tokens.FONT_REGULAR, align=0.5, center_y=True,
    )

    cw, ch, gap = 744.0, 624.0, 48.0
    x_left = (tokens.WIDTH - (2 * cw + gap)) / 2.0
    x_right = x_left + cw + gap
    cy = 286.0

    hit_on = frame >= F_CACHE_HIT
    priv_on = frame >= F_PRIV_LOCK
    p_l = st.arrive(t, F_T2_END / FPS, (F_T2_END + 18) / FPS)
    p_r = st.arrive(t, (F_T2_END + 8) / FPS, (F_T2_END + 26) / FPS)

    # Left Card: Shared Instant Cache
    c.save()
    c.translate(0, 20.0 * (1.0 - p_l))
    cinema.draw_glass_card(c, x_left, cy, cw, ch, radius=40.0, dark=True, shadow_strength=1.18, emerald_rim=0.82 if hit_on else 0.25)
    surfaces.draw_pill(
        c, x_left + 44, cy + 44, "PUBLIC CATALOG LYRICS",
        bg_color=tokens.argb("#0E3C2D", 0.96), text_color=tokens.argb("#6EE7B7", 1.0),
        border_color=tokens.argb("#34D399", 0.65), size=15.0, height=36.0, pad_x=18.0, dot_color=tokens.argb("#34D399", 1.0),
    )
    typography.draw_text(c, "Shared Instant Cache", x_left + 44, cy + 136, 44.0, tokens.argb("#FFFFFF", 1.0), tokens.FONT_BOLD, tracking=-0.028, center_y=True)
    typography.draw_text(c, "Public catalog songs load in milliseconds", x_left + 44, cy + 194, 22.0, tokens.argb("#A9C4B9", 0.94), tokens.FONT_REGULAR, center_y=True)
    typography.draw_text(c, "with zero repeat wait.", x_left + 44, cy + 226, 22.0, tokens.argb("#A9C4B9", 0.94), tokens.FONT_REGULAR, center_y=True)

    # Latency meter card inside Left Card
    bx, by, bw, bh = x_left + 44, cy + 286, cw - 88, 280.0
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bx, by, bw, bh), 26.0, 26.0), sk.Paint(AntiAlias=True, Color=tokens.argb("#0B1613", 0.94)))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bx, by, bw, bh), 26.0, 26.0), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.4, Color=tokens.argb("#34D399", 0.35)))
    typography.draw_text(c, "夜風が窓を叩く", bx + 28, by + 56, 28.0, tokens.argb("#F5FFF9", 0.98), tokens.FONT_JP_BOLD, center_y=True)
    typography.draw_text(c, "A night breeze taps the glass", bx + 28, by + 98, 21.0, tokens.argb("#6EE7B7", 0.95), tokens.FONT_ITALIC, center_y=True)
    c.drawLine(bx + 28, by + 138, bx + bw - 28, by + 138, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.2))
    ms_txt = "18 ms" if hit_on else "Syncing..."
    typography.draw_text(c, ms_txt, bx + 28, by + 204, 52.0, tokens.argb("#6EE7B7" if hit_on else "#FCD34D", 1.0), tokens.FONT_BOLD, center_y=True, tnum=True)
    if hit_on:
        r_hit = surfaces.draw_pill(
            c, bx + bw - 220, by + 180, "Instant hit   ",
            bg_color=tokens.argb("#0E3D2E", 0.98), text_color=tokens.argb("#6EE7B7", 1.0),
            border_color=tokens.argb("#34D399", 0.80), size=19.0, height=48.0, pad_x=22.0,
        )
        cinema.draw_checkmark(c, r_hit[2] - 22, by + 204, 14.0, tokens.argb("#34D399", 1.0), stroke=2.8)
    c.restore()

    # Right Card: Private Local .lrc Protected
    c.save()
    c.translate(0, 20.0 * (1.0 - p_r))
    cinema.draw_glass_card(c, x_right, cy, cw, ch, radius=40.0, dark=True, shadow_strength=1.18, emerald_rim=0.22)
    if priv_on:
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x_right, cy, cw, ch), 40.0, 40.0), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.2, Color=tokens.argb("#60A5FA", 0.78)))
    surfaces.draw_pill(
        c, x_right + 44, cy + 44, "YOUR LOCAL LIBRARY",
        bg_color=tokens.argb("#132842", 0.96), text_color=tokens.argb("#93C5FD", 1.0),
        border_color=tokens.argb("#60A5FA", 0.65), size=15.0, height=36.0, pad_x=18.0, dot_color=tokens.argb("#60A5FA", 1.0),
    )
    typography.draw_text(c, "Private Local .lrc", x_right + 44, cy + 136, 44.0, tokens.argb("#FFFFFF", 1.0), tokens.FONT_BOLD, tracking=-0.028, center_y=True)
    typography.draw_text(c, "Your local .lrc files stay private and", x_right + 44, cy + 194, 22.0, tokens.argb("#B6C8DF", 0.94), tokens.FONT_REGULAR, center_y=True)
    typography.draw_text(c, "never enter the shared cache.", x_right + 44, cy + 226, 22.0, tokens.argb("#B6C8DF", 0.94), tokens.FONT_REGULAR, center_y=True)

    # Privacy shield proof box inside Right Card
    rx_b, ry_b = x_right + 44, cy + 286
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx_b, ry_b, bw, bh), 26.0, 26.0), sk.Paint(AntiAlias=True, Color=tokens.argb("#0C1522", 0.94)))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx_b, ry_b, bw, bh), 26.0, 26.0), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.4, Color=tokens.argb("#60A5FA", 0.35)))
    typography.draw_text(c, "midnight_demo_custom.lrc", rx_b + 28, ry_b + 58, 24.0, tokens.argb("#E2EEFF", 0.96), tokens.FONT_SEMIBOLD, center_y=True)
    typography.draw_text(c, "On-device library  ·  Excluded from shared pool", rx_b + 28, ry_b + 96, 17.5, tokens.argb("#93C5FD", 0.90), tokens.FONT_REGULAR, center_y=True)
    c.drawLine(rx_b + 28, ry_b + 138, rx_b + bw - 28, ry_b + 138, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.2))

    # Crisp geometric shield icon + Protected badge
    scx, scy = rx_b + 54, ry_b + 204
    sh = sk.Path()
    sh.moveTo(scx, scy - 24)
    sh.lineTo(scx + 20, scy - 14)
    sh.lineTo(scx + 17, scy + 10)
    sh.quadTo(scx, scy + 26, scx, scy + 26)
    sh.quadTo(scx, scy + 26, scx - 17, scy + 10)
    sh.lineTo(scx - 20, scy - 14)
    sh.close()
    c.drawPath(sh, sk.Paint(AntiAlias=True, Color=tokens.argb("#1D4ED8", 0.45 if priv_on else 0.22)))
    c.drawPath(sh, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.6, Color=tokens.argb("#60A5FA", 0.98)))
    if priv_on:
        cinema.draw_checkmark(c, scx, scy + 1, 12.0, tokens.argb("#93C5FD", 1.0), stroke=2.6)
    typography.draw_text(c, "Private  ·  Never shared", rx_b + 96, ry_b + 204, 28.0, tokens.argb("#DBEAFE" if priv_on else "#8BA2BC", 1.0), tokens.FONT_BOLD, center_y=True)
    c.restore()

    rgb = surface.to_rgb()
    if F_CACHE_HIT <= frame <= F_CACHE_HIT + 22:
        u = (frame - F_CACHE_HIT) / 22.0
        rgb = transitions.emerald_contact_spill(rgb, (round(x_left), round(cy), round(x_left + cw), round(cy + ch)), math.sin(math.pi * u) * 0.82, radius=34.0, corner_radius=40.0)
    if F_PRIV_LOCK <= frame <= F_PRIV_LOCK + 22:
        u = (frame - F_PRIV_LOCK) / 22.0
        rgb = transitions.emerald_contact_spill(rgb, (round(x_right), round(cy), round(x_right + cw), round(cy + ch)), math.sin(math.pi * u) * 0.82, color_hex="#60A5FA", radius=34.0, corner_radius=40.0)
    return rgb


# ── Act 6 (f1122..1302): Sculptural Brand End Mark (2.00s stationary music-only hold!) ──
def _render_act6_finale(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    global _SETTLED_FINALE_RGB
    if frame >= F_SETTLED and _SETTLED_FINALE_RGB is not None:
        return _SETTLED_FINALE_RGB
    rgb = cinema.draw_sculptural_finale(
        surface, t, t_land=F_FINALE_LAND / FPS, t_settled=F_SETTLED / FPS,
        tagline="Every language. Built right in.",
    )
    if frame >= F_SETTLED:
        _SETTLED_FINALE_RGB = rgb.copy()
    return rgb


def scene(t: float, frame: int) -> np.ndarray:
    if frame < F_PRISM_SCENE:
        return _render_act1_3script_hook(_SURF_A, t, frame)
    if frame < F_MORPH_KR:
        return _render_act2_prism_jp(_SURF_A, t, frame)
    if frame < F_T1_START:
        return _render_act3_ink_morph(_SURF_A, t, frame)
    if frame < F_T1_END:
        p = st.travel(t, F_T1_START / FPS, F_T1_END / FPS, power=1.9)
        out = fx.bands(_render_act3_ink_morph(_SURF_A, t, frame), _render_act4_android_modes(_SURF_B, t, frame), p, cuts=[260, 540, 820], order=[0.0, 0.25, 0.12, 0.38], lag=0.32, blur=32, direction=1, axis="x")
        return transitions.chromatic_edge_split(out, shift_px=5)
    if frame < F_T2_START:
        return _render_act4_android_modes(_SURF_A, t, frame)
    if frame < F_T2_END:
        p = st.travel(t, F_T2_START / FPS, F_T2_END / FPS, power=1.9)
        return transitions.vertical_whip_slam(_render_act4_android_modes(_SURF_A, t, frame), _render_act5_cache_privacy(_SURF_B, t, frame), p)
    if frame < F_T3_START:
        return _render_act5_cache_privacy(_SURF_A, t, frame)
    if frame < F_T3_END:
        p = st.travel(t, F_T3_START / FPS, F_T3_END / FPS, power=2.0)
        return transitions.converging_shutter_slam(_render_act5_cache_privacy(_SURF_A, t, frame), _render_act6_finale(_SURF_B, t, frame), p)
    return _render_act6_finale(_SURF_A, t, frame)


def build_audio_plan(work_dir: Path):
    # Single seamless bar-locked splice on 121.95 BPM ElevenLabs Music v2.5:
    #   f0   (0.00s, Bar 1) -> source 0.004s (instant bright rhythmic plucks)
    #   f709 (11.82s, Bar 7) -> source 21.652s (luminous shimmering chorus lift -> silky natural chord resolve 19.91..21.70s!)
    raw_bed = st.music_cut(
        str(BGM_PATH),
        [(0, 0.0038), (F_BAR7_HIT, 21.6520)],
        seconds=SECONDS,
        fps=FPS,
        overlap=0.025,
    )
    bed = pro_audio.apply_breath_drops(
        raw_bed, FPS,
        drops=[
            (F_T1_START, F_BAR7_HIT, 0.22),  # 100ms musical breath dip into Bar 7 chorus lift!
            (F_T2_START, F_T2_START + 5, 0.25),
        ],
    )
    clips = pro_audio.prepare_elevenlabs_sfx(ELEVENLABS_SFX_DIR, work_dir / "elevenlabs_sfx")
    c_path = lambda k: str(clips[k][0])
    c_hit = lambda k: clips[k][1]
    c_dur = lambda k: clips[k][2]

    # 16 restrained bespoke ElevenLabs SFX cues (~0.74/s across 21.7s; ZERO SFX after f1034 -> 100% music-only End Mark!)
    cues = [
        st.Cue(c_path("tap_soft"), 8, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -13.0, "JA script snaps in (el-tap-soft)", pan=-0.22),
        st.Cue(c_path("tap_soft"), F_HOOK_KO, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.4, "KO script snaps in (el-tap-soft)", pan=0.0),
        st.Cue(c_path("shutter_snap"), F_HOOK_ZH, c_hit("shutter_snap"), 0.0, c_dur("shutter_snap"), -11.4, "ZH script snaps in (el-shutter-snap)", pan=0.22),
        st.Cue(c_path("whoosh_short"), F_PRISM_SCENE, c_hit("whoosh_short"), 0.0, c_dur("whoosh_short"), -11.0, "Lock into Japanese prism stage (el-whoosh-short)", pan=0.0),
        st.Cue(c_path("prism_beam_lr"), F_BEAM_START + 26, c_hit("prism_beam_lr"), 0.0, c_dur("prism_beam_lr"), -8.6, "L->R optical prism laser sweep revealing EN translation (el-prism-beam panned)", pan=0.0),
        st.Cue(c_path("tap_soft"), F_BEAM_END, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.8, "Translation settled & pills locked (el-tap-soft)", pan=0.0),
        st.Cue(c_path("ink_burst"), F_MORPH_KR, c_hit("ink_burst"), 0.0, c_dur("ink_burst"), -9.6, "Chromatic fx.Transfer ink morph JA->KO (el-ink-burst)", pan=-0.10),
        st.Cue(c_path("sync_lock"), F_MORPH_KR + 32, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -11.4, "Korean baseline settled (el-sync-lock)", pan=0.0),
        st.Cue(c_path("ink_burst"), F_MORPH_ZH, c_hit("ink_burst"), 0.0, c_dur("ink_burst"), -9.6, "Chromatic fx.Transfer ink morph KO->ZH (el-ink-burst)", pan=0.10),
        st.Cue(c_path("drop_impact"), F_BAR7_HIT, c_hit("drop_impact"), 0.0, c_dur("drop_impact"), -9.2, "Bar 7 chorus lift into Android overlay modes (el-drop-impact)", pan=0.0),
        st.Cue(c_path("tap_soft"), F_BAR7_HIT + 36, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.6, "Stacked mode highlighted (el-tap-soft)", pan=0.20),
        st.Cue(c_path("sync_lock"), F_MODE_SIDE, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -9.6, "Live toggle to Side-by-Side overlay (el-sync-lock)", pan=-0.18),
        st.Cue(c_path("tap_soft"), F_MODE_SIDE + 44, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.6, "Preferred language row settled (el-tap-soft)", pan=0.22),
        st.Cue(c_path("whoosh_fast"), F_T2_START + 5, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.6, "Vertical whip slam into Cache & Privacy proof (el-whoosh-fast)", pan=0.0),
        st.Cue(c_path("shutter_snap"), F_CACHE_HIT, c_hit("shutter_snap"), 0.0, c_dur("shutter_snap"), -10.2, "Shared Instant Cache 18ms hit (el-shutter-snap)", pan=-0.26),
        st.Cue(c_path("sync_lock"), F_PRIV_LOCK, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -9.8, "Private Local .lrc shield locked (el-sync-lock)", pan=0.26),
        # Final 4.5s (including entire 3.0s End Mark + 2.00s hold): 100% MUSIC ONLY!
    ]
    ducks = [
        (F_BEAM_START + 26, 0.04, 0.14, 2.2),
        (F_MORPH_KR, 0.03, 0.10, 2.0),
        (F_MORPH_ZH, 0.03, 0.10, 2.0),
        (F_BAR7_HIT, 0.03, 0.12, 2.8),
        (F_MODE_SIDE, 0.03, 0.10, 2.0),
        (F_T2_START + 5, 0.03, 0.11, 2.4),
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
    cv2.putText(sheet, f"Floating Lyrics 03-ai-translation | 121.95 BPM ElevenLabs BGM+SFX | 1920x1080@60 | {SECONDS:.2f}s", (pad + 4, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (235, 245, 240), 2, cv2.LINE_AA)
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
    parser = argparse.ArgumentParser(description="Build Floating Lyrics 03-ai-translation (V8 Cinema)")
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

    cuts = sorted(set([F_HOOK_KO, F_HOOK_ZH, F_PRISM_SCENE, F_BEAM_START, F_BEAM_END, F_MORPH_KR, F_MORPH_ZH, F_T1_START, F_T1_END, F_MODE_SIDE, F_T2_START, F_T2_END, F_T3_START, F_T3_END]))
    pic_mp4 = work_dir / "picture.mp4"
    if not args.audio_only:
        if pic_mp4.exists():
            pic_mp4.unlink()
        print(f"Rendering 03-ai-translation ({TOTAL_FRAMES} frames @ 1920x1080 60fps Rec.709)...")
        st.render(scene, str(pic_mp4), SECONDS, fps=FPS, cuts=cuts, samples=1, crf=16, threads=4)

    final_mp4 = out_dir / "floating-lyrics-ai-translation-1080p60.mp4"
    if final_mp4.exists():
        final_mp4.unlink()
    bed, cues, ducks = build_audio_plan(work_dir)
    st.finish(str(pic_mp4), str(final_mp4), SECONDS, FPS, bed=bed, cues=cues, ducks=ducks, fade=0.30, lufs=-14.3, log=str(work_dir / "cues.json"))
    matches = st.sync_cues(str(final_mp4), cues, fps=FPS)
    (work_dir / "matches.json").write_text(json.dumps(matches, indent=2), encoding="utf-8")
    save_stills(out_dir)
    save_contact_sheet(final_mp4, out_dir / "contact-sheet.png")
    print(f"03-ai-translation complete: {final_mp4}")


if __name__ == "__main__":
    main()
