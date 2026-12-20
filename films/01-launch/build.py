"""Floating Lyrics — Master Launch Film V6 (01-launch)
Apple / Linear / Nike-caliber 1920x1080 @ 60fps progressive Rec.709 H.264 MP4 + 48kHz stereo AAC.

V6 preserves 100% of V5's approved product story, real Window Configs Tab (all 3 non-Special
sections), Free-Form Resize, and zero-dropped-feature accuracy while elevating AUDIO + TRANSITIONS
+ CAMERA ENERGY into true flagship commercial territory:
  - Music: Resonance by Scott Buckley (CC BY 4.0, exact 100.0 BPM = 36f/beat, 144f/bar) —
    starts dead-on the punchy dark-electronic groove (b020 = 12.095s) on frame 0, explodes into
    the +7.0 dB climax drop (220.470s) at f1080 (18.00s), and slams on the crest-8.66 final
    resolving impact (258.890s) at f1368 (22.80s) decaying cleanly to digital silence.
  - Real Studio CC0 Foley (pro_audio.py): 12 real studio-miked BigSoundBank & Freesound CC0
    recordings (air passes forward+reversed, reversed metro hydraulic sub-riser, Magic Mouse &
    pen detents, Kinoton camera shutter, mechanical winder ratchet, stopwatch ticks, L->R panned
    glass/metal foley, torn paper seam crack, slate clapper + 62->31 Hz physical sub-punch) +
    3 commercial breath/mute-drops before major slams + sidechain ducking + stereo panning.
  - High-Adrenaline Transitions & Dynamic Camera Energy:
    1. fx.split seam crack + radial zoom-blur + RGB chromatic edge-split + 2.5D perspective swing (14°->0°).
    2. Dynamic non-static phone choreography: Chat (left 1.0x) -> Macro 1.16x punch-in on Maps ->
       8-frame fx.bands polarity slam shifting phone LEFT -> RIGHT on Bright Article -> Elastic pull
       into Free-Form Resize -> Explosive staggered horizontal Window Configs card ejection!
    3. 100ms mute-drop + 6-frame vertical whip-blur chromatic polarity slam into One-Tap Sync +
       expanding full-width emerald shockwave ring on +0.4s lock.
    4. TRUE MATCH-CUT: glowing emerald waveform playhead detaches and rockets Left->Right across
       1920x1080, wiping bright studio paper into nocturnal obsidian AND illuminating Japanese ->
       English AI translation in its wake, followed by chromatic fx.Transfer burst into Korean.
    5. 133ms breathless beat-stop -> cellular fx.Front + chromatic drop -> 1.16x macro punch-in on
       Word-by-word Aha! -> SEAMLESS PHYSICAL SHRINK-INTO-TITANIUM-BEZEL match-cut into Landscape
       Standby phone on reflective studio desk.
    6. High-speed converging fx.bands shutter slam punching out the sculptural official icon with
       elastic spring overshoot (0.72x -> 1.07x -> 1.00x) + 1.60s completely stationary hold.

Usage:
    python films/01-launch/build.py --stills-only --audit-extra
    python films/01-launch/build.py --revision v6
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

# ── Master Timeline Constants (Resonance by Scott Buckley @ 100.0 BPM = 36f/beat, 144f/bar) ──
SECONDS = 25.6
FPS = tokens.FPS
TOTAL_FRAMES = round(SECONDS * FPS)  # 1536 frames

AUDIO_V6 = FILM_DIR / "audio" / "downloads" / "v6"
MUSIC_PATH = AUDIO_V6 / "scott-resonance.mp3"

# 8 Hero Keyframe Stills for Visual Director Self-Audit (includes 2 mid-transition action stills!)
HERO_STILLS = [
    ("01-any-player", 96),                    # 1.60s: "Any music player." + 6 player ecosystem pills
    ("02-phone-right-article", 374),          # 6.23s: Dynamic phone shift RIGHT (x=65%) on bright Article + YT Music flip
    ("03-resize-and-window-configs", 574),    # 9.57s: Live 3-section Window Configs Tab (Styling + Visibilities + Translation)
    ("04-one-tap-sync", 820),                 # 13.67s: "Locked in one tap." waveform snapped On beat + Studio Version ✓
    ("05-playhead-prism-matchcut", 906),      # 15.10s: MID-TRANSITION MATCH-CUT — playhead laser wiping bright studio -> JP AI Translation!
    ("06-kr-ai-translation", 1036),           # 17.27s: Morphed Korean 밤하늘 아래 불빛이 번져 + Built-in AI · Shared Cache · Free/Pro
    ("07-karaoke-shrink-matchcut", 1272),     # 21.20s: MID-TRANSITION MATCH-CUT — live Karaoke Stage shrinking into horizontal titanium phone!
    ("08-end-mark", 1488),                    # 24.80s: Sculptural 168px icon + "Any player. Any app. Never in your way." hold
]

# Extra intermediate frames inspected during V6 visual audit (written only to work/audit/)
AUDIT_EXTRA_STILLS = [
    ("audit-split-25d-swing", 128),           # 2.13s: High-velocity fx.split + 2.5D perspective swing + RGB chromatic split
    ("audit-maps-macro-punch", 274),          # 4.57s: 1.16x macro punch-in on Maps banner dodge ("Never in your way.")
    ("audit-act2a-resize", 476),              # 7.93s: Free-form corner resize stretch (tall 4-line card + corner grip glow)
    ("audit-configs-eject", 548),             # 9.13s: Explosive horizontal Window Configs card ejection from behind phone!
    ("audit-sync-shockwave", 798),            # 13.30s: Expanding emerald shockwave ring bursting across waveform on +0.4s snap!
    ("audit-landscape-settled", 1332),        # 22.20s: Settled horizontal Landscape Standby Phone on reflective desk
]

# Act 5: Tight 100.0 BPM Karaoke Stage lines (stage_t = t - 1080/60)
KARAOKE_LINES = [
    {
        # Beat 5A: flat whole-line 0.00..0.58s -> 1.16x macro punch into Word-by-word Karaoke at 0.60s (f1116, Beat 31!)
        "start": 0.00,
        "words": [
            ("The", 0.60, 0.72),
            ("city", 0.72, 0.88),
            ("settles", 0.88, 1.08),
            ("into", 1.08, 1.20),
            ("blue", 1.20, 1.38),
        ],
    },
    {
        # Beat 5B (Line 1 of 2): rapid, energetic dynamic-palette concert sweep
        "start": 1.40,
        "words": [
            ("A", 1.42, 1.52),
            ("little", 1.52, 1.68),
            ("light", 1.68, 1.86),
            ("comes", 1.86, 2.00),
            ("drifting", 2.00, 2.18),
            ("through", 2.18, 2.34),
        ],
    },
    {
        # Beat 5B (Line 2 of 2): shifts full emerald -> midnight indigo + violet/amber concert rim!
        "start": 2.36,
        "words": [
            ("We", 2.38, 2.48),
            ("take", 2.48, 2.62),
            ("the", 2.62, 2.72),
            ("long", 2.72, 2.86),
            ("way", 2.86, 2.98),
            ("home", 2.98, 3.12),
            ("tonight", 3.12, 3.28),
        ],
    },
    {
        # Beat 5C: seamlessly shrinks into the horizontal Landscape Standby Android Phone!
        "start": 3.30,
        "words": [
            ("And", 3.32, 3.46),
            ("keep", 3.46, 3.68),
            ("the", 3.68, 3.80),
            ("quiet", 3.80, 4.14),
            ("in", 4.14, 4.28),
            ("our", 4.28, 4.44),
            ("sight", 4.44, 4.76),
        ],
    },
]

_SURF_A = surfaces.make_surface()
_SURF_B = surfaces.make_surface()
_SETTLED_FINALE_RGB: np.ndarray | None = None


# ── Act 1A (0.00s - 1.90s, f0..113): "Any Music Player." Hook on 100 BPM Half-Beats ──
def _render_act1_any_player(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    orbs = [
        (960.0 + 130.0 * math.sin(t * 1.8), 460.0, 800.0, "#105644", 0.58),
        (540.0, 260.0, 540.0, "#1B335E", 0.38),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1412", base_bot="#060A0A", orbs=orbs)
    c = surface.canvas

    p_head = st.arrive(t, 0.0, 0.20)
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

    # Snaps tight on 100 BPM 16th/eighth pulse (0.15s apart -> all 6 locked by 1.10s!)
    cinema.draw_player_ecosystem_row(c, t, y_center=596.0, start_t=0.14, step_s=0.17)

    if t >= 1.18:
        sub_p = st.arrive(t, 1.18, 1.44)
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


# ── Act 1B-Left (1.90s - 5.40s, f114..323): Chat (1.0x) -> Macro 1.16x Punch-In Maps! ──
def _render_act1_chat_and_maps(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Sculptural Android phone on LEFT (x=35%): live Chat typing (f114..215), then
    high-impact MACRO 1.16x PUNCH-IN onto the upper half as Maps whips in (f216..323)!"""
    local_t = max(0.0, t - 114 / FPS)
    is_maps = frame >= 216
    o_col = "#0E4C68" if is_maps else "#105242"

    orbs = [
        (640.0 + 50.0 * math.sin(local_t * 0.9), 480.0, 780.0, o_col, 0.56),
        (1460.0, 280.0, 620.0, "#152647", 0.36),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    if frame < 216:
        app_from, app_to, swipe_p = 0, 0, 0.0
        app_lt = max(0.0, t - 134 / FPS)
    elif frame < 234:
        app_from, app_to = 0, 1
        swipe_p = st.travel(t, 216 / FPS, 234 / FPS, power=2.3)
        app_lt = 0.0
    else:
        app_from, app_to, swipe_p = 1, 1, 0.0
        app_lt = max(0.0, t - 234 / FPS)

    ov_in = st.arrive(t, 126 / FPS, 146 / FPS)
    top_slot_chat = 108.0
    maps_open_slot = 186.0

    if frame < 240:
        ov_y = top_slot_chat - 22.0 * (1.0 - ov_in)
        drag_touch_p = 0.0
    elif frame < 274:
        dp = st.travel(t, 242 / FPS, 270 / FPS, power=2.1)
        ov_y = st.mix(top_slot_chat, maps_open_slot, dp)
        drag_touch_p = math.sin(math.pi * st.phase(t, 240 / FPS, 274 / FPS))
    else:
        ov_y = maps_open_slot
        drag_touch_p = 0.0

    small_hours = [
        "The city settles into blue",
        "A little light comes drifting through",
        "We take the long way home tonight",
        "And keep the quiet in our sight",
    ]
    if frame < 182:
        l_idx, l_dy = 0, 0.0
    elif frame < 252:
        l_idx = 1
        l_dy = 22.0 * (1.0 - st.arrive(t, 182 / FPS, 182 / FPS + 0.20))
    else:
        l_idx = 2
        l_dy = 22.0 * (1.0 - st.arrive(t, 252 / FPS, 252 / FPS + 0.20))

    strip_rect = cinema.draw_sculptural_android_phone(
        c, 668.0, 540.0, w=424.0, h=906.0,
        app_from=app_from, app_to=app_to, swipe_p=swipe_p, app_local_t=app_lt,
        overlay_y_rel=ov_y, overlay_alpha=ov_in, overlay_source=("Spotify", "#1DB954"),
        active_line=small_hours[l_idx], next_line=small_hours[l_idx + 1],
        line_slide_dy=l_dy, drag_touch_p=drag_touch_p, t=t,
    )

    tx = 1044.0
    if 132 <= frame < 228:
        p1 = st.arrive(t, 132 / FPS, 150 / FPS)
        p2 = st.arrive(t, 144 / FPS, 162 / FPS)
        ex = 1.0 - st.travel(t, 212 / FPS, 228 / FPS)
        a1, a2 = p1 * ex, p2 * ex
        if a1 > 0.01:
            typography.draw_text(c, "On your phone.", tx, 454.0 + 18.0 * (1.0 - p1), 76.0, tokens.argb("#FFFFFF", a1), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p1))
        if a2 > 0.01:
            typography.draw_text(c, "Over any app.", tx, 542.0 + 18.0 * (1.0 - p2), 76.0, tokens.argb("#6EE7B7", a2), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p2))
            typography.draw_text(c, "Reply to messages without leaving the song.", tx, 620.0 + 12.0 * (1.0 - p2), 24.0, tokens.argb("#9CB5AA", 0.92 * a2), tokens.FONT_REGULAR, center_y=True)
            surfaces.draw_pill(c, tx, 668.0, "Playing from Spotify", bg_color=tokens.argb("#11261E", 0.92 * a2), text_color=tokens.argb("#A7F3D0", a2), border_color=tokens.argb("#1DB954", 0.55 * a2), size=17.0, height=42.0, pad_x=20.0, dot_color=tokens.argb("#1DB954", a2))
    elif frame >= 228:
        p1 = st.arrive(t, 228 / FPS, 246 / FPS)
        p2 = st.arrive(t, 240 / FPS, 258 / FPS)
        if p1 > 0.01:
            typography.draw_text(c, "Never in", tx, 388.0 + 18.0 * (1.0 - p1), 72.0, tokens.argb("#FFFFFF", p1), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p1))
        if p2 > 0.01:
            typography.draw_text(c, "your way.", tx, 470.0 + 18.0 * (1.0 - p2), 72.0, tokens.argb("#6EE7B7", p2), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p2))
            typography.draw_text(c, "Compact, translucent, glides anywhere.", tx, 542.0 + 12.0 * (1.0 - p2), 22.5, tokens.argb("#9CB5AA", 0.92 * p2), tokens.FONT_REGULAR, center_y=True)
            surfaces.draw_pill(c, tx, 590.0, "Zero obstruction on Maps", bg_color=tokens.argb("#0E2532", 0.92 * p2), text_color=tokens.argb("#BAE6FD", p2), border_color=tokens.argb("#38BDF8", 0.50 * p2), size=16.5, height=40.0, pad_x=18.0, dot_color=tokens.argb("#38BDF8", p2))

    rgb = surface.to_rgb()
    if 268 <= frame <= 288:
        u = (frame - 268) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in strip_rect), math.sin(math.pi * u) * 0.78, radius=26.0, corner_radius=20.0)

    # V6 DYNAMIC CAMERA: Macro 1.16x punch-in onto the upper half of the phone during Maps!
    if frame >= 216:
        pz = st.arrive(t, 216 / FPS, 238 / FPS)
        zoom = 1.0 + 0.16 * pz
        rgb = transitions.zoom_crop_plate(rgb, zoom=zoom, cx=860.0, cy=360.0)
        if 216 <= frame <= 228:
            vel = math.sin(math.pi * (frame - 216) / 12.0)
            rgb = transitions.directional_motion_blur(rgb, dx=22.0 * vel, dy=0.0)

    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 1B-Right (5.40s - 7.20s, f324..431): Dynamic Phone Shift RIGHT (x=65%) on Bright Article! ──
