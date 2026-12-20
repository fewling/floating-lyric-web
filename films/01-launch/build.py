"""Floating Lyrics — Master Launch Film V7 (01-launch)
Apple / Linear / Spotify-caliber 1920x1080 @ 60fps progressive Rec.709 H.264 MP4 + 48kHz stereo AAC.

V7 preserves 100% of V6's thrilling visual match-cuts, dynamic phone choreography, real Window
Configs Tab (all 3 non-Special sections), Free-Form Resize, and zero-dropped-feature accuracy while
delivering a 100% commercial-grade AUDIO & BEAT-LOCK overhaul grounded in Cinetic's studio rules:
  - Music: Sophisticated (Mixkit Stock Music Free License, exact 130.0 BPM = 27.69f/beat, 110.77f/bar) —
    starts instantaneously on the glossy -10.1 dB commercial EDM groove (b008 = 4.043s) on frame 0,
    explodes on a SINGLE seamless splice into the +6.5 dB climax drop (b200 = 92.658s) at f997 (Bar 9),
    peaks at f1108 (Bar 10, -4.9 dB), shrinks into the Landscape Standby phone at f1218 (Bar 11), and
    resolves cleanly on its natural musical chord tail at f1329 (Bar 12, b212 = 98.197s).
  - Custom Music Hook: Pass `--music <path>` to swap in a custom Suno Pro / mastered track anytime.
  - 100% Mixkit Commercial Studio SFX (pro_audio.py): 14 verified Mixkit SFX Free License clips
    strictly following `sound-design.md` — dry UI clicks <= 180 ms decay, sweeps <= 340 ms, zero
    raw field-mic recordings, zero synthetic sine chimes, restrained 0.85 events/sec pacing, subtle
    83-100 ms musical breath dips before major slams, and a 100% MUSIC-ONLY final 2.65s End Mark!

Usage:
    python films/01-launch/build.py --stills-only --audit-extra
    python films/01-launch/build.py --revision v7
    python films/01-launch/build.py --revision v7-suno --music path/to/custom-track.wav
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

# ── Master Timeline Constants (Sophisticated @ 130.0 BPM = 27.692f/beat, 110.769f/bar) ──
SECONDS = 24.8
FPS = tokens.FPS
TOTAL_FRAMES = round(SECONDS * FPS)  # 1488 frames

MIXKIT_DIR = FILM_DIR / "audio" / "downloads" / "mixkit"
DEFAULT_MUSIC_PATH = MIXKIT_DIR / "mixkit-58-sophisticated.mp3"

# 8 Hero Keyframe Stills for Visual Director Self-Audit (includes 2 mid-transition match-cut stills!)
HERO_STILLS = [
    ("01-any-player", 90),                    # 1.50s: "Any music player." + 6 player ecosystem pills
    ("02-phone-right-article", 366),          # 6.10s: Dynamic phone shift RIGHT (x=65%) on bright Article + YT Music flip
    ("03-resize-and-window-configs", 554),    # 9.23s: Live 3-section Window Configs Tab (Styling + Visibilities + Translation)
    ("04-one-tap-sync", 764),                 # 12.73s: "Locked in one tap." waveform snapped On beat + Studio Version ✓
    ("05-playhead-prism-matchcut", 844),      # 14.07s: MID-TRANSITION MATCH-CUT — playhead laser wiping bright studio -> JP AI Translation!
    ("06-kr-ai-translation", 956),            # 15.93s: Morphed Korean 밤하늘 아래 불빛이 번져 + Built-in AI · Shared Cache · Free/Pro
    ("07-karaoke-shrink-matchcut", 1230),     # 20.50s: MID-TRANSITION MATCH-CUT — live Karaoke Stage shrinking into horizontal titanium phone!
    ("08-end-mark", 1440),                    # 24.00s: Sculptural 168px icon + "Any player. Any app. Never in your way." hold
]

# Extra intermediate frames inspected during V7 visual audit (written only to work/audit/)
AUDIT_EXTRA_STILLS = [
    ("audit-split-25d-swing", 118),           # 1.97s: High-velocity fx.split + 2.5D perspective swing + RGB chromatic split
    ("audit-maps-macro-punch", 264),          # 4.40s: 1.16x macro punch-in on Maps banner dodge ("Never in your way.")
    ("audit-act2a-resize", 464),              # 7.73s: Free-form corner resize stretch (tall 4-line card + corner grip glow)
    ("audit-configs-eject", 522),             # 8.70s: Explosive horizontal Window Configs card ejection from behind phone!
    ("audit-sync-shockwave", 740),            # 12.33s: Expanding emerald shockwave ring bursting across waveform on +0.4s snap!
    ("audit-landscape-settled", 1292),        # 21.53s: Settled horizontal Landscape Standby Phone on reflective desk
]

# Act 5: Tight 130.0 BPM Karaoke Stage lines (stage_t = t - 997/60, exact Bar 9..Bar 12!)
KARAOKE_LINES = [
    {
        # Beat 5A: flat whole-line 0.00..0.66s -> 1.16x macro punch into Word-by-word Karaoke at 0.68s (f1038!)
        "start": 0.00,
        "words": [
            ("The", 0.68, 0.84),
            ("city", 0.84, 1.04),
            ("settles", 1.04, 1.28),
            ("into", 1.28, 1.48),
            ("blue", 1.48, 1.80),
        ],
    },
    {
        # Beat 5B (Line 1 of 2, starts dead-on Bar 10 f1108 = 1.85s -4.9 dB track peak!)
        "start": 1.84,
        "words": [
            ("A", 1.86, 1.96),
            ("little", 1.96, 2.12),
            ("light", 2.12, 2.30),
            ("comes", 2.30, 2.44),
            ("drifting", 2.44, 2.60),
            ("through", 2.60, 2.76),
        ],
    },
    {
        # Beat 5B (Line 2 of 2): shifts full emerald -> midnight indigo + violet/amber concert rim!
        "start": 2.78,
        "words": [
            ("We", 2.78, 2.88),
            ("take", 2.88, 3.02),
            ("the", 3.02, 3.12),
            ("long", 3.12, 3.26),
            ("way", 3.26, 3.38),
            ("home", 3.38, 3.52),
            ("tonight", 3.52, 3.68),
        ],
    },
    {
        # Beat 5C (Bar 11 f1218 = 3.68s): seamlessly shrinks into horizontal Landscape Standby Android Phone!
        "start": 3.70,
        "words": [
            ("And", 3.72, 3.90),
            ("keep", 3.90, 4.14),
            ("the", 4.14, 4.30),
            ("quiet", 4.30, 4.66),
            ("in", 4.66, 4.84),
            ("our", 4.84, 5.04),
            ("sight", 5.04, 5.42),
        ],
    },
]

_SURF_A = surfaces.make_surface()
_SURF_B = surfaces.make_surface()
_SETTLED_FINALE_RGB: np.ndarray | None = None


# ── Act 1A (0.00s - 1.73s, f0..103): "Any Music Player." Hook on 130 BPM Pulse ──
def _render_act1_any_player(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    orbs = [
        (960.0 + 130.0 * math.sin(t * 1.9), 460.0, 800.0, "#105644", 0.58),
        (540.0, 260.0, 540.0, "#1B335E", 0.38),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1412", base_bot="#060A0A", orbs=orbs)
    c = surface.canvas

    p_head = st.arrive(t, 0.0, 0.18)
    sc = 1.09 - 0.09 * p_head
    c.save()
    c.translate(tokens.WIDTH / 2.0, 386.0)
    c.scale(sc, sc)
    typography.draw_two_tone_headline(
        c, "Any", "music player.", 0.0, 0.0, 128.0,
        tokens.argb("#6EE7B7", min(1.0, 0.45 + 0.55 * p_head)),
        tokens.argb("#FFFFFF", min(1.0, 0.45 + 0.55 * p_head)),
        tokens.FONT_BOLD, tracking=-0.040, blur_sigma=4.0 * (1.0 - p_head),
    )
    c.restore()

    # Snaps tight on 130 BPM 8th-note grid (all 6 player pills locked cleanly by 1.00s!)
    cinema.draw_player_ecosystem_row(c, t, y_center=596.0, start_t=0.14, step_s=0.155)

    if t >= 1.08:
        sub_p = st.arrive(t, 1.08, 1.32)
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


# ── Act 1B-Left (1.73s - 5.27s, f104..315): Chat (1.0x) -> Macro 1.16x Punch-In Maps! ──
def _render_act1_chat_and_maps(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Sculptural Android phone on LEFT (x=35%): live Chat typing (f104..207), then
    high-impact MACRO 1.16x PUNCH-IN onto the upper half as Maps whips in (f208..315)!"""
    local_t = max(0.0, t - 104 / FPS)
    is_maps = frame >= 208
    o_col = "#0E4C68" if is_maps else "#105242"

    orbs = [
        (640.0 + 50.0 * math.sin(local_t * 0.9), 480.0, 780.0, o_col, 0.56),
        (1460.0, 280.0, 620.0, "#152647", 0.36),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    if frame < 208:
        app_from, app_to, swipe_p = 0, 0, 0.0
        app_lt = max(0.0, t - 122 / FPS)
    elif frame < 224:
        app_from, app_to = 0, 1
        swipe_p = st.travel(t, 208 / FPS, 224 / FPS, power=2.3)
        app_lt = 0.0
    else:
        app_from, app_to, swipe_p = 1, 1, 0.0
        app_lt = max(0.0, t - 224 / FPS)

    ov_in = st.arrive(t, 114 / FPS, 134 / FPS)
    top_slot_chat = 108.0
    maps_open_slot = 186.0

    if frame < 230:
        ov_y = top_slot_chat - 22.0 * (1.0 - ov_in)
        drag_touch_p = 0.0
    elif frame < 264:
        dp = st.travel(t, 232 / FPS, 260 / FPS, power=2.1)
        ov_y = st.mix(top_slot_chat, maps_open_slot, dp)
        drag_touch_p = math.sin(math.pi * st.phase(t, 230 / FPS, 264 / FPS))
    else:
        ov_y = maps_open_slot
        drag_touch_p = 0.0

    small_hours = [
        "The city settles into blue",
        "A little light comes drifting through",
        "We take the long way home tonight",
        "And keep the quiet in our sight",
    ]
    if frame < 172:
        l_idx, l_dy = 0, 0.0
    elif frame < 242:
        l_idx = 1
        l_dy = 22.0 * (1.0 - st.arrive(t, 172 / FPS, 172 / FPS + 0.20))
    else:
        l_idx = 2
        l_dy = 22.0 * (1.0 - st.arrive(t, 242 / FPS, 242 / FPS + 0.20))

    strip_rect = cinema.draw_sculptural_android_phone(
        c, 668.0, 540.0, w=424.0, h=906.0,
        app_from=app_from, app_to=app_to, swipe_p=swipe_p, app_local_t=app_lt,
        overlay_y_rel=ov_y, overlay_alpha=ov_in, overlay_source=("Spotify", "#1DB954"),
        active_line=small_hours[l_idx], next_line=small_hours[l_idx + 1],
        line_slide_dy=l_dy, drag_touch_p=drag_touch_p, t=t,
    )

    tx = 1044.0
    if 120 <= frame < 218:
        p1 = st.arrive(t, 120 / FPS, 138 / FPS)
        p2 = st.arrive(t, 132 / FPS, 150 / FPS)
        ex = 1.0 - st.travel(t, 204 / FPS, 218 / FPS)
        a1, a2 = p1 * ex, p2 * ex
        if a1 > 0.01:
            typography.draw_text(c, "On your phone.", tx, 454.0 + 18.0 * (1.0 - p1), 76.0, tokens.argb("#FFFFFF", a1), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p1))
        if a2 > 0.01:
            typography.draw_text(c, "Over any app.", tx, 542.0 + 18.0 * (1.0 - p2), 76.0, tokens.argb("#6EE7B7", a2), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p2))
            typography.draw_text(c, "Reply to messages without leaving the song.", tx, 620.0 + 12.0 * (1.0 - p2), 24.0, tokens.argb("#9CB5AA", 0.92 * a2), tokens.FONT_REGULAR, center_y=True)
            surfaces.draw_pill(c, tx, 668.0, "Playing from Spotify", bg_color=tokens.argb("#11261E", 0.92 * a2), text_color=tokens.argb("#A7F3D0", a2), border_color=tokens.argb("#1DB954", 0.55 * a2), size=17.0, height=42.0, pad_x=20.0, dot_color=tokens.argb("#1DB954", a2))
    elif frame >= 218:
        p1 = st.arrive(t, 218 / FPS, 236 / FPS)
        p2 = st.arrive(t, 230 / FPS, 248 / FPS)
        if p1 > 0.01:
            typography.draw_text(c, "Never in", tx, 388.0 + 18.0 * (1.0 - p1), 72.0, tokens.argb("#FFFFFF", p1), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p1))
        if p2 > 0.01:
            typography.draw_text(c, "your way.", tx, 470.0 + 18.0 * (1.0 - p2), 72.0, tokens.argb("#6EE7B7", p2), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p2))
            typography.draw_text(c, "Compact, translucent, glides anywhere.", tx, 542.0 + 12.0 * (1.0 - p2), 22.5, tokens.argb("#9CB5AA", 0.92 * p2), tokens.FONT_REGULAR, center_y=True)
            surfaces.draw_pill(c, tx, 590.0, "Zero obstruction on Maps", bg_color=tokens.argb("#0E2532", 0.92 * p2), text_color=tokens.argb("#BAE6FD", p2), border_color=tokens.argb("#38BDF8", 0.50 * p2), size=16.5, height=40.0, pad_x=18.0, dot_color=tokens.argb("#38BDF8", p2))

    rgb = surface.to_rgb()
    if 258 <= frame <= 278:
        u = (frame - 258) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in strip_rect), math.sin(math.pi * u) * 0.78, radius=26.0, corner_radius=20.0)

    # Dynamic Macro 1.16x punch-in onto the upper half of the phone during Maps!
    if frame >= 208:
        pz = st.arrive(t, 208 / FPS, 230 / FPS)
        zoom = 1.0 + 0.16 * pz
        rgb = transitions.zoom_crop_plate(rgb, zoom=zoom, cx=860.0, cy=360.0)
        if 208 <= frame <= 220:
            vel = math.sin(math.pi * (frame - 208) / 12.0)
            rgb = transitions.directional_motion_blur(rgb, dx=22.0 * vel, dy=0.0)

    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 1B-Right (5.27s - 6.87s, f316..411): Dynamic Phone Shift RIGHT (x=65%) on Bright Article! ──
