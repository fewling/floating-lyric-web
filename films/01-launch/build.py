"""Floating Lyrics — Master Launch Film V4 (01-launch)
Cinema-grade 1920x1080 @ 60fps progressive Rec.709 H.264 MP4 + 48kHz stereo AAC.

V4 keeps V3's locked Act 1 ("Any music player." + sculptural obsidian-titanium Android phone
proving minimal disruption over live Chat, Maps, and Article) and locked Sculptural End Mark,
while decisively solving all three 09s-22s product storytelling critiques in a tight 23.50s cut:
  - Beat 3 (09.00s-11.63s): ONE crystal-clear superpower — "Off-beat lyrics? -> Locked in one tap."
    with live scrolling audio waveform / beat-grid misalignment (-0.4s early) snapping dead onto the
    playhead (+0.4s emerald fx.spill -> On beat ✓) + quick version switcher (Live Mix -> Studio Version ✓).
  - Beat 4 (11.63s-14.80s): Jaw-dropping "Sing every language." multi-script live transformation —
    vertical emerald glass-prism scan beam (fx.spill) sweeping across bold Japanese (夜風が窓を叩く)
    to reveal inline pronunciation & AI translation live, followed by fx.Transfer glyph particle morph
    into Korean (밤하늘 아래 불빛이 번져) + 0ms Offline Pronunciation · AI Translation · Free BYOK.
  - Beat 5 (14.80s-20.43s): Tight, multi-angle 3-beat Fullscreen Karaoke Stage climax:
    (A) Line-by-line -> Word-by-word Aha! toggle with live beat/syllable pulse indicators,
    (B) Energetic 2-line macro sweep with 1.05x active-word lift & dynamic emerald->indigo/violet/amber lighting,
    (C) Dramatic pull-back to the sculptural Android phone rotated horizontally in Landscape Standby / Desk Mode
        with colored screen-light reflection spilling onto the dark studio desk surface.

Scored dead-on 129.0 BPM (KV — Pool, CC BY 4.0) + original procedural studio foley.

Usage:
    # Fast visual audit of all 7 hero keyframes (1080p PNGs):
    python films/01-launch/build.py --stills-only

    # Full 1080p60 Rec.709 master render + studio audio mix + contact sheet + 7 stills:
    python films/01-launch/build.py --revision v4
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

# ── Master Timeline Constants (KV - Pool @ 129.0 BPM, Beat 32 Drop @ 14.88s, Beat 44 Closing Hit @ 20.47s) ──
SECONDS = 23.5
FPS = tokens.FPS
TOTAL_FRAMES = round(SECONDS * FPS)  # 1410 frames

AUDIO_DL = FILM_DIR / "audio" / "downloads"
MUSIC_PATH = AUDIO_DL / "kv-pool.mp3"

# 7 Hero Keyframe Stills for Visual Director Self-Audit (exact V4 filenames)
HERO_STILLS = [
    ("01-any-player", 104),                  # 1.73s: "Any music player." + 6 player ecosystem pills
    ("02-phone-minimal-disruption", 386),    # 6.43s: Sculptural obsidian Android phone on Maps ("Never in your way.")
    ("03-one-tap-sync", 656),                # 10.93s: "Locked in one tap." live beat-grid snapped On beat + Studio Version ✓
    ("04-jp-prism-translation", 760),        # 12.67s: "Sing every language." Japanese 夜風が窓を叩く mid prism-beam reveal
    ("05-kr-morph-byok", 856),               # 14.27s: Morphed Korean 밤하늘 아래 불빛이 번져 + 0ms Offline / AI / Free BYOK
    ("06-karaoke-landscape-stage", 1176),    # 19.60s: Vibrant dynamic-palette Karaoke Stage on horizontal Standby Android phone
    ("07-end-mark", 1368),                   # 22.80s: Sculptural 168px icon + "Any player. Any app. Never in your way." hold
]

# Extra intermediate frames inspected during V4 visual audit (written only to work/audit/)
AUDIT_EXTRA_STILLS = [
    ("audit-beat3-offbeat", 596),            # 9.93s: "Off-beat lyrics?" + -0.4s early misalignment on live waveform
    ("audit-beat4-morph-mid", 820),          # 13.67s: Mid fx.Transfer particle burst Japanese -> Korean
    ("audit-beat5a-word-aha", 968),          # 16.13s: "Word-by-word Karaoke" toggle snap + live syllable beat pulse
    ("audit-beat5b-concert-macro", 1072),    # 17.87s: Energetic 2-line macro sweep with indigo/violet/amber palette shift
]

# Beat 5: Tight, energetic 129 BPM Karaoke Stage lines (stage_t = t - 893/60)
KARAOKE_LINES = [
    {
        # Beat 5A: flat whole-line 0.00..0.90s -> snaps into rapid Word-by-word Karaoke at 0.92s (Beat 34!)
        "start": 0.00,
        "words": [
            ("The", 0.92, 1.04),
            ("city", 1.04, 1.22),
            ("settles", 1.22, 1.44),
            ("into", 1.44, 1.58),
            ("blue", 1.58, 1.76),
        ],
    },
    {
        # Beat 5B (Line 1 of 2): rapid, energetic dynamic-palette concert sweep
        "start": 1.78,
        "words": [
            ("A", 1.80, 1.90),
            ("little", 1.90, 2.08),
            ("light", 2.08, 2.28),
            ("comes", 2.28, 2.44),
            ("drifting", 2.44, 2.64),
            ("through", 2.64, 2.82),
        ],
    },
    {
        # Beat 5B (Line 2 of 2): shifts full emerald -> midnight indigo + violet/amber concert rim!
        "start": 2.84,
        "words": [
            ("We", 2.86, 2.96),
            ("take", 2.96, 3.10),
            ("the", 3.10, 3.20),
            ("long", 3.20, 3.36),
            ("way", 3.36, 3.50),
            ("home", 3.50, 3.64),
            ("tonight", 3.64, 3.82),
        ],
    },
    {
        # Beat 5C: continues live inside the horizontal Landscape Standby Android Phone!
        "start": 3.84,
        "words": [
            ("And", 3.86, 4.02),
            ("keep", 4.02, 4.26),
            ("the", 4.26, 4.40),
            ("quiet", 4.40, 4.78),
            ("in", 4.78, 4.94),
            ("our", 4.94, 5.12),
            ("sight", 5.12, 5.48),
        ],
    },
]

_SURF_A = surfaces.make_surface()
_SURF_B = surfaces.make_surface()
_SETTLED_FINALE_RGB: np.ndarray | None = None


# ── Beat 1 (LOCKED V3): "Any Music Player." Hook (0.00s - 2.10s · Full-Bleed Obsidian #090D0C) ──
def _render_beat1_any_player(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Obsidian studio hook: bold 'Any music player.' + rhythmic 129 BPM snap of all 6 player pills."""
    orbs = [
        (960.0 + 120.0 * math.sin(t * 1.4), 460.0, 780.0, "#104E3E", 0.56),
        (540.0, 260.0, 520.0, "#193056", 0.36),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1412", base_bot="#060A0A", orbs=orbs)
    c = surface.canvas

    p_head = st.arrive(t, 0.0, 0.24)
    sc = 1.07 - 0.07 * p_head
    c.save()
    c.translate(tokens.WIDTH / 2.0, 386.0)
    c.scale(sc, sc)
    typography.draw_two_tone_headline(
        c, "Any", "music player.", 0.0, 0.0, 128.0,
        tokens.argb("#6EE7B7", min(1.0, 0.4 + 0.6 * p_head)),
        tokens.argb("#FFFFFF", min(1.0, 0.4 + 0.6 * p_head)),
        tokens.FONT_BOLD, tracking=-0.040, blur_sigma=4.0 * (1.0 - p_head),
    )
    c.restore()

    cinema.draw_player_ecosystem_row(c, t, y_center=596.0, start_t=0.22, step_s=0.2325)

    if t >= 1.50:
        sub_p = st.arrive(t, 1.50, 1.78)
        typography.draw_text(
            c,
            "Reads live Android playback  ·  Zero setup per player",
            tokens.WIDTH / 2.0,
            738.0 + 12.0 * (1.0 - sub_p),
            23.0,
            tokens.argb("#9CB8AD", 0.92 * sub_p),
            tokens.FONT_SEMIBOLD,
            align=0.5,
            center_y=True,
        )

    return cinema.apply_cinema_grain(surface.to_rgb(), frame)


# ── Beat 2 (LOCKED V3): Sculptural Obsidian Android Phone · Live Chat -> Maps -> Article ──
def _render_beat2_phone_showcase(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Asymmetric hardware cinema: photoreal obsidian-titanium Android phone at x=35%
    showing real active Chat typing, Maps navigation (with touch-drag nudge of slim lyric bar),
    and bright Article scroll — paired with crisp negative-space copy on the right."""
    local_t = max(0.0, t - 126 / FPS)
    if frame < 293:
        o_col = "#105040"
    elif frame < 433:
        o_col = "#0F465E"
    else:
        o_col = "#155444"

    orbs = [
        (640.0 + 40.0 * math.sin(local_t * 0.6), 520.0, 760.0, o_col, 0.54),
        (1460.0, 280.0, 620.0, "#152647", 0.36),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    phone_in = st.arrive(t, 126 / FPS, 174 / FPS)
    phone_cx = 668.0
    phone_cy = 540.0 + 26.0 * (1.0 - phone_in)

    if frame < 293:
        app_from, app_to, swipe_p = 0, 0, 0.0
        app_lt = max(0.0, t - 156 / FPS)
    elif frame < 319:
        app_from, app_to = 0, 1
        swipe_p = st.travel(t, 293 / FPS, 319 / FPS, power=2.2)
        app_lt = 0.0
    elif frame < 433:
        app_from, app_to, swipe_p = 1, 1, 0.0
        app_lt = max(0.0, t - 319 / FPS)
    elif frame < 459:
        app_from, app_to = 1, 2
        swipe_p = st.travel(t, 433 / FPS, 459 / FPS, power=2.2)
        app_lt = 0.0
    else:
        app_from, app_to, swipe_p = 2, 2, 0.0
        app_lt = max(0.0, t - 459 / FPS)

    ov_in = st.arrive(t, 144 / FPS, 170 / FPS)
    top_slot_chat = 108.0
    maps_open_slot = 186.0
    top_slot_art = 54.0

    if frame < 328:
        ov_y = top_slot_chat - 22.0 * (1.0 - ov_in)
        drag_touch_p = 0.0
    elif frame < 372:
        dp = st.travel(t, 332 / FPS, 368 / FPS, power=2.1)
        ov_y = st.mix(top_slot_chat, maps_open_slot, dp)
        drag_touch_p = math.sin(math.pi * st.phase(t, 328 / FPS, 372 / FPS))
    elif frame < 436:
        ov_y = maps_open_slot
        drag_touch_p = 0.0
    elif frame < 464:
        dp = st.travel(t, 436 / FPS, 464 / FPS, power=2.0)
        ov_y = st.mix(maps_open_slot, top_slot_art, dp)
        drag_touch_p = 0.0
    else:
        ov_y = top_slot_art
        drag_touch_p = 0.0

    small_hours = [
        "The city settles into blue",
        "A little light comes drifting through",
        "We take the long way home tonight",
        "And keep the quiet in our sight",
        "The pages turn, the music stays",
    ]
    if frame < 214:
        l_idx, l_dy = 0, 0.0
    elif frame < 342:
        l_idx = 1
        l_dy = 22.0 * (1.0 - st.arrive(t, 214 / FPS, 214 / FPS + 0.22))
    elif frame < 474:
        l_idx = 2
        l_dy = 22.0 * (1.0 - st.arrive(t, 342 / FPS, 342 / FPS + 0.22))
    else:
        l_idx = 3
        l_dy = 22.0 * (1.0 - st.arrive(t, 474 / FPS, 474 / FPS + 0.22))

    ov_source = ("YouTube Music", "#FF2D46") if frame >= 478 else ("Spotify", "#1DB954")

    strip_rect = cinema.draw_sculptural_android_phone(
        c, phone_cx, phone_cy, w=424.0, h=906.0,
        app_from=app_from, app_to=app_to, swipe_p=swipe_p, app_local_t=app_lt,
        overlay_y_rel=ov_y, overlay_alpha=ov_in, overlay_source=ov_source,
        active_line=small_hours[l_idx], next_line=small_hours[l_idx + 1],
        line_slide_dy=l_dy, drag_touch_p=drag_touch_p, t=t,
    )

    tx = 1044.0
    if 158 <= frame < 316:
        p1 = st.arrive(t, 158 / FPS, 182 / FPS)
        p2 = st.arrive(t, 174 / FPS, 198 / FPS)
        ex = 1.0 - st.travel(t, 296 / FPS, 316 / FPS)
        a1, a2 = p1 * ex, p2 * ex
        if a1 > 0.01:
            typography.draw_text(c, "On your phone.", tx, 454.0 + 18.0 * (1.0 - p1), 76.0, tokens.argb("#FFFFFF", a1), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p1))
        if a2 > 0.01:
            typography.draw_text(c, "Over any app.", tx, 542.0 + 18.0 * (1.0 - p2), 76.0, tokens.argb("#6EE7B7", a2), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p2))
            typography.draw_text(c, "Reply to messages without leaving the song.", tx, 620.0 + 12.0 * (1.0 - p2), 24.0, tokens.argb("#9CB5AA", 0.92 * a2), tokens.FONT_REGULAR, center_y=True)
            surfaces.draw_pill(c, tx, 668.0, "Playing from Spotify", bg_color=tokens.argb("#11261E", 0.92 * a2), text_color=tokens.argb("#A7F3D0", a2), border_color=tokens.argb("#1DB954", 0.55 * a2), size=17.0, height=42.0, pad_x=20.0, dot_color=tokens.argb("#1DB954", a2))

    elif 316 <= frame < 448:
        p1 = st.arrive(t, 316 / FPS, 340 / FPS)
        p2 = st.arrive(t, 336 / FPS, 360 / FPS)
        ex = 1.0 - st.travel(t, 428 / FPS, 448 / FPS)
        a1, a2 = p1 * ex, p2 * ex
        if a1 > 0.01:
            typography.draw_text(c, "Never in", tx, 454.0 + 18.0 * (1.0 - p1), 76.0, tokens.argb("#FFFFFF", a1), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p1))
        if a2 > 0.01:
            typography.draw_text(c, "your way.", tx, 542.0 + 18.0 * (1.0 - p2), 76.0, tokens.argb("#6EE7B7", a2), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p2))
            typography.draw_text(c, "Compact, translucent, and glides anywhere.", tx, 620.0 + 12.0 * (1.0 - p2), 24.0, tokens.argb("#9CB5AA", 0.92 * a2), tokens.FONT_REGULAR, center_y=True)
            surfaces.draw_pill(c, tx, 668.0, "Zero obstruction on Maps", bg_color=tokens.argb("#0E2532", 0.92 * a2), text_color=tokens.argb("#BAE6FD", a2), border_color=tokens.argb("#38BDF8", 0.50 * a2), size=17.0, height=42.0, pad_x=20.0, dot_color=tokens.argb("#38BDF8", a2))

    elif frame >= 448:
        p1 = st.arrive(t, 448 / FPS, 470 / FPS)
        p2 = st.arrive(t, 464 / FPS, 486 / FPS)
        if p1 > 0.01:
            typography.draw_text(c, "Keep scrolling.", tx, 454.0 + 18.0 * (1.0 - p1), 72.0, tokens.argb("#FFFFFF", p1), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p1))
        if p2 > 0.01:
            typography.draw_text(c, "Stay in sync.", tx, 538.0 + 18.0 * (1.0 - p2), 72.0, tokens.argb("#6EE7B7", p2), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p2))
            typography.draw_text(c, "Switch players anytime — lyrics follow instantly.", tx, 616.0 + 12.0 * (1.0 - p2), 23.0, tokens.argb("#9CB5AA", 0.92 * p2), tokens.FONT_REGULAR, center_y=True)
            is_yt = frame >= 478
            pl_lbl = "Switched to YouTube Music" if is_yt else "Playing from Spotify"
            pl_col = "#FF2D46" if is_yt else "#1DB954"
            pl_bg = "#2C1217" if is_yt else "#11261E"
            pl_fg = "#FECDD3" if is_yt else "#A7F3D0"
            surfaces.draw_pill(c, tx, 666.0, pl_lbl, bg_color=tokens.argb(pl_bg, 0.94 * p2), text_color=tokens.argb(pl_fg, p2), border_color=tokens.argb(pl_col, 0.65 * p2), size=17.0, height=42.0, pad_x=20.0, dot_color=tokens.argb(pl_col, p2))

    rgb = surface.to_rgb()
    if 366 <= frame <= 388:
        u = (frame - 366) / 22.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in strip_rect), math.sin(math.pi * u) * 0.65, radius=24.0, corner_radius=20.0)
    if 478 <= frame <= 498:
        u = (frame - 478) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in strip_rect), math.sin(math.pi * u) * 0.72, color_hex="#FF4D6D", radius=24.0, corner_radius=20.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── V4 Beat 3 (09.00s - 11.63s): "Off-beat lyrics?" -> "Locked in one tap." ──
def _render_beat3_one_tap_sync(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Bright architectural warm studio (#FAFAF8): ONE crystal-clear superpower understood in 0.4s
    on mute — live waveform beat-grid misalignment (-0.4s early) snapping dead onto the vocal beat
    playhead via +0.4s emerald fx.spill + Studio Version ✓ switcher."""
    cinema.fill_studio_paper(surface)
    c = surface.canvas

    snap_f = 626    # 10.433s (Beat 22.5): +0.4s tactile snap dead onto vocal beat!
    studio_f = 648  # 10.800s: quick version switcher flips Live Mix -> Studio Version ✓
    is_locked = frame >= snap_f
    is_studio = frame >= studio_f

    # Smooth spring lock transition (0.0 = off-beat -0.4s early, 1.0 = locked dead on beat!)
    lock_p = st.arrive(t, snap_f / FPS, (snap_f + 13) / FPS) if is_locked else 0.0
    dolly_p = st.arrive(t, 544 / FPS, 580 / FPS)
    sc = 1.028 - 0.028 * dolly_p

    # ── Integrated Bold Display Headline directly on luminous studio paper (exact shared baseline!) ──
    h_in = st.arrive(t, 548 / FPS, 568 / FPS)
    if not is_locked:
        hy = 136.0 + 14.0 * (1.0 - h_in)
        typography.draw_two_tone_headline(
            c, "Off-beat", "lyrics?", tokens.WIDTH / 2.0, hy, 74.0,
            tokens.argb("#B45309", h_in), tokens.argb(tokens.INK, h_in),
            tokens.FONT_BOLD, tracking=-0.036,
        )
    else:
        hp = st.arrive(t, snap_f / FPS, (snap_f + 14) / FPS)
        hy = 136.0 + 12.0 * (1.0 - hp)
        typography.draw_two_tone_headline(
            c, "Locked in", "one tap.", tokens.WIDTH / 2.0, hy, 74.0,
            tokens.argb(tokens.INK, hp), tokens.argb(tokens.BRAND_GREEN, hp),
            tokens.FONT_BOLD, tracking=-0.036,
        )

    # ── 2.1x Sculpted Dark-Glass Macro Overlay Card with Live Beat-Grid Waveform ──
    card_w, card_h = 1480.0, 660.0
    card_x = (tokens.WIDTH - card_w) / 2.0
    card_y = 228.0

    c.save()
    c.translate(tokens.WIDTH / 2.0, card_y + card_h / 2.0)
    c.scale(sc, sc)
    c.translate(-tokens.WIDTH / 2.0, -(card_y + card_h / 2.0))

    emerald_charge = math.sin(math.pi * (frame - snap_f) / 22.0) if snap_f <= frame <= snap_f + 22 else 0.0
    rrect = cinema.draw_glass_card(
        c, card_x, card_y, card_w, card_h, radius=44.0, dark=True,
        shadow_strength=1.18, emerald_rim=0.22 + 0.72 * emerald_charge,
    )

    c.save()
    c.clipRRect(rrect, doAntiAlias=True)

    # Card Top Bar: Small Hours left + unmistakably legible sync status pill right!
    surfaces.draw_app_icon(c, card_x + 48, card_y + 34, 48, shadow=False)
    typography.draw_text(c, "Small Hours", card_x + 114, card_y + 49, 26.0, tokens.argb("#F2FAF6", 0.96), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(c, "Live Lyric Timing  ·  129 BPM", card_x + 114, card_y + 76, 16.0, tokens.argb("#91ABA0", 0.85), tokens.FONT_SEMIBOLD, center_y=True)

    if is_locked:
        st_lbl = "On beat   "
        st_adv, _ = typography.measure_text(st_lbl, 20.0, tokens.FONT_BOLD)
        st_w = st_adv + 52.0
        st_r = surfaces.draw_pill(
            c, card_x + card_w - 48 - st_w, card_y + 36, st_lbl,
            bg_color=tokens.argb("#0E3D2E", 0.98), text_color=tokens.argb("#6EE7B7", 1.0),
            border_color=tokens.argb("#34D399", 0.80), size=20.0, height=48.0, pad_x=24.0,
        )
        cinema.draw_checkmark(c, st_r[2] - 24.0, card_y + 60.0, 15.0, tokens.argb("#34D399", 1.0), stroke=3.0)
    else:
        st_lbl = "-0.4s early"
        st_adv, _ = typography.measure_text(st_lbl, 20.0, tokens.FONT_BOLD)
        st_w = st_adv + 64.0
        surfaces.draw_pill(
            c, card_x + card_w - 48 - st_w, card_y + 36, st_lbl,
            bg_color=tokens.argb("#44280D", 0.98), text_color=tokens.argb("#FCD34D", 1.0),
            border_color=tokens.argb("#F59E0B", 0.72), size=20.0, height=48.0, pad_x=22.0,
            dot_color=tokens.argb("#F59E0B", 1.0),
        )

    c.drawLine(card_x + 44, card_y + 108, card_x + card_w - 44, card_y + 108, sk.Paint(Color=tokens.argb("#FFFFFF", 0.09), StrokeWidth=1.4))

    # ── LIVE AUDIO WAVEFORM & BEAT-GRID PULSE STRIP (card_y + 130 .. card_y + 286) ──
    wf_x, wf_y, wf_w, wf_h = card_x + 48, card_y + 128, card_w - 96, 152.0
    wf_rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(wf_x, wf_y, wf_w, wf_h), 24.0, 24.0)
    c.drawRRect(wf_rr, sk.Paint(AntiAlias=True, Color=tokens.argb("#0A1210", 0.95)))
    c.drawRRect(wf_rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.3, Color=tokens.argb("#FFFFFF", 0.09)))

    c.save()
    c.clipRRect(wf_rr, doAntiAlias=True)

    # Vertical 129 BPM beat grid ticks scrolling subtly behind waveform
    playhead_x = wf_x + wf_w * 0.50
    beat_px = 186.0
    scroll_px = ((t * 129.0 / 60.0) % 1.0) * beat_px
    for bi in range(-5, 6):
        gx = playhead_x + bi * beat_px - scroll_px * 0.25
        if wf_x < gx < wf_x + wf_w:
            c.drawLine(gx, wf_y + 12, gx, wf_y + wf_h - 12, sk.Paint(Color=tokens.argb("#FFFFFF", 0.07), StrokeWidth=1.2))

    # 58 high-contrast live audio waveform bars cleanly in the lower lane (zero overlap with pill/delta arrow!)
    n_bars = 58
    bar_step = (wf_w - 48.0) / n_bars
    wf_mid = wf_y + 108.0
    for i in range(n_bars):
        bx = wf_x + 24.0 + i * bar_step
        phase = i * 0.42 + t * 5.8
        dist_ph = abs(bx - playhead_x) / 140.0
        crest = 1.0 + 0.50 * math.exp(-dist_ph * dist_ph)
        amp = (9.0 + 19.0 * abs(math.sin(phase) * math.cos(phase * 0.47))) * crest
        amp = min(31.0, amp)
        passed = bx <= playhead_x
        if is_locked:
            bcol = tokens.argb("#34D399" if passed else "#3B5950", 0.90 if passed else 0.48)
        else:
            bcol = tokens.argb("#F59E0B" if passed else "#4B4436", 0.72 if passed else 0.40)
        c.drawRRect(
            sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bx, wf_mid - amp, 6.5, amp * 2.0), 3.25, 3.25),
            sk.Paint(AntiAlias=True, Color=bcol),
        )

    # Lyric timing marker block sitting cleanly LEFT of playhead before tap (zero playhead text intersection!)
    misalign_px = -212.0 * (1.0 - lock_p)
    blk_x = playhead_x + misalign_px
    blk_w = 196.0 if not is_locked else 218.0
    blk_y = wf_y + 12.0
    blk_h = 32.0
    blk_bg = "#124A37" if is_locked else "#523010"
    blk_bd = "#34D399" if is_locked else "#F59E0B"
    blk_fg = "#A7F3D0" if is_locked else "#FDE68A"
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(blk_x, blk_y, blk_w, blk_h), 9.0, 9.0),
        sk.Paint(AntiAlias=True, Color=tokens.argb(blk_bg, 0.96)),
    )
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(blk_x, blk_y, blk_w, blk_h), 9.0, 9.0),
        sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8, Color=tokens.argb(blk_bd, 0.95)),
    )
    typography.draw_text(
        c,
        "LYRIC  ·  ON BEAT" if is_locked else "LYRIC  ·  -0.4s EARLY",
        blk_x + blk_w / 2.0,
        blk_y + blk_h / 2.0,
        13.5,
        tokens.argb(blk_fg, 1.0),
        tokens.FONT_BOLD,
        align=0.5,
        tracking=0.04,
        center_y=True,
    )

    # Dedicated clean open lane (y = wf_y + 60) for amber misalignment delta bracket BEFORE snap!
    if lock_p < 0.85:
        gap_a = 1.0 - lock_p
        arr_y = wf_y + 60.0
        c.drawLine(blk_x, arr_y, playhead_x - 6.0, arr_y, sk.Paint(AntiAlias=True, Color=tokens.argb("#FBBF24", 0.95 * gap_a), StrokeWidth=2.6))
        c.drawCircle(blk_x, arr_y, 4.5, sk.Paint(AntiAlias=True, Color=tokens.argb("#FBBF24", gap_a)))
        # Crisp right-pointing arrowhead toward the vocal playhead
        ah = sk.Path()
        ah.moveTo(playhead_x - 4.0, arr_y)
        ah.lineTo(playhead_x - 13.0, arr_y - 5.0)
        ah.lineTo(playhead_x - 13.0, arr_y + 5.0)
        ah.close()
        c.drawPath(ah, sk.Paint(AntiAlias=True, Color=tokens.argb("#FBBF24", 0.95 * gap_a)))
        # Clean pill backing for "-0.4s" delta label
        mid_x = (blk_x + playhead_x) * 0.5
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(mid_x - 28, arr_y - 10, 56, 20), 6, 6), sk.Paint(AntiAlias=True, Color=tokens.argb("#0A1210", 0.92 * gap_a)))
        typography.draw_text(c, "-0.4s", mid_x, arr_y, 13.0, tokens.argb("#FDE68A", gap_a), tokens.FONT_BOLD, align=0.5, center_y=True, tnum=True)

    # Glowing Vertical Center Vocal Beat Playhead!
    ph_col = "#6EE7B7" if is_locked else "#FFFFFF"
    c.drawLine(playhead_x, wf_y + 4, playhead_x, wf_y + wf_h - 4, sk.Paint(AntiAlias=True, Color=tokens.argb(ph_col, 0.25), StrokeWidth=10.0))
    c.drawLine(playhead_x, wf_y + 4, playhead_x, wf_y + wf_h - 4, sk.Paint(AntiAlias=True, Color=tokens.argb(ph_col, 0.98), StrokeWidth=3.0))
    # Playhead diamond cap
    cap = sk.Path()
    cap.moveTo(playhead_x, wf_y + 15)
    cap.lineTo(playhead_x - 8, wf_y + 4)
    cap.lineTo(playhead_x + 8, wf_y + 4)
    cap.close()
    c.drawPath(cap, sk.Paint(AntiAlias=True, Color=tokens.argb(ph_col, 1.0)))

    c.restore()  # end waveform clip

    # ── Active Lyric Band (snaps horizontally from drifted left -> crisp emerald alignment!) ──
    band_l, band_t, band_r, band_b = card_x + 48, card_y + 314, card_x + card_w - 48, card_y + 448
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(band_l, band_t, band_r, band_b), 24.0, 24.0),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#34D399" if is_locked else "#F59E0B", 0.14 if is_locked else 0.10)),
    )
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(band_l + 6, band_t + 18, band_l + 15, band_b - 18), 4.5, 4.5),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7" if is_locked else "#FBBF24", 0.98)),
    )
    drift_dx = -16.0 * (1.0 - lock_p)
    lyric_main = "And keep the quiet in our sight" if is_studio else "We take the long way home tonight"
    lyric_sub = "Studio Master  ·  Exact timing match" if is_studio else ("Locked dead-on to vocal beat" if is_locked else "Arriving 0.4s ahead of the vocal...")
    typography.draw_text(
        c, lyric_main, card_x + 102 + drift_dx, band_t + 54, 54.0,
        tokens.argb("#E6FFF3" if is_locked else "#FDE68A", 1.0),
        tokens.FONT_BOLD, tracking=-0.028, center_y=True,
    )
    typography.draw_text(
        c, lyric_sub, card_x + 102 + drift_dx, band_t + 104, 20.0,
        tokens.argb("#86EFAC" if is_locked else "#FCD34D", 0.88),
        tokens.FONT_SEMIBOLD, center_y=True,
    )

    # ── Bottom Control Rail: Tactile +0.4s Tap Button + Quick Version Switcher ──
    rail_y = card_y + card_h - 118
    c.drawLine(card_x + 44, rail_y, card_x + card_w - 44, rail_y, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.5))
    py = rail_y + 28
    px = card_x + 48

    r_m = surfaces.draw_pill(c, px, py, "-0.4s", bg_color=tokens.argb("#20302B", 0.95), text_color=tokens.argb("#A9BEB5", 0.85), size=21.0, height=58.0, pad_x=24.0)
    px = r_m[2] + 16

    nudge_press = max(0.0, 1.0 - abs(t - snap_f / FPS) / 0.28) if snap_f - 6 <= frame <= snap_f + 22 else 0.0
    plus_lit = is_locked or nudge_press > 0.15
    r_plus = surfaces.draw_pill(
        c, px, py, "+0.4s",
        bg_color=tokens.argb("#10A37F" if plus_lit else "#253933", 0.98),
        text_color=tokens.argb("#FFFFFF", 1.0),
        border_color=tokens.argb("#6EE7B7", 0.35 + 0.65 * (1.0 if plus_lit else 0.0)),
        size=22.0, height=58.0, pad_x=28.0,
    )
    # Deliberate tactile fingertip tap ripple right on "+0.4s" during the snap!
    if nudge_press > 0.05:
        tcx = (r_plus[0] + r_plus[2]) * 0.5
        tcy = (r_plus[1] + r_plus[3]) * 0.5
        c.drawCircle(tcx, tcy, 24.0 + 18.0 * (1.0 - nudge_press), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.4, Color=tokens.argb("#A7F3D0", 0.82 * nudge_press)))

    px = r_plus[2] + 22
    typography.draw_text(
        c,
        "Saved per track" if is_locked else "Tap to nudge timing",
        px, py + 29.0, 19.0, tokens.argb("#9CB5AA", 0.90), tokens.FONT_SEMIBOLD, center_y=True,
    )

    # Right: Quick Lyric Version Switcher (Live Mix -> Studio Version ✓)
    sw_label = "Studio Version   " if is_studio else "Live Mix"
    sw_adv, _ = typography.measure_text(sw_label, 21.5, tokens.FONT_SEMIBOLD)
    sw_w = sw_adv + 56.0
    sw_x = card_x + card_w - 48 - sw_w
    sw_rect = surfaces.draw_pill(
        c, sw_x, py, sw_label,
        bg_color=tokens.argb("#134635" if is_studio else "#22322D", 0.98),
        text_color=tokens.argb("#A7F3D0" if is_studio else "#C6D8D0", 1.0),
        border_color=tokens.argb("#34D399" if is_studio else "#FFFFFF", 0.80 if is_studio else 0.16),
        size=21.5, height=58.0, pad_x=28.0,
    )
    if is_studio:
        cinema.draw_checkmark(c, sw_rect[2] - 26.0, py + 29.0, 16.0, tokens.argb("#34D399", 1.0), stroke=3.0)

    c.restore()
    c.restore()

    rgb = surface.to_rgb()
    # Real fx.spill emerald contact light bursting on the +0.4s snap (f626) and Studio Version flip (f648)!
    if snap_f <= frame <= snap_f + 34:
        u = (frame - snap_f) / 34.0
        gain = math.sin(math.pi * u) * 0.92
        rgb = transitions.emerald_contact_spill(rgb, (round(band_l), round(band_t), round(band_r), round(band_b)), gain, radius=38.0, corner_radius=24.0)
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in r_plus), gain * 1.05, radius=32.0, corner_radius=29.0)
    if studio_f <= frame <= studio_f + 26:
        u = (frame - studio_f) / 26.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in sw_rect), math.sin(math.pi * u) * 0.88, radius=32.0, corner_radius=29.0)

    return rgb