def _render_act1_right_article(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """V6 Visual Jolt: Phone slams to RIGHT (cx=1252px = 65.2% W) while crisp editorial copy
    anchors LEFT (x=184px) — breaking the parked-phone monotony!"""
    local_t = max(0.0, t - 324 / FPS)
    orbs = [
        (1260.0 + 40.0 * math.sin(local_t * 0.8), 520.0, 780.0, "#145A48", 0.56),
        (420.0, 320.0, 620.0, "#1E294E", 0.40),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    is_yt = frame >= 360  # Beat 10 (6.00s): live player flips Spotify -> YouTube Music!
    ov_source = ("YouTube Music", "#FF2D46") if is_yt else ("Spotify", "#1DB954")

    strip_rect = cinema.draw_sculptural_android_phone(
        c, 1252.0, 540.0, w=424.0, h=906.0,
        app_from=2, app_to=2, swipe_p=0.0, app_local_t=local_t,
        overlay_y_rel=54.0, overlay_alpha=1.0, overlay_source=ov_source,
        active_line="And keep the quiet in our sight",
        next_line="The pages turn, the music stays",
        line_slide_dy=0.0, drag_touch_p=0.0, t=t,
    )

    # Crisp left-side editorial typography (x=188) balancing the right-anchored phone!
    tx = 188.0
    p1 = st.arrive(t, 330 / FPS, 348 / FPS)
    p2 = st.arrive(t, 342 / FPS, 360 / FPS)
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
    if 360 <= frame <= 380:
        u = (frame - 360) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in strip_rect), math.sin(math.pi * u) * 0.82, color_hex="#FF4D6D", radius=26.0, corner_radius=20.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 2A (7.20s - 9.00s, f432..539): Elastic Pull + Free-Form Corner Resize! ──
def _render_act2a_resize(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    rgb = cinema.draw_act2a_freeform_resize(surface, t, frame, f_start=432, f_end=540)
    # Subtle elastic camera breathing tracking the live corner stretch!
    in_p = st.arrive(t, 432 / FPS, 452 / FPS)
    stretch_breath = 0.035 * math.sin(math.pi * st.phase(t, 444 / FPS, 524 / FPS))
    zoom = 1.07 - 0.07 * in_p + stretch_breath
    return transitions.zoom_crop_plate(rgb, zoom=zoom, cx=760.0, cy=420.0)


# ── Act 2B (9.00s - 12.00s, f540..719): Explosive Card Ejection Window Configs Tab! ──
def _render_act2b_configs(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    rgb = cinema.draw_act2b_window_configs(surface, t, frame, f_start=540, f_vis=604, f_trans=660, f_end=720)
    # Subtle directional horizontal shutter blur on first 6 ejection frames (f540..546)!
    if 540 <= frame <= 546:
        vel = math.sin(math.pi * (frame - 540) / 6.0)
        rgb = transitions.directional_motion_blur(rgb, dx=16.0 * vel, dy=0.0)
    return rgb


# ── Act 3 (12.00s - 14.40s, f720..863): One-Tap Sync + Expanding Emerald Shockwave Ring! ──
def _render_act3_one_tap_sync(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    cinema.fill_studio_paper(surface)
    c = surface.canvas

    snap_f = 792    # 13.200s (Beat 22!): +0.4s tactile snap + expanding emerald shockwave ring!
    studio_f = 816  # 13.600s: Studio Version ✓
    is_locked = frame >= snap_f
    is_studio = frame >= studio_f

    lock_p = st.arrive(t, snap_f / FPS, (snap_f + 12) / FPS) if is_locked else 0.0
    dolly_p = st.arrive(t, 720 / FPS, 750 / FPS)
    sc = 1.04 - 0.04 * dolly_p

    h_in = st.arrive(t, 722 / FPS, 738 / FPS)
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
    typography.draw_text(c, "Live Lyric Timing  ·  100 BPM", card_x + 114, card_y + 76, 16.0, tokens.argb("#91ABA0", 0.85), tokens.FONT_SEMIBOLD, center_y=True)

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
    scroll_px = ((t * 100.0 / 60.0) % 1.0) * beat_px
    for bi in range(-5, 6):
        gx = playhead_x + bi * beat_px - scroll_px * 0.25
        if wf_x < gx < wf_x + wf_w:
            c.drawLine(gx, wf_y + 12, gx, wf_y + wf_h - 12, sk.Paint(Color=tokens.argb("#FFFFFF", 0.07), StrokeWidth=1.2))

    # Full-width shockwave ripple sweeping outward from playhead across all 58 waveform bars on snap!
    shock_u = (frame - snap_f) / 22.0 if snap_f <= frame <= snap_f + 22 else -1.0
    shock_rad = shock_u * (wf_w * 0.58) if shock_u >= 0.0 else -1.0

    n_bars = 58
    bar_step = (wf_w - 48.0) / n_bars
    wf_mid = wf_y + 108.0
    for i in range(n_bars):
        bx = wf_x + 24.0 + i * bar_step
        phase = i * 0.42 + t * 5.4
        dist_ph = abs(bx - playhead_x)
        crest = 1.0 + 0.50 * math.exp(-(dist_ph / 140.0) ** 2)
        amp = (9.0 + 19.0 * abs(math.sin(phase) * math.cos(phase * 0.47))) * crest
        # Bars physically jump as the emerald shockwave front passes over them!
        if shock_rad >= 0.0:
            wave_hit = math.exp(-((dist_ph - shock_rad) / 68.0) ** 2) * (1.0 - shock_u)
            amp += 16.0 * wave_hit
        amp = min(33.0, amp)
        passed = bx <= playhead_x
        bcol = tokens.argb("#34D399" if passed else "#3B5950", 0.92 if passed else 0.48) if is_locked else tokens.argb("#F59E0B" if passed else "#4B4436", 0.72 if passed else 0.40)
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(bx, wf_mid - amp, 6.5, amp * 2.0), 3.25, 3.25), sk.Paint(AntiAlias=True, Color=bcol))

    # Expanding luminous shockwave ring inside waveform box!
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

    # Vertical emerald vocal beat playhead (ignites bright right before detaching at f860!)
    ignite = st.travel(t, 852 / FPS, 864 / FPS) if frame >= 852 else 0.0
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


# ── Act 4 (14.40s - 18.00s, f864..1079): Playhead-to-Prism Match-Cut -> Chromatic KR Morph! ──
def _render_act4_ai_translation(
    surface: surfaces.DirectSurface,
    t: float,
    frame: int,
    *,
    external_beam_x: float | None = None,
) -> np.ndarray:
    """V6 Accuracy-Fixed AI Translation (ZERO Offline Pronunciation / ZERO BYOK!):
    - When external_beam_x is set (f864..938), the full-height emerald playhead laser beam wipes
      bright Act 3 into nocturnal obsidian Act 4 AND illuminates 夜風が窓を叩く + English live!
    - At f972..1008, an explosive directional fx.Transfer ink burst with RGB chromatic trail
      hurls Japanese straight into Korean 밤하늘 아래 불빛이 번져 -> Beneath the night sky, city lights bloom."""
    local_t = max(0.0, t - 864 / FPS)
    is_kr_phase = frame >= 972
    orbs = [
        (960.0 + 130.0 * math.sin(local_t * 1.1), 410.0, 820.0, "#105844" if not is_kr_phase else "#144A68", 0.58),
        (1460.0 - 90.0 * math.cos(local_t * 0.9), 760.0, 680.0, "#1A3260" if not is_kr_phase else "#105844", 0.48),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0C1715", base_bot="#070C0C", orbs=orbs)
    c = surface.canvas

    pre_fade = 1.0 - st.travel(t, 1064 / FPS, 1079 / FPS) if frame >= 1064 else 1.0
    head_in = 1.0 if external_beam_x is not None else st.arrive(t, 864 / FPS, 880 / FPS)
    head_a = head_in * pre_fade

    if head_a > 0.01:
        typography.draw_two_tone_headline(
            c, "Sing", "every language.", tokens.WIDTH / 2.0, 128.0, 64.0,
            tokens.argb("#FFFFFF", head_a), tokens.argb("#6EE7B7", head_a),
            tokens.FONT_BOLD, tracking=-0.036,
        )
        lang_lbl = "KO  ->  EN   ·   Shared Instant Cache" if frame >= 980 else "JA  ->  EN   ·   Built-in AI Translation"
        l_adv, _ = typography.measure_text(lang_lbl, 16.5, tokens.FONT_SEMIBOLD)
        lw = l_adv + 54.0
        l_col = "#60A5FA" if frame >= 980 else "#34D399"
        l_bg = "#132942" if frame >= 980 else "#10352A"
        l_fg = "#BFDBFE" if frame >= 980 else "#A7F3D0"
        surfaces.draw_pill(
            c, (tokens.WIDTH - lw) / 2.0, 188.0, lang_lbl,
            bg_color=tokens.argb(l_bg, 0.92 * head_a), text_color=tokens.argb(l_fg, head_a),
            border_color=tokens.argb(l_col, 0.58 * head_a), size=16.5, height=38.0, pad_x=20.0,
            dot_color=tokens.argb(l_col, head_a),
        )

    charge_p = st.travel(t, 1054 / FPS, 1079 / FPS, power=2.0) if frame >= 1054 else 0.0
    bar_rect = (320, 488, 1600, 496)
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(*bar_rect), 4.0, 4.0),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.34 + 0.66 * charge_p)),
    )

    rgb = surface.to_rgb()

    ms = cinema.build_multiscript_ink_transfers()
    ox, oy = ms["origin"]
    cw, ch = ms["size"]

    if frame < 972:
        # Japanese fully lit in the wake of the full-screen Playhead-to-Prism laser beam!
        rgb = cinema.composite_ink_mask(rgb, ms["m_jp"], (ox, oy), "#F5FFF9", alpha=1.0)
        rgb = cinema.composite_ink_mask(rgb, ms["m_jp_trans"], (ox, oy), "#A7F3D0", alpha=0.98)
    else:
        morph_p = st.travel(t, 972 / FPS, 1006 / FPS, power=1.7)
        if morph_p < 1.0:
            cov_main = ms["t_jp_to_kr"].at(morph_p, sigma=1.15, gain=1.40)
            rgb = cinema.composite_ink_mask(rgb, cov_main, (ox, oy), "#F5FFF9", alpha=0.98)
        else:
            rgb = cinema.composite_ink_mask(rgb, ms["m_kr"], (ox, oy), "#F5FFF9", alpha=1.0)

        trans_p = st.travel(t, 976 / FPS, 1010 / FPS, power=1.7)
        if trans_p < 1.0:
            cov_t = ms["t_trans_morph"].at(trans_p, sigma=1.12, gain=1.34)
            rgb = cinema.composite_ink_mask(rgb, cov_t, (ox, oy), "#A7F3D0", alpha=0.98)
        else:
            rgb = cinema.composite_ink_mask(rgb, ms["m_kr_trans"], (ox, oy), "#A7F3D0", alpha=0.98)

    # 100% Accurate Bottom Differentiator Strip (ZERO Offline Pronunciation / ZERO BYOK!)
    pills_spec = [
        (882, "Built-in AI Translation", "#103A2D", "#7AE5BA", "#34D399", "#34D399"),
        (894, "Shared Instant Cache", "#143734", "#C8F5E3", "#6EE7B7", "#6EE7B7"),
        (906, "Free Daily  ·  Pro Unlimited", "#172A42", "#93C5FD", "#60A5FA", "#60A5FA"),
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

    # Subtle 4-frame RGB chromatic prism flash right at the peak of the JP -> KR ink burst!
    if 978 <= frame <= 994:
        vel = math.sin(math.pi * (frame - 978) / 16.0)
        rgb = transitions.chromatic_edge_split(rgb, shift_px=round(5.0 * vel))

    if charge_p > 0.01:
        rgb = transitions.emerald_contact_spill(rgb, bar_rect, 0.50 + 1.80 * charge_p, color_hex="#4ADE80", radius=60.0)

    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 5A + 5B (18.00s - 21.00s, f1080..1259): Macro Punch-In Word-by-Word + Dynamic Concert! ──
def _render_act5_ab_karaoke(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    stage_t = max(0.0, t - 1080 / FPS)

    cmp_in = st.arrive(t, 1086 / FPS, 1098 / FPS)
    cmp_out = 1.0 - st.travel(t, 1146 / FPS, 1160 / FPS) if frame >= 1146 else 1.0
    cmp_alpha = cmp_in * cmp_out if frame < 1160 else 0.0
    is_word_mode = frame >= 1116  # Beat 31 (18.60s)!
    flip_glow = math.sin(math.pi * (frame - 1116) / 18.0) if 1116 <= frame <= 1134 else 0.0

    # V6 Dynamic Macro Punch-In (1.0x -> 1.16x -> 1.02x) right on Beat 31 Word-by-word Aha! snap!
    if frame < 1116:
        punch_z = 1.0
    elif frame < 1162:
        p_in = st.arrive(t, 1116 / FPS, 1128 / FPS)
        p_rel = st.travel(t, 1134 / FPS, 1162 / FPS)
        punch_z = 1.0 + 0.15 * p_in * (1.0 - 0.85 * p_rel)
    else:
        punch_z = 1.02

    pal_shift = st.travel(t, 1152 / FPS, 1258 / FPS, power=1.35) if frame >= 1152 else 0.0

    rgb = cinema.draw_v4_karaoke_stage(
        surface, t, stage_t, frame,
        lines=KARAOKE_LINES,
        track_title="Small Hours",
        artist="Floating Lyrics  ·  Studio",
        stage_duration=4.8,
        palette_shift=pal_shift,
        flat_line_mode=not is_word_mode,
        compare_pill_alpha=cmp_alpha,
        compare_is_karaoke=is_word_mode,
        compare_flip_glow=flip_glow,
        show_beat_dots=(1116 <= frame < 1158),
        punch_zoom=punch_z,
    )
    if 1116 <= frame <= 1122:
        rgb = transitions.chromatic_edge_split(rgb, shift_px=4)
    return rgb


# ── Act 5C (21.00s - 22.80s, f1260..1367): SEAMLESS PHYSICAL SHRINK-INTO-BEZEL MATCH-CUT! ──
def _render_act5_c_landscape_phone(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Continuously zooms-and-shrinks the live 1920x1080 full-bleed Karaoke Stage (1.72x -> 1.00x)
    right down into the sculptural horizontal obsidian-titanium Android phone bezel on the reflective desk!"""
    stage_t = max(0.0, t - 1080 / FPS)
    pull_p = st.arrive(t, 1260 / FPS, 1298 / FPS)
    text_p = st.arrive(t, 1272 / FPS, 1296 / FPS)
    return cinema.draw_landscape_android_phone_stage(
        surface, t, stage_t, frame, lines=KARAOKE_LINES, pull_p=pull_p, text_p=text_p,
    )


# ── Act 6 (22.80s - 25.60s, f1368..1536): Spring-Overshoot Sculptural End Mark (1.60s static hold) ──
def _render_act6_finale(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    global _SETTLED_FINALE_RGB
    t_land = 1368 / FPS     # 22.800s (exact Resonance crest-8.66 final resolving impact!)
    t_settled = 1440 / FPS  # 24.000s -> 1.60s completely static hold through frame 1536 (25.60s)
    if frame >= 1440 and _SETTLED_FINALE_RGB is not None:
        return _SETTLED_FINALE_RGB
    rgb = cinema.draw_sculptural_finale(surface, t, t_land=t_land, t_settled=t_settled)
    if frame >= 1440:
        _SETTLED_FINALE_RGB = rgb.copy()
    return rgb


# ── Master Scene Router (V6 High-Adrenaline Transitions & Match-Cuts!) ──
def scene(t: float, frame: int) -> np.ndarray:
    """Render exact 1920x1080 uint8 sRGB frame."""
    # Act 1A: "Any music player." hook (f0..113)
    if frame < 114:
        return _render_act1_any_player(_SURF_A, t, frame)

    # Transition 1 (f114..143): High-velocity fx.split + radial zoom punch + RGB chromatic split + 2.5D perspective swing!
    if frame < 144:
        p = st.travel(t, 114 / FPS, 144 / FPS, power=2.1)
        pa = _render_act1_any_player(_SURF_A, t, frame)
        pb = _render_act1_chat_and_maps(_SURF_B, t, frame)
        # 2.5D turntable perspective arrival on the incoming obsidian Android phone (14° -> 0°)!
        yaw = 14.0 * (1.0 - p)
        zoom_punch = 1.0 + 0.16 * math.sin(math.pi * p)
        pb_3d = transitions.perspective_25d_swing(pb, yaw_deg=yaw, zoom=zoom_punch, blur_x=18.0 * math.sin(math.pi * p))
        out = fx.split(pa, pb_3d, p, axis="x", pivot=0.5, bend=0.32, roll=0.38)
        if 122 <= frame <= 134:
            vel = math.sin(math.pi * (frame - 122) / 12.0)
            out = transitions.chromatic_edge_split(out, shift_px=round(7.0 * vel))
        return out

    # Act 1B-Left: Live Chat (1.0x) -> Macro 1.16x Punch-In Maps (f144..323)
    if frame < 324:
        return _render_act1_chat_and_maps(_SURF_A, t, frame)

    # Transition 2 (f324..333): High-energy 9-frame staggered fx.bands slam shifting phone LEFT -> RIGHT!
    if frame < 334:
        p = st.travel(t, 324 / FPS, 334 / FPS, power=1.9)
        pa = _render_act1_chat_and_maps(_SURF_A, t, frame)
        pb = _render_act1_right_article(_SURF_B, t, frame)
        out = fx.bands(pa, pb, p, cuts=[260, 540, 820], order=[0.0, 0.25, 0.12, 0.38], lag=0.32, blur=32, direction=1, axis="x")
        if 326 <= frame <= 332:
            out = transitions.chromatic_edge_split(out, shift_px=5)
        return out

    # Act 1B-Right: Phone anchored RIGHT (x=65%) on bright Article + YT Music flip (f334..424)
    if frame < 425:
        return _render_act1_right_article(_SURF_A, t, frame)

    # Transition 2B (f425..435): Elastic whip-blur slam pulling phone back to center-left for Free-Form Resize!
    if frame < 436:
        p = st.travel(t, 425 / FPS, 436 / FPS, power=2.0)
        pa = _render_act1_right_article(_SURF_A, t, frame)
        pb = _render_act2a_resize(_SURF_B, t, frame)
        out = fx.bands(pa, pb, p, cuts=[340, 720], order=[0.20, 0.0, 0.30], lag=0.30, blur=34, direction=-1, axis="x")
        return transitions.directional_motion_blur(out, dx=20.0 * math.sin(math.pi * p), dy=0.0)

    # Act 2A: Free-Form Corner Resize with elastic breathing (f436..539)
    if frame < 540:
        return _render_act2a_resize(_SURF_A, t, frame)

    # Act 2B: Explosive Staggered Window Configs Tab Card Ejection & Live Morph (f540..713)
    if frame < 714:
        return _render_act2b_configs(_SURF_A, t, frame)

    # Transition 3 (f714..725): 100ms Mute-Drop + 12-frame Vertical Whip-Blur Chromatic Polarity Slam!
    if frame < 726:
        p = st.travel(t, 714 / FPS, 726 / FPS, power=1.9)
        pa = _render_act2b_configs(_SURF_A, t, frame)
        pb = _render_act3_one_tap_sync(_SURF_B, t, frame)
        return transitions.vertical_whip_slam(pa, pb, p)

    # Act 3: "Off-beat lyrics?" -> "+0.4s Emerald Shockwave" -> "Locked in one tap." + Studio Version ✓ (f726..863)
    if frame < 864:
        return _render_act3_one_tap_sync(_SURF_A, t, frame)

    # Transition 4 (f864..938): TRUE MATCH-CUT — Glowing Waveform Playhead Detaches & Sweeps L->R as Japanese Prism Beam!
    if frame < 939:
        # Phase A (f864..874): Playhead streaks from center (x=960) to left edge (x=40) to wind up!
        # Phase B (f874..938): Playhead laser rockets Left->Right (x=40 -> 1880), wiping bright Act 3 -> Obsidian Act 4 JP!
        if frame < 874:
            u = st.travel(t, 864 / FPS, 874 / FPS, power=2.0)
            beam_x = st.mix(960.0, 40.0, u)
            pa = _render_act3_one_tap_sync(_SURF_A, t, frame)
            return cinema.apply_glass_prism_beam(pa, beam_x, y_top=0, y_bot=tokens.HEIGHT, intensity=0.85 + 0.35 * u)
        else:
            u = st.travel(t, 874 / FPS, 938 / FPS, power=1.18)
            beam_x = st.mix(40.0, 1890.0, u)
            pa = _render_act3_one_tap_sync(_SURF_A, t, frame)
            pb = _render_act4_ai_translation(_SURF_B, t, frame, external_beam_x=beam_x)
            # Razor-clean feathered vertical wipe directly on the laser beam's X coordinate!
            xx = np.arange(tokens.WIDTH, dtype=np.float32)[None, :]
            mask = np.clip((beam_x - xx) / 22.0, 0.0, 1.0)[..., None]
            comp = np.rint(pa.astype(np.float32) * (1.0 - mask) + pb.astype(np.float32) * mask).clip(0, 255).astype(np.uint8)
            beam_int = 1.15 * (math.sin(math.pi * min(1.0, max(0.05, u))) ** 0.45)
            return cinema.apply_glass_prism_beam(comp, beam_x, y_top=0, y_bot=tokens.HEIGHT, intensity=beam_int)

    # Act 4 (f939..1073): Japanese settled -> Chromatic fx.Transfer ink burst into Korean + Free/Pro AI pills!
    if frame < 1074:
        return _render_act4_ai_translation(_SURF_A, t, frame)

    # Transition 5 (f1074..1096): 133ms Breathless Beat-Stop -> Cellular fx.Front + Chromatic Plasma Drop on f1080!
    if frame < 1097:
        p = st.travel(t, 1074 / FPS, 1097 / FPS, power=2.1)
        pa = _render_act4_ai_translation(_SURF_A, t, frame)
        pb = _render_act5_ab_karaoke(_SURF_B, t, frame)
        front = cinema.build_stage_eruption_front()
        cover, rim = front.at(p, softness=0.030, width=0.042)
        out = fx.matte(pa, pb, cover)
        out = fx.spill(out, rim, tokens.rgb("#4ADE80"), radius=38.0, gain=0.82)
        if 1079 <= frame <= 1087:
            out = transitions.chromatic_edge_split(out, shift_px=6)
        return out

    # Act 5A & 5B: 1.16x Macro Punch-In Word-by-Word Aha! + Dynamic Concert Palette 2-Line Sweep (f1097..1259)
    if frame < 1260:
        return _render_act5_ab_karaoke(_SURF_A, t, frame)

    # Act 5C: SEAMLESS PHYSICAL SHRINK-INTO-TITANIUM-BEZEL MATCH-CUT into Landscape Standby Phone! (f1260..1361)
    if frame < 1362:
        return _render_act5_c_landscape_phone(_SURF_A, t, frame)

    # Transition 6 (f1362..1376): High-Speed Converging fx.bands Shutter Slam dead-on f1368 final impact!
    if frame < 1377:
        p = st.travel(t, 1362 / FPS, 1377 / FPS, power=2.0)
        pa = _render_act5_c_landscape_phone(_SURF_A, t, frame)
        pb = _render_act6_finale(_SURF_B, t, frame)
        return transitions.converging_shutter_slam(pa, pb, p)

    # Act 6: Sculptural Brand Finale with spring overshoot + 1.60s completely stationary clean hold (f1377..1536)
    return _render_act6_finale(_SURF_A, t, frame)


def build_audio_plan(work_dir: Path):
    """Build Pro Cinema Audio Plan (V6):
    - Music: Resonance by Scott Buckley (CC BY 4.0, exact 100.0 BPM):
      * f0 (0.00s) -> 12.095s (instant punchy dark-electronic hook on frame 0!)
      * f1080 (18.00s) -> 220.470s (MASSIVE +7.0 dB Hollywood climax drop on Karaoke eruption!)
      * f1368 (22.80s) -> 258.890s (RAZOR-SHARP crest-8.66 closing impact decaying to -120 dB silence!)
    - 3 Commercial Breath/Mute-Drops carved right before major slams (f714-720, f860-866, f1072-1080)!
    - 12 Real Studio-Miked CC0 Foley recordings (BigSoundBank & Freesound CC0) with stereo motion panning!"""
    active_bed = st.music_cut(
        str(MUSIC_PATH),
        [
            (0, 12.095),       # Exact punchy groove downbeat b020 on frame 0!
            (1080, 220.470),   # Exact +7.0 dB climax drop dead-on f1080 (18.00s)!
            (1368, 258.890),   # Exact crest-8.66 final resolving impact dead-on f1368 (22.80s)!
        ],
        seconds=SECONDS,
        fps=FPS,
        overlap=0.025,
    )
    # Carve razor-sharp commercial breath/mute-drops right before our 3 biggest visual slams!
    bed = pro_audio.apply_breath_drops(
        active_bed,
        FPS,
        drops=[
            (714, 720, 0.06),   # 100ms mute-drop right before Vertical Whip-Blur Polarity Slam!
            (860, 866, 0.16),   # 100ms breath dip right before Playhead-to-Prism Laser Match-Cut!
            (1072, 1080, 0.04), # 133ms breathless beat-stop right before Karaoke Climax Drop!
        ],
    )

    clips = pro_audio.prepare_pro_foley(AUDIO_V6, work_dir / "pro_sfx")
    c_path = lambda k: str(clips[k][0])
    c_hit = lambda k: clips[k][1]

    cues = [
        # Act 1A: Crisp real Apple Magic Mouse & pen detents snapping the 6 music player pills on beat
        st.Cue(c_path("magic_click"), 10, c_hit("magic_click"), 0.0, 0.10, -11.5, "Spotify pill snaps in (Magic Mouse)", pan=-0.35, speed=0.96),
        st.Cue(c_path("pen_detent"), 30, c_hit("pen_detent"), 0.0, 0.11, -12.0, "Apple Music pill snaps in (Pen click)", pan=0.35, speed=1.06),
        st.Cue(c_path("magic_click"), 52, c_hit("magic_click"), 0.0, 0.10, -11.0, "Tidal & Local pills lock", pan=0.0, speed=1.14),
        # Transition 1: Paper tear seam crack + reversed air suction + real air pass on 2.5D phone swing!
        st.Cue(c_path("paper_tear"), 122, c_hit("paper_tear"), 0.0, 0.38, -9.5, "fx.split seam crack (Torn paper)", pan=0.0),
        st.Cue(c_path("whoosh_pass"), 128, c_hit("whoosh_pass"), 0.0, 0.56, -8.5, "2.5D perspective Android phone swing (Air pass)", pan=-0.22),
        # Act 1B: Macro punch-in to Maps (shutter + air pass) -> Maps banner dock -> Left->Right polarity slam!
        st.Cue(c_path("shutter_snap"), 216, c_hit("shutter_snap"), 0.0, 0.22, -10.5, "Macro 1.16x punch-in to Maps (Camera shutter)", pan=-0.20),
        st.Cue(c_path("magic_click"), 270, c_hit("magic_click"), 0.0, 0.10, -11.5, "Slim lyric bar docks cleanly below Maps banner", pan=-0.25, speed=0.92),
        st.Cue(c_path("whoosh_pass"), 328, c_hit("whoosh_pass"), 0.0, 0.48, -9.0, "Staggered fx.bands shifts phone Left->Right", pan=0.35, speed=1.24),
        st.Cue(c_path("pen_detent"), 360, c_hit("pen_detent"), 0.0, 0.11, -11.0, "Live player switch to YouTube Music", pan=0.35, speed=1.18),
        # Act 2A & 2B: Elastic pull + real mechanical winder ratchet during corner resize + staggered card ejection!
        st.Cue(c_path("whoosh_rev"), 432, c_hit("whoosh_rev"), 0.0, 0.60, -10.5, "Elastic pull back for Free-Form Resize", pan=-0.25, speed=1.22),
        st.Cue(c_path("winder_ratchet"), 448, c_hit("winder_ratchet"), 0.0, 0.85, -13.0, "Mechanical corner resize drag (Winder ratchet)", pan=-0.28),
        st.Cue(c_path("shutter_snap"), 540, c_hit("shutter_snap"), 0.0, 0.22, -10.0, "Window Configs — Styling cards eject (Camera shutter)", pan=0.30),
        st.Cue(c_path("pen_detent"), 604, c_hit("pen_detent"), 0.0, 0.11, -10.5, "Window Configs — Element Visibilities flips open", pan=0.28, speed=1.10),
        st.Cue(c_path("pen_detent"), 660, c_hit("pen_detent"), 0.0, 0.11, -10.5, "Window Configs — Translation Settings flips open", pan=0.28, speed=1.20),
        # Transition 3 & Act 3: 100ms mute-drop -> cinema slam -> real Stopwatch ticking -> +0.4s tactile lock -> Studio Version!
        st.Cue(c_path("whoosh_rev"), 719, c_hit("whoosh_rev"), 0.0, 0.60, -9.5, "Pre-slam suction into vertical whip polarity slam", pan=0.0, speed=1.25),
        st.Cue(c_path("cinema_slam"), 720, c_hit("cinema_slam"), 0.0, 0.36, -8.5, "Vertical whip polarity slam into One-Tap Sync (Clapper + Sub)", pan=0.0),
        st.Cue(c_path("stopwatch_ticks"), 730, c_hit("stopwatch_ticks"), 0.0, 1.02, -11.5, "Stopwatch ticking during Off-beat lyrics? (-0.4s early)", pan=0.0),
        st.Cue(c_path("tactile_lock"), 792, c_hit("tactile_lock"), 0.0, 0.28, -8.8, "+0.4s emerald shockwave lock (Magic Mouse + Glass)", pan=0.0),
        st.Cue(c_path("magic_click"), 816, c_hit("magic_click"), 0.0, 0.10, -10.0, "Studio Version ✓ locked", pan=0.32, speed=1.14),
        # Transition 4 & Act 4: Playhead-to-Prism L->R stereo glass sweep + Korean fx.Transfer impact!
        st.Cue(c_path("whoosh_pass"), 882, c_hit("whoosh_pass"), 0.0, 0.56, -9.0, "Playhead detaches and sweeps L->R", pan=0.0, speed=0.95),
        st.Cue(c_path("prism_glass_sweep"), 904, c_hit("prism_glass_sweep"), 0.0, 1.02, -7.8, "L->R panned glass/metal foley following emerald prism beam", pan=0.0),
        st.Cue(c_path("shutter_snap"), 976, c_hit("shutter_snap"), 0.0, 0.22, -9.5, "Explosive fx.Transfer ink burst Japanese -> Korean", pan=0.0, speed=0.94),
        # Transition 5 & Act 5: Reversed Metro hydraulic sub-riser -> 133ms beat-stop -> MASSIVE Cinema Slam on Climax Drop!
        st.Cue(c_path("metro_sub_riser"), 1076, c_hit("metro_sub_riser"), 0.0, 1.30, -7.5, "Reversed metro hydraulic sub-riser into breathless drop", pan=0.0),
        st.Cue(c_path("cinema_slam"), 1080, c_hit("cinema_slam"), 0.0, 0.36, -7.8, "Karaoke Stage cellular eruption on Resonance Climax Drop!", pan=0.0),
        st.Cue(c_path("tactile_lock"), 1116, c_hit("tactile_lock"), 0.0, 0.26, -9.5, "1.16x macro punch into Word-by-word Karaoke Aha!", pan=0.0, speed=1.15),
        st.Cue(c_path("whoosh_pass"), 1268, c_hit("whoosh_pass"), 0.0, 0.56, -8.8, "Seamless shrink-into-titanium-bezel camera dolly-out", pan=0.0, speed=1.06),
        # Transition 6 & Act 6: Converging shutters cinema slam dead-on f1368 final resolving impact!
        st.Cue(c_path("whoosh_rev"), 1367, c_hit("whoosh_rev"), 0.0, 0.60, -9.5, "Converging shutter suction into End Mark", pan=0.0, speed=1.35),
        st.Cue(c_path("cinema_slam"), 1368, c_hit("cinema_slam"), 0.0, 0.36, -8.2, "Converging shutter slam punching out official icon", pan=0.0),
    ]

    # Tight fast-attack commercial sidechain ducking under hero foley slams & detents
    ducks = [
        (126, 0.04, 0.14, 3.0),
        (216, 0.03, 0.12, 2.5),
        (328, 0.04, 0.12, 2.8),
        (540, 0.03, 0.12, 2.6),
        (720, 0.03, 0.15, 3.8),
        (792, 0.03, 0.14, 3.4),
        (904, 0.06, 0.18, 3.0),
        (1080, 0.04, 0.14, 3.6),
        (1116, 0.03, 0.12, 2.6),
        (1368, 0.03, 0.15, 3.2),
    ]
    return bed, cues, ducks


def save_hero_stills(out_dir: Path, *, audit_extra: bool = False) -> list[Path]:
    """Render and save all 8 crisp 1080p V6 hero keyframe PNGs (plus optional extra audit stills)."""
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
        "Floating Lyrics - Master Launch Film V6 (01-launch) | 1920x1080 @ 60fps | 25.6s",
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
    parser = argparse.ArgumentParser(description="Build Floating Lyrics 01-launch Master Film V6")
    parser.add_argument("--stills-only", action="store_true", help="Only render the 8 hero keyframe PNGs")
    parser.add_argument("--audit-extra", action="store_true", help="Also render intermediate audit PNGs to work/audit/")
    parser.add_argument("--audio-only", action="store_true", help="Reuse existing picture-<revision>.mp4 and mix audio + stills + contact sheet")
    parser.add_argument("--revision", default="v6", help="Build revision tag")
    args = parser.parse_args()

    out_dir = FILM_DIR / "out"
    work_dir = FILM_DIR / "work"
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    if args.stills_only:
        save_hero_stills(out_dir, audit_extra=args.audit_extra)
        return

    cuts = [114, 144, 216, 324, 334, 425, 436, 540, 604, 660, 714, 726, 864, 939, 972, 1074, 1097, 1260, 1362, 1377]

    pic_mp4 = work_dir / f"picture-{args.revision}.mp4"
    if not args.audio_only:
        if pic_mp4.exists():
            pic_mp4.unlink()
        print(f"Rendering V6 cinema master picture ({TOTAL_FRAMES} frames @ 1920x1080 60fps Rec.709)...")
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
    print("Mixing 100 BPM Resonance (Scott Buckley) + 12 real CC0 studio foley clips (-14.2 LUFS)...")
    st.finish(
        str(pic_mp4),
        str(final_mp4),
        SECONDS,
        FPS,
        bed=bed,
        cues=cues,
        ducks=ducks,
        fade=0.35,
        lufs=-14.6,
        log=str(cues_log),
    )

    matches = st.sync_cues(str(final_mp4), cues, fps=FPS)
    matches_path = work_dir / "matches.json"
    matches_path.write_text(json.dumps(matches, indent=2), encoding="utf-8")
    print(f"Saved audio sync check: {matches_path}")

    save_hero_stills(out_dir, audit_extra=args.audit_extra)
    save_contact_sheet(final_mp4, out_dir / "contact-sheet.png")
    print(f"V6 Master Launch Film complete: {final_mp4}")


if __name__ == "__main__":
    main()