def _render_act1_right_article(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Phone slams to RIGHT (cx=1252px = 65.2% W) while crisp editorial copy anchors LEFT (x=188px)."""
    local_t = max(0.0, t - 316 / FPS)
    orbs = [
        (1260.0 + 40.0 * math.sin(local_t * 0.8), 520.0, 780.0, "#145A48", 0.56),
        (420.0, 320.0, 620.0, "#1E294E", 0.40),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    is_yt = frame >= 352  # Live player flips Spotify -> YouTube Music!
    ov_source = ("YouTube Music", "#FF2D46") if is_yt else ("Spotify", "#1DB954")

    strip_rect = cinema.draw_sculptural_android_phone(
        c, 1252.0, 540.0, w=424.0, h=906.0,
        app_from=2, app_to=2, swipe_p=0.0, app_local_t=local_t,
        overlay_y_rel=54.0, overlay_alpha=1.0, overlay_source=ov_source,
        active_line="And keep the quiet in our sight",
        next_line="The pages turn, the music stays",
        line_slide_dy=0.0, drag_touch_p=0.0, t=t,
    )

    tx = 188.0
    p1 = st.arrive(t, 322 / FPS, 340 / FPS)
    p2 = st.arrive(t, 334 / FPS, 352 / FPS)
    if p1 > 0.01:
        typography.draw_text(c, "Keep scrolling.", tx, 454.0 + 18.0 * (1.0 - p1), 74.0, tokens.argb("#FFFFFF", p1), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.0 * (1.0 - p1))
    if p2 > 0.01:
        typography.draw_text(c, "Stay in sync.", tx, 538.0 + 18.0 * (1.0 - p2), 74.0, tokens.argb("#6EE7B7", p2), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.0 * (1.0 - p2))
        typography.draw_text(c, "Switch players anytime — lyrics follow instantly.", tx, 616.0 + 12.0 * (1.0 - p2), 23.0, tokens.argb("#9CB5AA", 0.92 * p2), tokens.FONT_REGULAR, center_y=True)
        pl_lbl = "Switched to YouTube Music" if is_yt else "Playing from Spotify"
        pl_col = "#FF2D46" if is_yt else "#1DB954"
        pl_bg = "#2C1217" if is_yt else "#11261E"
        pl_fg = "#FECDD3" if is_yt else "#A7F3D0"
        surfaces.draw_pill(c, tx, 666.0, pl_lbl, bg_color=tokens.argb(pl_bg, 0.94 * p2), text_color=tokens.argb(pl_fg, p2), border_color=tokens.argb(pl_col, 0.68 * p2), size=17.0, height=42.0, pad_x=20.0, dot_color=tokens.argb(pl_col, p2))

    rgb = surface.to_rgb()
    if 352 <= frame <= 372:
        u = (frame - 352) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in strip_rect), math.sin(math.pi * u) * 0.82, color_hex="#FF4D6D", radius=26.0, corner_radius=20.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 2A (7.03s - 8.60s, f422..515): Elastic Pull + Free-Form Corner Resize! ──
def _render_act2a_resize(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    rgb = cinema.draw_act2a_freeform_resize(surface, t, frame, f_start=422, f_end=516)
    in_p = st.arrive(t, 422 / FPS, 442 / FPS)
    stretch_breath = 0.035 * math.sin(math.pi * st.phase(t, 434 / FPS, 504 / FPS))
    zoom = 1.07 - 0.07 * in_p + stretch_breath
    return transitions.zoom_crop_plate(rgb, zoom=zoom, cx=760.0, cy=420.0)


# ── Act 2B (8.60s - 11.08s, f516..664): Explosive Card Ejection Window Configs Tab! ──
def _render_act2b_configs(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    rgb = cinema.draw_act2b_window_configs(surface, t, frame, f_start=516, f_vis=568, f_trans=616, f_end=665)
    if 516 <= frame <= 522:
        vel = math.sin(math.pi * (frame - 516) / 6.0)
        rgb = transitions.directional_motion_blur(rgb, dx=16.0 * vel, dy=0.0)
    return rgb


# ── Act 3 (11.08s - 13.40s, f665..803): One-Tap Sync + Expanding Emerald Shockwave Ring! ──
def _render_act3_one_tap_sync(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    cinema.fill_studio_paper(surface)
    c = surface.canvas

    snap_f = 734    # 12.233s: +0.4s tactile snap + expanding emerald shockwave ring!
    studio_f = 758  # 12.633s: Studio Version ✓
    is_locked = frame >= snap_f
    is_studio = frame >= studio_f

    lock_p = st.arrive(t, snap_f / FPS, (snap_f + 12) / FPS) if is_locked else 0.0
    dolly_p = st.arrive(t, 665 / FPS, 695 / FPS)
    sc = 1.04 - 0.04 * dolly_p

    h_in = st.arrive(t, 667 / FPS, 683 / FPS)
    if not is_locked:
        hy = 136.0 + 14.0 * (1.0 - h_in)
        typography.draw_two_tone_headline(
            c, "Off-beat", "lyrics?", tokens.WIDTH / 2.0, hy, 74.0,
            tokens.argb("#B45309", h_in), tokens.argb(tokens.INK, h_in),
            tokens.FONT_BOLD, tracking=-0.036,
        )
    else:
        hp = st.arrive(t, snap_f / FPS, (snap_f + 12) / FPS)
        hy = 136.0 + 12.0 * (1.0 - hp)
        typography.draw_two_tone_headline(
            c, "Locked in", "one tap.", tokens.WIDTH / 2.0, hy, 74.0,
            tokens.argb(tokens.INK, hp), tokens.argb(tokens.BRAND_GREEN, hp),
            tokens.FONT_BOLD, tracking=-0.036,
        )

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
        shadow_strength=1.18, emerald_rim=0.22 + 0.76 * emerald_charge,
    )

    c.save()
    c.clipRRect(rrect, doAntiAlias=True)

    surfaces.draw_app_icon(c, card_x + 48, card_y + 34, 48, shadow=False)
    typography.draw_text(c, "Small Hours", card_x + 114, card_y + 49, 26.0, tokens.argb("#F2FAF6", 0.96), tokens.FONT_BOLD, center_y=True)
    typography.draw_text(c, "Live Lyric Timing  ·  130 BPM", card_x + 114, card_y + 76, 16.0, tokens.argb("#91ABA0", 0.85), tokens.FONT_SEMIBOLD, center_y=True)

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

    wf_x, wf_y, wf_w, wf_h = card_x + 48, card_y + 128, card_w - 96, 152.0
    wf_rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(wf_x, wf_y, wf_w, wf_h), 24.0, 24.0)
    c.drawRRect(wf_rr, sk.Paint(AntiAlias=True, Color=tokens.argb("#0A1210", 0.95)))
    c.drawRRect(wf_rr, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.3, Color=tokens.argb("#FFFFFF", 0.09)))

    c.save()
    c.clipRRect(wf_rr, doAntiAlias=True)

    playhead_x = wf_x + wf_w * 0.50
    beat_px = 186.0
    scroll_px = ((t * 130.0 / 60.0) % 1.0) * beat_px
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
            wave_hit = math.exp(-((dist_ph - shock_rad) / 68.0) ** 2) * (1.0 - shock_u)
            amp += 16.0 * wave_hit
        amp = min(33.0, amp)
        passed = bx <= playhead_x
        bcol = tokens.argb("#34D399" if passed else "#3B5950", 0.92 if passed else 0.48) if is_locked else tokens.argb("#F59E0B" if passed else "#4B4436", 0.72 if passed else 0.40)
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bx, wf_mid - amp, 6.5, amp * 2.0), 3.25, 3.25), sk.Paint(AntiAlias=True, Color=bcol))

    if 0.0 < shock_u < 1.0:
        ring_a = (1.0 - shock_u) ** 1.4
        c.drawCircle(playhead_x, wf_y + wf_h * 0.5, shock_rad, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=5.0 * ring_a + 1.5, Color=tokens.argb("#6EE7B7", 0.92 * ring_a)))
        c.drawCircle(playhead_x, wf_y + wf_h * 0.5, shock_rad * 0.78, sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.5 * ring_a, Color=tokens.argb("#FFFFFF", 0.65 * ring_a)))

    misalign_px = -212.0 * (1.0 - lock_p)
    blk_x = playhead_x + misalign_px
    blk_w = 196.0 if not is_locked else 218.0
    blk_y = wf_y + 12.0
    blk_h = 32.0
    blk_bg = "#124A37" if is_locked else "#523010"
    blk_bd = "#34D399" if is_locked else "#F59E0B"
    blk_fg = "#A7F3D0" if is_locked else "#FDE68A"
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(blk_x, blk_y, blk_w, blk_h), 9.0, 9.0), sk.Paint(AntiAlias=True, Color=tokens.argb(blk_bg, 0.96)))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(blk_x, blk_y, blk_w, blk_h), 9.0, 9.0), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8, Color=tokens.argb(blk_bd, 0.95)))
    typography.draw_text(
        c, "LYRIC  ·  ON BEAT" if is_locked else "LYRIC  ·  -0.4s EARLY",
        blk_x + blk_w / 2.0, blk_y + blk_h / 2.0, 13.5, tokens.argb(blk_fg, 1.0),
        tokens.FONT_BOLD, align=0.5, tracking=0.04, center_y=True,
    )

    if lock_p < 0.85:
        gap_a = 1.0 - lock_p
        arr_y = wf_y + 60.0
        c.drawLine(blk_x, arr_y, playhead_x - 6.0, arr_y, sk.Paint(AntiAlias=True, Color=tokens.argb("#FBBF24", 0.95 * gap_a), StrokeWidth=2.6))
        c.drawCircle(blk_x, arr_y, 4.5, sk.Paint(AntiAlias=True, Color=tokens.argb("#FBBF24", gap_a)))
        ah = sk.Path()
        ah.moveTo(playhead_x - 4.0, arr_y)
        ah.lineTo(playhead_x - 13.0, arr_y - 5.0)
        ah.lineTo(playhead_x - 13.0, arr_y + 5.0)
        ah.close()
        c.drawPath(ah, sk.Paint(AntiAlias=True, Color=tokens.argb("#FBBF24", 0.95 * gap_a)))
        mid_x = (blk_x + playhead_x) * 0.5
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(mid_x - 28, arr_y - 10, 56, 20), 6, 6), sk.Paint(AntiAlias=True, Color=tokens.argb("#0A1210", 0.92 * gap_a)))
        typography.draw_text(c, "-0.4s", mid_x, arr_y, 13.0, tokens.argb("#FDE68A", gap_a), tokens.FONT_BOLD, align=0.5, center_y=True, tnum=True)

    ignite = st.travel(t, 792 / FPS, 804 / FPS) if frame >= 792 else 0.0
    ph_col = "#6EE7B7" if is_locked else "#FFFFFF"
    c.drawLine(playhead_x, wf_y + 4, playhead_x, wf_y + wf_h - 4, sk.Paint(AntiAlias=True, Color=tokens.argb(ph_col, 0.25 + 0.55 * ignite), StrokeWidth=10.0 + 12.0 * ignite))
    c.drawLine(playhead_x, wf_y + 4, playhead_x, wf_y + wf_h - 4, sk.Paint(AntiAlias=True, Color=tokens.argb("#FFFFFF" if ignite > 0.3 else ph_col, 0.98), StrokeWidth=3.0 + 3.0 * ignite))
    cap = sk.Path()
    cap.moveTo(playhead_x, wf_y + 15)
    cap.lineTo(playhead_x - 8, wf_y + 4)
    cap.lineTo(playhead_x + 8, wf_y + 4)
    cap.close()
    c.drawPath(cap, sk.Paint(AntiAlias=True, Color=tokens.argb(ph_col, 1.0)))

    c.restore()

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
    typography.draw_text(c, lyric_main, card_x + 102 + drift_dx, band_t + 54, 54.0, tokens.argb("#E6FFF3" if is_locked else "#FDE68A", 1.0), tokens.FONT_BOLD, tracking=-0.028, center_y=True)
    typography.draw_text(c, lyric_sub, card_x + 102 + drift_dx, band_t + 104, 20.0, tokens.argb("#86EFAC" if is_locked else "#FCD34D", 0.88), tokens.FONT_SEMIBOLD, center_y=True)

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
    if nudge_press > 0.05:
        tcx = (r_plus[0] + r_plus[2]) * 0.5
        tcy = (r_plus[1] + r_plus[3]) * 0.5
        c.drawCircle(tcx, tcy, 24.0 + 18.0 * (1.0 - nudge_press), sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=2.4, Color=tokens.argb("#A7F3D0", 0.82 * nudge_press)))

    px = r_plus[2] + 22
    typography.draw_text(c, "Saved per track" if is_locked else "Tap to nudge timing", px, py + 29.0, 19.0, tokens.argb("#9CB5AA", 0.90), tokens.FONT_SEMIBOLD, center_y=True)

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
    if snap_f <= frame <= snap_f + 32:
        u = (frame - snap_f) / 32.0
        gain = math.sin(math.pi * u) * 0.95
        rgb = transitions.emerald_contact_spill(rgb, (round(band_l), round(band_t), round(band_r), round(band_b)), gain, radius=38.0, corner_radius=24.0)
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in r_plus), gain * 1.08, radius=32.0, corner_radius=29.0)
    if studio_f <= frame <= studio_f + 24:
        u = (frame - studio_f) / 24.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in sw_rect), math.sin(math.pi * u) * 0.88, radius=32.0, corner_radius=29.0)
    return rgb


# ── Act 4 (13.40s - 16.62s, f804..996): Playhead-to-Prism Match-Cut -> Chromatic KR Morph! ──
def _render_act4_ai_translation(
    surface: surfaces.DirectSurface,
    t: float,
    frame: int,
    *,
    external_beam_x: float | None = None,
) -> np.ndarray:
    """Accuracy-Fixed AI Translation (ZERO Offline Pronunciation / ZERO BYOK!):
    - f804..874: Full-height emerald playhead laser wipes bright Act 3 -> nocturnal JP AI Translation.
    - f902..934: Explosive fx.Transfer ink burst + chromatic trail morphs JP -> KR AI Translation."""
    local_t = max(0.0, t - 804 / FPS)
    is_kr_phase = frame >= 902
    orbs = [
        (960.0 + 130.0 * math.sin(local_t * 1.1), 410.0, 820.0, "#105844" if not is_kr_phase else "#144A68", 0.58),
        (1460.0 - 90.0 * math.cos(local_t * 0.9), 760.0, 680.0, "#1A3260" if not is_kr_phase else "#105844", 0.48),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0C1715", base_bot="#070C0C", orbs=orbs)
    c = surface.canvas

    pre_fade = 1.0 - st.travel(t, 982 / FPS, 996 / FPS) if frame >= 982 else 1.0
    head_in = 1.0 if external_beam_x is not None else st.arrive(t, 804 / FPS, 820 / FPS)
    head_a = head_in * pre_fade

    if head_a > 0.01:
        typography.draw_two_tone_headline(
            c, "Sing", "every language.", tokens.WIDTH / 2.0, 128.0, 64.0,
            tokens.argb("#FFFFFF", head_a), tokens.argb("#6EE7B7", head_a),
            tokens.FONT_BOLD, tracking=-0.036,
        )
        lang_lbl = "KO  ->  EN   ·   Shared Instant Cache" if frame >= 910 else "JA  ->  EN   ·   Built-in AI Translation"
        l_adv, _ = typography.measure_text(lang_lbl, 16.5, tokens.FONT_SEMIBOLD)
        lw = l_adv + 54.0
        l_col = "#60A5FA" if frame >= 910 else "#34D399"
        l_bg = "#132942" if frame >= 910 else "#10352A"
        l_fg = "#BFDBFE" if frame >= 910 else "#A7F3D0"
        surfaces.draw_pill(
            c, (tokens.WIDTH - lw) / 2.0, 188.0, lang_lbl,
            bg_color=tokens.argb(l_bg, 0.92 * head_a), text_color=tokens.argb(l_fg, head_a),
            border_color=tokens.argb(l_col, 0.58 * head_a), size=16.5, height=38.0, pad_x=20.0,
            dot_color=tokens.argb(l_col, head_a),
        )

    charge_p = st.travel(t, 974 / FPS, 996 / FPS, power=2.0) if frame >= 974 else 0.0
    bar_rect = (320, 488, 1600, 496)
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(*bar_rect), 4.0, 4.0),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.34 + 0.66 * charge_p)),
    )

    rgb = surface.to_rgb()

    ms = cinema.build_multiscript_ink_transfers()
    ox, oy = ms["origin"]

    if frame < 902:
        rgb = cinema.composite_ink_mask(rgb, ms["m_jp"], (ox, oy), "#F5FFF9", alpha=1.0)
        rgb = cinema.composite_ink_mask(rgb, ms["m_jp_trans"], (ox, oy), "#A7F3D0", alpha=0.98)
    else:
        morph_p = st.travel(t, 902 / FPS, 934 / FPS, power=1.7)
        if morph_p < 1.0:
            cov_main = ms["t_jp_to_kr"].at(morph_p, sigma=1.15, gain=1.40)
            rgb = cinema.composite_ink_mask(rgb, cov_main, (ox, oy), "#F5FFF9", alpha=0.98)
        else:
            rgb = cinema.composite_ink_mask(rgb, ms["m_kr"], (ox, oy), "#F5FFF9", alpha=1.0)

        trans_p = st.travel(t, 906 / FPS, 938 / FPS, power=1.7)
        if trans_p < 1.0:
            cov_t = ms["t_trans_morph"].at(trans_p, sigma=1.12, gain=1.34)
            rgb = cinema.composite_ink_mask(rgb, cov_t, (ox, oy), "#A7F3D0", alpha=0.98)
        else:
            rgb = cinema.composite_ink_mask(rgb, ms["m_kr_trans"], (ox, oy), "#A7F3D0", alpha=0.98)

    pills_spec = [
        (822, "Built-in AI Translation", "#103A2D", "#7AE5BA", "#34D399", "#34D399"),
        (834, "Shared Instant Cache", "#143734", "#C8F5E3", "#6EE7B7", "#6EE7B7"),
        (846, "Free Daily  ·  Pro Unlimited", "#172A42", "#93C5FD", "#60A5FA", "#60A5FA"),
    ]
    patches = [cinema.build_glass_pill_patch(lbl, bg, fg, bd, dot) for _, lbl, bg, fg, bd, dot in pills_spec]
    pad = 44
    real_ws = [p.shape[1] - 2 * pad for p in patches]
    gap = 20
    total_w = sum(real_ws) + gap * (len(real_ws) - 1)
    cur_x = (tokens.WIDTH - total_w) // 2
    pill_cy = 774

    for (onset_f, _, _, _, _, _), patch, rw in zip(pills_spec, patches, real_ws):
        if frame >= onset_f and pre_fade > 0.02:
            rt = min(1.0, (t - onset_f / FPS) / 0.22)
            racked = fx.rack(patch, rt, shift=(0, 22), sigma=6.0, shutter=0.42)
            if pre_fade < 0.99:
                racked = np.rint(racked.astype(np.float32) * pre_fade).astype(np.uint8)
            ph, pw = racked.shape[:2]
            rgb = fx.over(rgb, racked, (cur_x - pad, pill_cy - ph // 2))
        cur_x += rw + gap

    if 908 <= frame <= 924:
        vel = math.sin(math.pi * (frame - 908) / 16.0)
        rgb = transitions.chromatic_edge_split(rgb, shift_px=round(5.0 * vel))

    if charge_p > 0.01:
        rgb = transitions.emerald_contact_spill(rgb, bar_rect, 0.50 + 1.80 * charge_p, color_hex="#4ADE80", radius=60.0)

    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 5A + 5B (16.62s - 20.31s, f997..1217): Macro Punch-In Word-by-Word + Dynamic Concert! ──
def _render_act5_ab_karaoke(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    stage_t = max(0.0, t - 997 / FPS)

    cmp_in = st.arrive(t, 1003 / FPS, 1015 / FPS)
    cmp_out = 1.0 - st.travel(t, 1072 / FPS, 1086 / FPS) if frame >= 1072 else 1.0
    cmp_alpha = cmp_in * cmp_out if frame < 1086 else 0.0
    is_word_mode = frame >= 1038  # 17.30s: 1.16x macro punch into Word-by-word Karaoke Aha!
    flip_glow = math.sin(math.pi * (frame - 1038) / 18.0) if 1038 <= frame <= 1056 else 0.0

    if frame < 1038:
        punch_z = 1.0
    elif frame < 1086:
        p_in = st.arrive(t, 1038 / FPS, 1050 / FPS)
        p_rel = st.travel(t, 1056 / FPS, 1086 / FPS)
        punch_z = 1.0 + 0.15 * p_in * (1.0 - 0.85 * p_rel)
    else:
        punch_z = 1.02

    # Shifts emerald -> midnight indigo + violet/amber concert rim across Bar 10 peak!
    pal_shift = st.travel(t, 1094 / FPS, 1216 / FPS, power=1.35) if frame >= 1094 else 0.0

    rgb = cinema.draw_v4_karaoke_stage(
        surface, t, stage_t, frame,
        lines=KARAOKE_LINES,
        track_title="Small Hours",
        artist="Floating Lyrics  ·  Studio",
        stage_duration=5.54,
        palette_shift=pal_shift,
        flat_line_mode=not is_word_mode,
        compare_pill_alpha=cmp_alpha,
        compare_is_karaoke=is_word_mode,
        compare_flip_glow=flip_glow,
        show_beat_dots=(1038 <= frame < 1084),
        punch_zoom=punch_z,
    )
    if 1038 <= frame <= 1044:
        rgb = transitions.chromatic_edge_split(rgb, shift_px=4)
    return rgb


# ── Act 5C (20.31s - 22.15s, f1218..1328): SEAMLESS PHYSICAL SHRINK-INTO-BEZEL MATCH-CUT! ──
def _render_act5_c_landscape_phone(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Continuously zooms-and-shrinks the live 1920x1080 full-bleed Karaoke Stage (1.72x -> 1.00x)
    right down into the sculptural horizontal obsidian-titanium Android phone bezel on the reflective desk!"""
    stage_t = max(0.0, t - 997 / FPS)
    pull_p = st.arrive(t, 1218 / FPS, 1256 / FPS)
    text_p = st.arrive(t, 1230 / FPS, 1254 / FPS)
    return cinema.draw_landscape_android_phone_stage(
        surface, t, stage_t, frame, lines=KARAOKE_LINES, pull_p=pull_p, text_p=text_p,
    )


# ── Act 6 (22.15s - 24.80s, f1329..1488): Spring-Overshoot Sculptural End Mark (1.60s static hold) ──
def _render_act6_finale(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    global _SETTLED_FINALE_RGB
    t_land = 1329 / FPS     # 22.150s (exact Bar 12 = b212 natural resolving chord!)
    t_settled = 1392 / FPS  # 23.200s -> 1.60s completely static hold through frame 1488 (24.80s)
    if frame >= 1392 and _SETTLED_FINALE_RGB is not None:
        return _SETTLED_FINALE_RGB
    rgb = cinema.draw_sculptural_finale(surface, t, t_land=t_land, t_settled=t_settled)
    if frame >= 1392:
        _SETTLED_FINALE_RGB = rgb.copy()
    return rgb


# ── Master Scene Router (V7: 100% V6 High-Adrenaline Transitions Locked to 130 BPM!) ──
def scene(t: float, frame: int) -> np.ndarray:
    """Render exact 1920x1080 uint8 sRGB frame."""
    # Act 1A: "Any music player." hook (f0..103)
    if frame < 104:
        return _render_act1_any_player(_SURF_A, t, frame)

    # Transition 1 (f104..131): High-velocity fx.split + radial zoom punch + RGB chromatic split + 2.5D perspective swing!
    if frame < 132:
        p = st.travel(t, 104 / FPS, 132 / FPS, power=2.1)
        pa = _render_act1_any_player(_SURF_A, t, frame)
        pb = _render_act1_chat_and_maps(_SURF_B, t, frame)
        yaw = 14.0 * (1.0 - p)
        zoom_punch = 1.0 + 0.16 * math.sin(math.pi * p)
        pb_3d = transitions.perspective_25d_swing(pb, yaw_deg=yaw, zoom=zoom_punch, blur_x=18.0 * math.sin(math.pi * p))
        out = fx.split(pa, pb_3d, p, axis="x", pivot=0.5, bend=0.32, roll=0.38)
        if 111 <= frame <= 123:
            vel = math.sin(math.pi * (frame - 111) / 12.0)
            out = transitions.chromatic_edge_split(out, shift_px=round(7.0 * vel))
        return out

    # Act 1B-Left: Live Chat (1.0x) -> Macro 1.16x Punch-In Maps (f132..315)
    if frame < 316:
        return _render_act1_chat_and_maps(_SURF_A, t, frame)

    # Transition 2 (f316..325): High-energy 10-frame staggered fx.bands slam shifting phone LEFT -> RIGHT!
    if frame < 326:
        p = st.travel(t, 316 / FPS, 326 / FPS, power=1.9)
        pa = _render_act1_chat_and_maps(_SURF_A, t, frame)
        pb = _render_act1_right_article(_SURF_B, t, frame)
        out = fx.bands(pa, pb, p, cuts=[260, 540, 820], order=[0.0, 0.25, 0.12, 0.38], lag=0.32, blur=32, direction=1, axis="x")
        if 318 <= frame <= 324:
            out = transitions.chromatic_edge_split(out, shift_px=5)
        return out

    # Act 1B-Right: Phone anchored RIGHT (x=65%) on bright Article + YT Music flip (f326..411)
    if frame < 412:
        return _render_act1_right_article(_SURF_A, t, frame)

    # Transition 2B (f412..421): Elastic whip-blur slam pulling phone back to center-left for Free-Form Resize!
    if frame < 422:
        p = st.travel(t, 412 / FPS, 422 / FPS, power=2.0)
        pa = _render_act1_right_article(_SURF_A, t, frame)
        pb = _render_act2a_resize(_SURF_B, t, frame)
        out = fx.bands(pa, pb, p, cuts=[340, 720], order=[0.20, 0.0, 0.30], lag=0.30, blur=34, direction=-1, axis="x")
        return transitions.directional_motion_blur(out, dx=20.0 * math.sin(math.pi * p), dy=0.0)

    # Act 2A: Free-Form Corner Resize with elastic breathing (f422..515)
    if frame < 516:
        return _render_act2a_resize(_SURF_A, t, frame)

    # Act 2B: Explosive Staggered Window Configs Tab Card Ejection & Live Morph (f516..659)
    if frame < 660:
        return _render_act2b_configs(_SURF_A, t, frame)

    # Transition 3 (f660..671): Musical 83ms breath dip + 12-frame Vertical Whip-Blur Chromatic Polarity Slam on Bar 6!
    if frame < 672:
        p = st.travel(t, 660 / FPS, 672 / FPS, power=1.9)
        pa = _render_act2b_configs(_SURF_A, t, frame)
        pb = _render_act3_one_tap_sync(_SURF_B, t, frame)
        return transitions.vertical_whip_slam(pa, pb, p)

    # Act 3: "Off-beat lyrics?" -> "+0.4s Emerald Shockwave" -> "Locked in one tap." + Studio Version ✓ (f672..803)
    if frame < 804:
        return _render_act3_one_tap_sync(_SURF_A, t, frame)

    # Transition 4 (f804..873): TRUE MATCH-CUT — Glowing Waveform Playhead Detaches & Sweeps L->R as Japanese Prism Beam!
    if frame < 874:
        if frame < 814:
            u = st.travel(t, 804 / FPS, 814 / FPS, power=2.0)
            beam_x = st.mix(960.0, 40.0, u)
            pa = _render_act3_one_tap_sync(_SURF_A, t, frame)
            return cinema.apply_glass_prism_beam(pa, beam_x, y_top=0, y_bot=tokens.HEIGHT, intensity=0.85 + 0.35 * u)
        else:
            u = st.travel(t, 814 / FPS, 874 / FPS, power=1.18)
            beam_x = st.mix(40.0, 1890.0, u)
            pa = _render_act3_one_tap_sync(_SURF_A, t, frame)
            pb = _render_act4_ai_translation(_SURF_B, t, frame, external_beam_x=beam_x)
            xx = np.arange(tokens.WIDTH, dtype=np.float32)[None, :]
            mask = np.clip((beam_x - xx) / 22.0, 0.0, 1.0)[..., None]
            comp = np.rint(pa.astype(np.float32) * (1.0 - mask) + pb.astype(np.float32) * mask).clip(0, 255).astype(np.uint8)
            beam_int = 1.15 * (math.sin(math.pi * min(1.0, max(0.05, u))) ** 0.45)
            return cinema.apply_glass_prism_beam(comp, beam_x, y_top=0, y_bot=tokens.HEIGHT, intensity=beam_int)

    # Act 4 (f874..990): Japanese settled -> Chromatic fx.Transfer ink burst into Korean + Free/Pro AI pills!
    if frame < 991:
        return _render_act4_ai_translation(_SURF_A, t, frame)

    # Transition 5 (f991..1011): Gentle 100ms breath dip -> Cellular fx.Front + Chromatic Drop dead-on Bar 9 (f997)!
    if frame < 1012:
        p = st.travel(t, 991 / FPS, 1012 / FPS, power=2.1)
        pa = _render_act4_ai_translation(_SURF_A, t, frame)
        pb = _render_act5_ab_karaoke(_SURF_B, t, frame)
        front = cinema.build_stage_eruption_front()
        cover, rim = front.at(p, softness=0.030, width=0.042)
        out = fx.matte(pa, pb, cover)
        out = fx.spill(out, rim, tokens.rgb("#4ADE80"), radius=38.0, gain=0.82)
        if 996 <= frame <= 1004:
            out = transitions.chromatic_edge_split(out, shift_px=6)
        return out

    # Act 5A & 5B: 1.16x Macro Punch-In Word-by-Word Aha! + Dynamic Concert Palette 2-Line Sweep (f1012..1217)
    if frame < 1218:
        return _render_act5_ab_karaoke(_SURF_A, t, frame)

    # Act 5C: SEAMLESS PHYSICAL SHRINK-INTO-TITANIUM-BEZEL MATCH-CUT into Landscape Standby Phone! (f1218..1321)
    if frame < 1322:
        return _render_act5_c_landscape_phone(_SURF_A, t, frame)

    # Transition 6 (f1322..1336): High-Speed Converging fx.bands Shutter Slam dead-on Bar 12 (f1329) natural resolving chord!
    if frame < 1337:
        p = st.travel(t, 1322 / FPS, 1337 / FPS, power=2.0)
        pa = _render_act5_c_landscape_phone(_SURF_A, t, frame)
        pb = _render_act6_finale(_SURF_B, t, frame)
        return transitions.converging_shutter_slam(pa, pb, p)

    # Act 6: Sculptural Brand Finale with spring overshoot + 1.60s completely stationary clean hold (f1337..1488)
    return _render_act6_finale(_SURF_A, t, frame)


def build_audio_plan(work_dir: Path, custom_music: Path | None = None):
    """Build V7 Commercial Studio Audio Plan (100% Mixkit Commercial BGM + Mixkit Studio SFX):
    - Default Music: Sophisticated (Mixkit #58, exact 130.0 BPM, single seamless splice):
      * f0 (0.000s, Bar 0) -> 4.0430s (b008, instant -10.1 dB glossy commercial EDM hook!)
      * f997 (16.615s, Bar 9) -> 92.6584s (b200, +6.5 dB climax drop running UNBROKEN through
        Bar 10 peak -4.9 dB, Bar 11 shrink match-cut, and Bar 12 b212 natural resolving chord!)
    - Or Custom Music (`--music <path>`): auto-locks energetic entry + smooth 1.5s closing tail.
    - 14 verified Mixkit SFX Free License clips strictly following `sound-design.md`:
      * 21 restrained cues across 24.80s (0.85 events/sec — zero spam!)
      * Every UI hit decays cleanly within 60-180 ms; sweeps <= 340 ms; zero raw field mics/beeps.
      * Subtle 83-100 ms musical breath dips before One-Tap Sync (f660-665) and Karaoke Drop (f991-997).
      * ENDING IS 100% MUSIC ONLY: zero SFX after f1224 (20.40s) — entire final 2.65s End Mark
        and 1.60s stationary hold ride purely on the music's natural resolving tail!"""
    default_bgm, sfx_dir = pro_audio.ensure_mixkit_assets(MIXKIT_DIR)

    if custom_music is not None:
        raw_bed, start_s, est_bpm = pro_audio.load_custom_music_bed(custom_music, SECONDS, FPS)
        print(f"Loaded custom music: {custom_music} (entry={start_s:.2f}s, est_bpm={est_bpm:.1f})")
    else:
        raw_bed = st.music_cut(
            str(default_bgm),
            [
                (0, 4.0430),      # Bar 0 (f0): b008 instant -10.1 dB commercial EDM groove!
                (997, 92.6584),   # Bar 9 (f997): b200 +6.5 dB climax drop -> Bar 10 peak -> Bar 12 natural resolve!
            ],
            seconds=SECONDS,
            fps=FPS,
            overlap=0.025,
        )

    # Subtle, musical 83-100 ms breath dips (floor=0.22, silky 18ms ramps — never harsh digital stutters!)
    bed = pro_audio.apply_breath_drops(
        raw_bed,
        FPS,
        drops=[
            (660, 665, 0.24),   # 83ms musical breath dip into Bar 6 One-Tap Sync polarity slam
            (991, 997, 0.22),   # 100ms musical breath dip into Bar 9 Karaoke Stage climax drop
        ],
    )

    clips = pro_audio.prepare_mixkit_sfx(sfx_dir, work_dir / "mixkit_sfx")
    c_path = lambda k: str(clips[k][0])
    c_hit = lambda k: clips[k][1]
    c_dur = lambda k: clips[k][2]

    # 21 restrained, dry, studio-mixed Mixkit cues (0.85/sec; UI +3..+6 dB, hero cuts <= +9 dB; ZERO SFX after f1224!)
    cues = [
        # Act 1A: Subtle, crisp dry UI snaps locking the player ecosystem on 130 BPM pulse
        st.Cue(c_path("switch_tap"), 10, c_hit("switch_tap"), 0.0, c_dur("switch_tap"), -13.0, "Spotify pill snaps in (Mixkit 2585)", pan=-0.28),
        st.Cue(c_path("switch_quick"), 30, c_hit("switch_quick"), 0.0, c_dur("switch_quick"), -13.2, "Apple Music pill snaps in (Mixkit 2582)", pan=0.28),
        st.Cue(c_path("ui_select"), 50, c_hit("ui_select"), 0.0, c_dur("ui_select"), -12.8, "Tidal & Local pills lock (Mixkit 1109)", pan=0.0),
        # Transition 1 (Bar 1): Sleek air-zoom vacuum into 2.5D Android phone swing
        st.Cue(c_path("air_zoom"), 111, c_hit("air_zoom"), 0.0, c_dur("air_zoom"), -9.6, "fx.split + 2.5D Android phone arrival (Mixkit 2608)", pan=-0.18),
        # Act 1B: Maps macro punch-in -> dock click -> Left->Right swoosh -> YouTube Music flip
        st.Cue(c_path("shutter_click"), 208, c_hit("shutter_click"), 0.0, c_dur("shutter_click"), -11.4, "Macro 1.16x punch-in on Maps (Mixkit 1133)", pan=-0.20),
        st.Cue(c_path("switch_tap"), 262, c_hit("switch_tap"), 0.0, c_dur("switch_tap"), -12.8, "Slim lyric strip docks below Maps banner (Mixkit 2585)", pan=-0.22),
        st.Cue(c_path("fast_swoosh"), 321, c_hit("fast_swoosh"), 0.0, c_dur("fast_swoosh"), -9.8, "fx.bands shifts phone Left->Right (Mixkit 3115)", pan=0.30),
        st.Cue(c_path("ui_pop"), 352, c_hit("ui_pop"), 0.0, c_dur("ui_pop"), -11.6, "Live player flips to YouTube Music (Mixkit 2356)", pan=0.32),
        # Act 2A & 2B: Elastic sweep -> corner grip -> Window Configs 3-section ejections
        st.Cue(c_path("small_sweep"), 417, c_hit("small_sweep"), 0.0, c_dur("small_sweep"), -10.8, "Elastic pull into Free-Form Resize (Mixkit 166)", pan=-0.22),
        st.Cue(c_path("switch_quick"), 440, c_hit("switch_quick"), 0.0, c_dur("switch_quick"), -12.2, "Corner resize handle engages (Mixkit 2582)", pan=-0.24),
        st.Cue(c_path("shutter_hard"), 516, c_hit("shutter_hard"), 0.0, c_dur("shutter_hard"), -10.8, "Window Configs — Styling cards eject (Mixkit 1430)", pan=0.26),
        st.Cue(c_path("switch_tap"), 568, c_hit("switch_tap"), 0.0, c_dur("switch_tap"), -11.8, "Window Configs — Element Visibilities (Mixkit 2585)", pan=0.24),
        st.Cue(c_path("switch_quick"), 616, c_hit("switch_quick"), 0.0, c_dur("switch_quick"), -11.8, "Window Configs — Translation Settings (Mixkit 2582)", pan=0.24),
        # Transition 3 & Act 3 (Bar 6): Tight commercial bass hit -> +0.4s shockwave snap -> Studio Version ✓
        st.Cue(c_path("future_bass"), 665, c_hit("future_bass"), 0.0, c_dur("future_bass"), -9.2, "Vertical whip polarity slam into One-Tap Sync (Mixkit 2303)", pan=0.0),
        st.Cue(c_path("short_bass"), 734, c_hit("short_bass"), 0.0, c_dur("short_bass"), -9.6, "+0.4s emerald shockwave beat lock (Mixkit 2299)", pan=0.0),
        st.Cue(c_path("ui_pop"), 758, c_hit("ui_pop"), 0.0, c_dur("ui_pop"), -11.2, "Studio Version ✓ locked (Mixkit 2356)", pan=0.28),
        # Transition 4 & Act 4: L->R stereo-panned prism sweep -> Korean fx.Transfer shutter snap
        st.Cue(c_path("prism_sweep_lr"), 834, c_hit("prism_sweep_lr"), 0.0, c_dur("prism_sweep_lr"), -9.2, "Playhead-to-Prism L->R laser sweep (Mixkit 175 panned)", pan=0.0),
        st.Cue(c_path("shutter_click"), 906, c_hit("shutter_click"), 0.0, c_dur("shutter_click"), -10.4, "Chromatic fx.Transfer ink burst JP->KR (Mixkit 1133)", pan=0.0),
        # Transition 5 & Act 5 (Bar 9 Climax Drop!): Single tight drop impact -> Word-by-word Aha! -> Shrink match-cut
        st.Cue(c_path("drop_impact"), 997, c_hit("drop_impact"), 0.0, c_dur("drop_impact"), -8.6, "Karaoke Stage cellular eruption on Bar 9 Drop (Mixkit 1143)", pan=0.0),
        st.Cue(c_path("shutter_hard"), 1038, c_hit("shutter_hard"), 0.0, c_dur("shutter_hard"), -10.4, "1.16x macro punch into Word-by-word Karaoke (Mixkit 1430)", pan=0.0),
        st.Cue(c_path("fast_whoosh"), 1224, c_hit("fast_whoosh"), 0.0, c_dur("fast_whoosh"), -10.0, "Seamless shrink-into-bezel Landscape Phone dolly-out (Mixkit 1490)", pan=0.0),
        # Act 6 (f1329..1488, 22.15s..24.80s): 100% MUSIC ONLY — zero artificial boom, click, or chime on End Mark!
    ]

    # Subtle sidechain ducking strictly under key hero hits (never pumping, fast 10ms attack / 110ms release)
    ducks = [
        (111, 0.03, 0.11, 2.2),
        (321, 0.03, 0.10, 2.0),
        (665, 0.03, 0.12, 2.8),
        (734, 0.03, 0.11, 2.5),
        (834, 0.04, 0.14, 2.2),
        (997, 0.03, 0.12, 3.0),
        (1038, 0.03, 0.10, 2.0),
        (1224, 0.03, 0.10, 2.0),
    ]
    return bed, cues, ducks


def save_hero_stills(out_dir: Path, *, audit_extra: bool = False) -> list[Path]:
    """Render and save all 8 crisp 1080p V7 hero keyframe PNGs (plus optional extra audit stills)."""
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
        "Floating Lyrics - Master Launch Film V7 (01-launch) | 1920x1080 @ 60fps | 24.8s",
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
            thumb, label, (tw - 138, th - 11),
            cv2.FONT_HERSHEY_SIMPLEX, 0.46, (185, 237, 206), 1, cv2.LINE_AA,
        )
        r, c = divmod(idx, cols)
        y0 = header_h + pad + r * (th + pad)
        x0 = pad + c * (tw + pad)
        sheet[y0 : y0 + th, x0 : x0 + tw] = thumb

    cap.release()
    cv2.imwrite(str(out_path), sheet)
    print(f"Saved contact sheet: {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Floating Lyrics 01-launch Master Film V7")
    parser.add_argument("--stills-only", action="store_true", help="Only render the 8 hero keyframe PNGs")
    parser.add_argument("--audit-extra", action="store_true", help="Also render intermediate audit PNGs to work/audit/")
    parser.add_argument("--audio-only", action="store_true", help="Reuse existing picture-<revision>.mp4 and mix audio + stills + contact sheet")
    parser.add_argument("--music", type=Path, default=None, help="Optional custom music track (.mp3/.wav/.flac) to swap in (e.g. Suno Pro)")
    parser.add_argument("--revision", default="v7", help="Build revision tag")
    args = parser.parse_args()

    out_dir = FILM_DIR / "out"
    work_dir = FILM_DIR / "work"
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    if args.stills_only:
        save_hero_stills(out_dir, audit_extra=args.audit_extra)
        return

    cuts = [104, 132, 208, 316, 326, 412, 422, 516, 568, 616, 660, 672, 804, 874, 902, 991, 1012, 1218, 1322, 1337]

    pic_mp4 = work_dir / f"picture-{args.revision}.mp4"
    if not args.audio_only:
        if pic_mp4.exists():
            pic_mp4.unlink()
        print(f"Rendering V7 cinema master picture ({TOTAL_FRAMES} frames @ 1920x1080 60fps Rec.709)...")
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

    bed, cues, ducks = build_audio_plan(work_dir, custom_music=args.music)
    bgm_label = str(args.music.name) if args.music else "Sophisticated (Mixkit #58, 130 BPM)"
    print(f"Mixing {bgm_label} + 21 restrained Mixkit studio SFX cues (-14.2 LUFS, music-only ending)...")
    st.finish(
        str(pic_mp4),
        str(final_mp4),
        SECONDS,
        FPS,
        bed=bed,
        cues=cues,
        ducks=ducks,
        fade=0.45,
        lufs=-14.4,
        log=str(cues_log),
    )

    matches = st.sync_cues(str(final_mp4), cues, fps=FPS)
    matches_path = work_dir / "matches.json"
    matches_path.write_text(json.dumps(matches, indent=2), encoding="utf-8")
    print(f"Saved audio sync check: {matches_path}")

    save_hero_stills(out_dir, audit_extra=args.audit_extra)
    save_contact_sheet(final_mp4, out_dir / "contact-sheet.png")
    print(f"V7 Master Launch Film complete: {final_mp4}")


if __name__ == "__main__":
    main()