# ── V4 Beat 4 (11.63s - 14.80s): "Sing every language." Live JP Prism Sweep -> KR fx.Transfer Morph + BYOK ──
def _render_beat4_multiscript_prism(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Jaw-dropping multi-script live transformation (ZERO static pauses!):
    - Beat 4A (f704..f804): Bold Japanese 夜風が窓を叩く swept L->R by luminous vertical emerald glass-prism
      scan beam (fx.spill), revealing inline romaji & English AI translation simultaneously in real time!
    - Beat 4B (f804..f886): Seamless fx.Transfer glyph ink-particle morph into Korean 밤하늘 아래 불빛이 번져
      + inline romaja + English AI translation + full differentiator strip (0ms Offline · AI · Free BYOK)."""
    local_t = max(0.0, t - 700 / FPS)
    # Rich shifting nocturnal studio light (emerald + sapphire prism ambiance)
    is_kr_phase = frame >= 804
    orbs = [
        (960.0 + 130.0 * math.sin(local_t * 1.1), 410.0, 820.0, "#105844" if not is_kr_phase else "#144A68", 0.58),
        (1460.0 - 90.0 * math.cos(local_t * 0.9), 760.0, 680.0, "#1A3260" if not is_kr_phase else "#105844", 0.48),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0C1715", base_bot="#070C0C", orbs=orbs)
    c = surface.canvas

    pre_fade = 1.0 - st.travel(t, 868 / FPS, 888 / FPS) if frame >= 868 else 1.0
    head_in = st.arrive(t, 704 / FPS, 722 / FPS) * pre_fade

    # ── Top Kinetic Editorial Anchor: "Sing every language." + Dynamic Script Badge ──
    if head_in > 0.01:
        hy = 122.0 + 14.0 * (1.0 - head_in)
        typography.draw_two_tone_headline(
            c, "Sing", "every language.", tokens.WIDTH / 2.0, hy, 62.0,
            tokens.argb("#FFFFFF", head_in), tokens.argb("#6EE7B7", head_in),
            tokens.FONT_BOLD, tracking=-0.036,
        )

        # Clean dynamic script indicator pill below headline (Japanese -> Korean)
        lang_lbl = "Korean  ·  Live Morph" if frame >= 812 else "Japanese  ·  Live Scan"
        l_adv, _ = typography.measure_text(lang_lbl, 16.5, tokens.FONT_SEMIBOLD)
        lw = l_adv + 54.0
        l_col = "#60A5FA" if frame >= 812 else "#34D399"
        l_bg = "#132942" if frame >= 812 else "#10352A"
        l_fg = "#BFDBFE" if frame >= 812 else "#A7F3D0"
        surfaces.draw_pill(
            c, (tokens.WIDTH - lw) / 2.0, 178.0, lang_lbl,
            bg_color=tokens.argb(l_bg, 0.92 * head_in), text_color=tokens.argb(l_fg, head_in),
            border_color=tokens.argb(l_col, 0.58 * head_in), size=16.5, height=38.0, pad_x=20.0,
            dot_color=tokens.argb(l_col, head_in),
        )

    # Emerald accent divider bar (charges intensely with fx.spill at f866..f888 right into the Drop!)
    charge_p = st.travel(t, 864 / FPS, 888 / FPS, power=2.0) if frame >= 864 else 0.0
    bar_rect = (320, 444, 1600, 452)
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(*bar_rect), 4.0, 4.0),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.34 + 0.66 * charge_p)),
    )

    rgb = surface.to_rgb()

    ms = cinema.build_multiscript_ink_transfers()
    ox, oy = ms["origin"]
    cw, ch = ms["size"]

    # ── BEAT 4A (f704..f803): Live Japanese Light-Prism Scan Sweep across 夜風が窓を叩く ──
    beam_x = None
    beam_intensity = 0.0
    if frame < 804:
        jp_in = st.arrive(t, 704 / FPS, 718 / FPS)
        # Prism beam travels smoothly left -> right across f718..f786 (11.97s -> 13.10s)
        scan_p = st.travel(t, 716 / FPS, 786 / FPS, power=1.15)
        beam_x = 340.0 + (1580.0 - 340.0) * scan_p
        # Smooth feathered vertical reveal mask behind the moving prism beam!
        xx = np.arange(cw, dtype=np.float32)[None, :] + ox
        reveal = np.clip((beam_x - xx) / 38.0, 0.0, 1.0)
        ahead = 1.0 - reveal

        # Japanese glyph line: crisp white ahead of prism, electric mint-white luminance once scanned!
        rgb = cinema.composite_ink_mask(rgb, ms["m_jp"] * ahead, (ox, oy), "#E2EAE6", alpha=0.82 * jp_in)
        rgb = cinema.composite_ink_mask(rgb, ms["m_jp"] * reveal, (ox, oy), "#F5FFF9", alpha=1.0 * jp_in)

        # Inline offline pronunciation & English AI translation unfurl LIVE behind the exact prism beam!
        if scan_p > 0.01:
            rgb = cinema.composite_ink_mask(rgb, ms["m_jp_pron"] * reveal, (ox, oy), "#6EE7B7", alpha=0.98)
            rgb = cinema.composite_ink_mask(rgb, ms["m_jp_trans"] * reveal, (ox, oy), "#E4F3ED", alpha=0.96)
            # Soft ramp-in and ramp-out of prism beam intensity
            beam_intensity = math.sin(math.pi * min(1.0, max(0.0, scan_p))) ** 0.55

    # ── BEAT 4B (f804..f886): Seamless fx.Transfer Multi-Script Morph Japanese -> Korean! ──
    else:
        morph_p = st.travel(t, 804 / FPS, 838 / FPS, power=1.7)
        if morph_p < 1.0:
            cov_main = ms["t_jp_to_kr"].at(morph_p, sigma=1.12, gain=1.35)
            rgb = cinema.composite_ink_mask(rgb, cov_main, (ox, oy), "#F5FFF9", alpha=0.98)
        else:
            rgb = cinema.composite_ink_mask(rgb, ms["m_kr"], (ox, oy), "#F5FFF9", alpha=1.0)

        pron_p = st.travel(t, 810 / FPS, 844 / FPS, power=1.7)
        if pron_p < 1.0:
            cov_p = ms["t_pron_morph"].at(pron_p, sigma=1.10, gain=1.32)
            rgb = cinema.composite_ink_mask(rgb, cov_p, (ox, oy), "#6EE7B7", alpha=0.98)
        else:
            rgb = cinema.composite_ink_mask(rgb, ms["m_kr_pron"], (ox, oy), "#6EE7B7", alpha=0.98)

        trans_p = st.travel(t, 814 / FPS, 848 / FPS, power=1.7)
        if trans_p < 1.0:
            cov_t = ms["t_trans_morph"].at(trans_p, sigma=1.10, gain=1.30)
            rgb = cinema.composite_ink_mask(rgb, cov_t, (ox, oy), "#E4F3ED", alpha=0.96)
        else:
            rgb = cinema.composite_ink_mask(rgb, ms["m_kr_trans"], (ox, oy), "#E4F3ED", alpha=0.96)

    # Apply the luminous vertical emerald glass-prism scan beam during Beat 4A!
    if beam_x is not None and beam_intensity > 0.02:
        rgb = cinema.apply_glass_prism_beam(rgb, beam_x, y_top=295, y_bot=665, intensity=beam_intensity)

    # ── Differentiator Strip (fx.rack focus arrivals cleanly anchored & balanced across Beat 4!) ──
    pills_spec = [
        (722, "0ms Offline Pronunciation", "#103A2D", "#7AE5BA", "#34D399", "#34D399"),
        (734, "AI Translation", "#143734", "#C8F5E3", "#6EE7B7", "#6EE7B7"),
        (746, "Free BYOK  ·  OpenAI / Gemini / Claude", "#172A42", "#93C5FD", "#60A5FA", "#60A5FA"),
    ]
    patches = [cinema.build_glass_pill_patch(lbl, bg, fg, bd, dot) for _, lbl, bg, fg, bd, dot in pills_spec]
    pad = 44
    real_ws = [p.shape[1] - 2 * pad for p in patches]
    gap = 20
    total_w = sum(real_ws) + gap * (len(real_ws) - 1)
    cur_x = (tokens.WIDTH - total_w) // 2
    pill_cy = 786

    for (onset_f, _, _, _, _, _), patch, rw in zip(pills_spec, patches, real_ws):
        if frame >= onset_f and pre_fade > 0.02:
            rt = min(1.0, (t - onset_f / FPS) / 0.24)
            racked = fx.rack(patch, rt, shift=(0, 22), sigma=6.0, shutter=0.42)
            if pre_fade < 0.99:
                racked = np.rint(racked.astype(np.float32) * pre_fade).astype(np.uint8)
            ph, pw = racked.shape[:2]
            rgb = fx.over(rgb, racked, (cur_x - pad, pill_cy - ph // 2))
        cur_x += rw + gap

    if charge_p > 0.01:
        rgb = transitions.emerald_contact_spill(rgb, bar_rect, 0.45 + 1.55 * charge_p, color_hex="#4ADE80", radius=56.0)

    return cinema.apply_cinema_grain(rgb, frame)


# ── V4 Beat 5A + 5B (14.88s - 18.60s): Line->Word Aha! + Energetic 2-Line Dynamic Concert Stage ──
def _render_beat5_ab_karaoke(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Beat 5A (f893..f996): Flat whole-line -> Word-by-word Karaoke Aha! snap at Beat 34 (f948).
    Beat 5B (f996..f1116): Energetic 2-line macro sweep with 1.05x word lift & vibrant emerald ->
    midnight indigo/violet/amber concert lighting shift! (ZERO persistent Word-synced/AI synced pills!)"""
    stage_t = max(0.0, t - 893 / FPS)

    # Beat 5A contrast toggle pill timing (visible f906..f1006, flips Standard -> Word-by-word at f948!)
    cmp_in = st.arrive(t, 906 / FPS, 920 / FPS)
    cmp_out = 1.0 - st.travel(t, 990 / FPS, 1006 / FPS) if frame >= 990 else 1.0
    cmp_alpha = cmp_in * cmp_out if frame < 1006 else 0.0
    is_word_mode = frame >= 948
    flip_glow = math.sin(math.pi * (frame - 948) / 20.0) if 948 <= frame <= 968 else 0.0

    # Dynamic concert palette smoothly shifts emerald -> vibrant midnight indigo/violet/amber across Beat 5B!
    pal_shift = st.travel(t, 996 / FPS, 1112 / FPS, power=1.4) if frame >= 996 else 0.0

    return cinema.draw_v4_karaoke_stage(
        surface,
        t,
        stage_t,
        frame,
        lines=KARAOKE_LINES,
        track_title="Small Hours",
        artist="Floating Lyrics  ·  Studio",
        stage_duration=5.5,
        palette_shift=pal_shift,
        flat_line_mode=not is_word_mode,
        compare_pill_alpha=cmp_alpha,
        compare_is_karaoke=is_word_mode,
        compare_flip_glow=flip_glow,
        show_beat_dots=(948 <= frame < 1000),
    )


# ── V4 Beat 5C (18.60s - 20.43s): Dramatic Pull-Back to Horizontal Landscape Standby Phone ──
def _render_beat5_c_landscape_phone(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Pulls smoothly back on Beat 40 (f1116) to frame the live vibrant Karaoke Stage inside the
    sculptural obsidian-titanium Android phone rotated horizontally in Landscape Standby / Desk Mode,
    casting soft colored screen light onto the reflective dark studio desk below!"""
    stage_t = max(0.0, t - 893 / FPS)
    pull_p = st.arrive(t, 1116 / FPS, 1142 / FPS)
    text_p = st.arrive(t, 1126 / FPS, 1148 / FPS)
    return cinema.draw_landscape_android_phone_stage(
        surface, t, stage_t, frame, lines=KARAOKE_LINES, pull_p=pull_p, text_p=text_p,
    )


# ── Beat 6 (LOCKED V3): Sculptural Brand Finale (20.43s - 23.50s) ────────────
def _render_beat6_finale(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Sculptural 168px official icon + 'Any player. Any app. Never in your way.' + 1.60s static hold."""
    global _SETTLED_FINALE_RGB
    t_land = 1228 / FPS     # 20.467s (Beat 44 / b288 — exact final resolving hit of KV - Pool!)
    t_settled = 1314 / FPS  # 21.900s -> 1.60s completely static hold through frame 1410 (23.50s)
    if frame >= 1314 and _SETTLED_FINALE_RGB is not None:
        return _SETTLED_FINALE_RGB
    rgb = cinema.draw_sculptural_finale(surface, t, t_land=t_land, t_settled=t_settled)
    if frame >= 1314:
        _SETTLED_FINALE_RGB = rgb.copy()
    return rgb


# ── Master Scene Router (V4 Beats 1-6 + Real Cinetic v3 fx.py Compositing) ──
def scene(t: float, frame: int) -> np.ndarray:
    """Render exact 1920x1080 uint8 sRGB frame."""
    # Beat 1A: "Any music player." + rhythmic 6-player ecosystem hook (f0..f125)
    if frame < 126:
        return _render_beat1_any_player(_SURF_A, t, frame)

    # Beat 1B -> Beat 2: fx.split parts the player ecosystem hook cleanly into obsidian Android phone (f126..f156)
    if frame < 157:
        p = st.travel(t, 126 / FPS, 157 / FPS, power=2.1)
        pa = _render_beat1_any_player(_SURF_A, t, frame)
        pb = _render_beat2_phone_showcase(_SURF_B, t, frame)
        return fx.split(pa, pb, p, axis="x", pivot=0.5, bend=0.28, roll=0.34)

    # Beat 2: Sculptural Obsidian Android Phone — Chat typing -> Maps touch-drag -> Article scroll (f157..f539)
    if frame < 540:
        return _render_beat2_phone_showcase(_SURF_A, t, frame)

    # Transition 2->3: fx.bands horizontal slice from obsidian hardware into bright warm studio paper! (f540..f558)
    if frame < 559:
        p = st.travel(t, 540 / FPS, 559 / FPS, power=2.0)
        pa = _render_beat2_phone_showcase(_SURF_A, t, frame)
        pb = _render_beat3_one_tap_sync(_SURF_B, t, frame)
        return fx.bands(pa, pb, p, cuts=[250, 540, 820], order=[0.42, 0.0, 0.18, 0.60], lag=0.38, blur=26, direction=-1, axis="x")

    # Beat 3: "Off-beat lyrics?" -> "Locked in one tap." (live beat-grid + +0.4s snap + Studio Version ✓) (f559..f697)
    if frame < 698:
        return _render_beat3_one_tap_sync(_SURF_A, t, frame)

    # Transition 3->4: fx.coarse_cut anchored on lyric baseline into deep nocturnal studio (f698..f711)
    if frame < 712:
        p = (frame - 698) / 14.0
        pa = _render_beat3_one_tap_sync(_SURF_A, t, frame)
        pb = _render_beat4_multiscript_prism(_SURF_B, t, frame)
        return fx.coarse_cut(pa, pb, p, cell=44, origin=(960, 448), peak=6 / 14.0)

    # Beat 4: "Sing every language." Live Japanese Prism Sweep -> Korean fx.Transfer Morph + BYOK (f712..f884)
    if frame < 885:
        return _render_beat4_multiscript_prism(_SURF_A, t, frame)

    # Beat 5 Eruption: Micro-cellular fx.Front.from_mask + fx.spill erupting onto Beat 32 Drop (f885..f910)
    if frame < 911:
        p = st.travel(t, 885 / FPS, 911 / FPS, power=2.1)
        pa = _render_beat4_multiscript_prism(_SURF_A, t, frame)
        pb = _render_beat5_ab_karaoke(_SURF_B, t, frame)
        front = cinema.build_stage_eruption_front()
        cover, rim = front.at(p, softness=0.032, width=0.036)
        out = fx.matte(pa, pb, cover)
        return fx.spill(out, rim, tokens.rgb("#4ADE80"), radius=34.0, gain=0.68)

    # Beat 5A & 5B: Line->Word Aha! toggle + Energetic 2-line dynamic concert palette sweep (f911..f1115)
    if frame < 1116:
        return _render_beat5_ab_karaoke(_SURF_A, t, frame)

    # Beat 5C: Dramatic pull-back to Horizontal Landscape Standby Android Phone on reflective desk (f1116..f1219)
    if frame < 1220:
        return _render_beat5_c_landscape_phone(_SURF_A, t, frame)

    # Transition 5->6: fx.bands vertical parting right on Beat 44 closing hit into studio paper finale (f1220..f1244)
    if frame < 1245:
        p = st.travel(t, 1220 / FPS, 1245 / FPS, power=2.0)
        pa = _render_beat5_c_landscape_phone(_SURF_A, t, frame)
        pb = _render_beat6_finale(_SURF_B, t, frame)
        return fx.bands(
            pa, pb, p,
            cuts=[480, 960, 1440],
            order=[0.48, 0.0, 0.0, 0.48],
            lag=0.34,
            blur=28,
            direction=[-1, -1, 1, 1],
            axis="y",
        )

    # Beat 6: Sculptural Brand Finale + 1.60s completely stationary clean hold (f1245..f1410)
    return _render_beat6_finale(_SURF_A, t, frame)


def build_audio_plan(work_dir: Path):
    """Build 129.0 BPM KV - Pool (CC BY 4.0) unbroken build -> Beat 32 Drop @ 14.88s ->
    downbeat bar-10 to bar-71 splice @ 18.60s -> Beat 44 closing hit @ 20.47s + V4 studio foley."""
    active_bed = st.music_cut(
        str(MUSIC_PATH),
        [
            (0, 0.0536),
            (1116, 132.147),  # Exact bar 10 (18.60s) -> bar 71 (132.147s), landing b288 dead-on f1228 (20.47s)!
        ],
        seconds=22.30,
        fps=FPS,
        overlap=0.030,
    )
    total_samples = round(SECONDS * st.RATE)
    bed = np.zeros((total_samples, 2), dtype=np.float32)
    bed[: len(active_bed)] = active_bed

    fx_files = foley.generate_studio_foley(work_dir / "foley")
    f = lambda k: str(fx_files[k])

    cues = [
        # Beat 1 (Locked V3): Rhythmic player pill snaps + fx.split reveal into obsidian Android phone
        st.Cue(f("taptic_click"), 14, 4.0, 0.0, 0.075, -15.5, "Spotify pill snaps in", pan=-0.28, speed=0.95),
        st.Cue(f("taptic_click"), 42, 4.0, 0.0, 0.075, -15.5, "Apple Music pill snaps in", pan=0.28, speed=1.08),
        st.Cue(f("taptic_click"), 70, 4.0, 0.0, 0.075, -15.0, "Tidal & Local pills lock", pan=0.0, speed=1.18),
        st.Cue(f("air_whoosh"), 140, 220.0, 0.0, 0.48, -11.5, "fx.split reveals obsidian Android phone", pan=-0.12),
        # Beat 2 (Locked V3): Android gesture swipes + Maps touch-drag dock + YT Music live switch
        st.Cue(f("taptic_click"), 214, 4.0, 0.0, 0.075, -17.5, "Compact lyric strip advances over Chat", pan=-0.22),
        st.Cue(f("air_whoosh"), 302, 220.0, 0.0, 0.40, -14.5, "Android gesture swipe to Maps", pan=-0.28, speed=1.30),
        st.Cue(f("taptic_click"), 366, 4.0, 0.0, 0.075, -14.0, "Slim lyric bar docks below Maps banner", pan=-0.25, speed=0.92),
        st.Cue(f("air_whoosh"), 442, 220.0, 0.0, 0.40, -14.5, "Android gesture swipe to Article", pan=-0.28, speed=1.35),
        st.Cue(f("taptic_click"), 478, 4.0, 0.0, 0.075, -14.0, "Live player switch to YouTube Music", pan=-0.22, speed=1.22),
        # V4 Beat 3: fx.bands into bright studio (f549), +0.4s one-tap sync snap (f626), Studio Version ✓ (f648)
        st.Cue(f("band_slice"), 549, 110.0, 0.0, 0.30, -10.5, "fx.bands slice into Off-beat lyrics? macro", pan=0.0),
        st.Cue(f("sync_lock"), 626, 5.0, 0.0, 0.36, -9.8, "+0.4s one-tap snap locks dead onto vocal beat", pan=-0.12),
        st.Cue(f("taptic_click"), 648, 4.0, 0.0, 0.075, -11.5, "Version switcher snaps to Studio Version", pan=0.28, speed=1.15),
        # V4 Beat 4: fx.coarse_cut (f704), Japanese L->R glass-prism scan sweep (f746), Korean fx.Transfer morph (f818)
        st.Cue(f("band_slice"), 704, 110.0, 0.0, 0.28, -12.0, "fx.coarse_cut into Sing every language studio", pan=0.0, speed=0.92),
        st.Cue(f("prism_sweep"), 746, 340.0, 0.0, 0.90, -10.5, "Emerald glass-prism beam sweeps Japanese lyric", pan=0.0),
        st.Cue(f("ink_shimmer"), 820, 180.0, 0.0, 0.62, -11.0, "fx.Transfer morphs Japanese into Korean + BYOK", pan=0.08, speed=1.08),
        # V4 Beat 5: Cellular fx.Front drop (f893), Word-by-word Aha! toggle snap (f948), Landscape phone pull-back (f1118)
        st.Cue(f("stage_bloom"), 893, 420.0, 0.0, 0.88, -8.5, "Cellular fx.Front stage eruption onto chorus drop", pan=0.0),
        st.Cue(f("sync_lock"), 948, 5.0, 0.0, 0.32, -11.5, "Standard line -> Word-by-word Karaoke toggle snap", pan=0.0, speed=1.16),
        st.Cue(f("air_whoosh"), 1120, 220.0, 0.0, 0.44, -12.0, "Cinema pull-back to horizontal Landscape Standby phone", pan=0.0, speed=1.08),
        # Beat 6 (Locked V3): Vertical fx.bands parting on Beat 44 closing hit (f1228) + sculptural resolve chord
        st.Cue(f("band_slice"), 1228, 110.0, 0.0, 0.30, -11.0, "fx.bands vertical parting into studio finale", pan=0.0, speed=0.95),
        st.Cue(f("finale_resolve"), 1232, 12.0, 0.0, 0.92, -12.5, "Sculptural brand lockup resolve chord", pan=0.0),
    ]

    ducks = [
        (549, 0.06, 0.16, 2.4),
        (626, 0.06, 0.18, 2.8),
        (746, 0.08, 0.22, 2.2),
        (893, 0.12, 0.14, 2.2),
    ]
    return bed, cues, ducks


def save_hero_stills(out_dir: Path, *, audit_extra: bool = False) -> list[Path]:
    """Render and save all 7 crisp 1080p V4 hero keyframe PNGs (plus optional extra audit stills)."""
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

    if audit_extra:
        audit_dir = FILM_DIR / "work" / "audit"
        audit_dir.mkdir(parents=True, exist_ok=True)
        for name, f in AUDIT_EXTRA_STILLS:
            rgb = scene(f / FPS, f)
            bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
            p = audit_dir / f"{name}.png"
            cv2.imwrite(str(p), bgr)
            print(f"Saved audit still: {p} (frame {f}, {f/FPS:.2f}s)")
    return paths


def save_contact_sheet(movie_path: Path, out_path: Path, cols: int = 4, rows: int = 4) -> None:
    """Build a crisp annotated 4x4 contact sheet sampled evenly across the exported MP4."""
    cap = cv2.VideoCapture(str(movie_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open {movie_path}")
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    n = cols * rows
    indices = [round(18 + i * (total - 38) / (n - 1)) for i in range(n)]
    tw, th = 480, 270
    pad = 12
    header_h = 54
    sheet_w = cols * tw + (cols + 1) * pad
    sheet_h = header_h + rows * th + (rows + 1) * pad
    sheet = np.full((sheet_h, sheet_w, 3), 18, dtype=np.uint8)

    cv2.putText(
        sheet,
        "Floating Lyrics - Master Launch Film V4 (01-launch) | 1920x1080 @ 60fps | 23.5s",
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
    parser = argparse.ArgumentParser(description="Build Floating Lyrics 01-launch Master Film V4")
    parser.add_argument("--stills-only", action="store_true", help="Only render the 7 hero keyframe PNGs")
    parser.add_argument("--audit-extra", action="store_true", help="Also render intermediate audit PNGs to work/audit/")
    parser.add_argument("--audio-only", action="store_true", help="Reuse existing picture-<revision>.mp4 and mix audio + stills + contact sheet")
    parser.add_argument("--revision", default="v4", help="Build revision tag")
    args = parser.parse_args()

    out_dir = FILM_DIR / "out"
    work_dir = FILM_DIR / "work"
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    if args.stills_only:
        save_hero_stills(out_dir, audit_extra=args.audit_extra)
        return

    cuts = [126, 157, 293, 433, 540, 559, 698, 704, 712, 885, 911, 1116, 1220, 1245]

    pic_mp4 = work_dir / f"picture-{args.revision}.mp4"
    if not args.audio_only:
        if pic_mp4.exists():
            pic_mp4.unlink()
        print(f"Rendering V4 cinema master picture ({TOTAL_FRAMES} frames @ 1920x1080 60fps Rec.709)...")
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
    print("Mixing 129 BPM score (KV - Pool) + V4 studio procedural foley (-14.5 LUFS)...")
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

    save_hero_stills(out_dir, audit_extra=args.audit_extra)
    save_contact_sheet(final_mp4, out_dir / "contact-sheet.png")
    print(f"V4 Master Launch Film complete: {final_mp4}")


if __name__ == "__main__":
    main()
