"""Floating Lyrics — Master Launch Film V3 (01-launch)
Cinema-grade 1920x1080 @ 60fps progressive Rec.709 H.264 MP4 + 48kHz stereo AAC.

V3 nails all 3 core product truths inside the first 8 seconds while preserving 100%
of V2's cinema-grade polish (zero PowerPoint headers, zero toy wireframes, real fx.py
compositing, optical DOF Karaoke Stage, sculptural studio paper finale):
  1. Works with ANY Android music player (Spotify, YouTube Music, Apple Music, SoundCloud, Tidal, Local FLAC/MP3).
  2. Lives on a sculptural obsidian-titanium Android PHONE (9:41 · 5G, punch-hole camera, gesture nav).
  3. Floats OVER live apps (Chat typing, Maps navigation with touch-drag nudge, scrolling Article)
     with minimal disruption to whatever you are doing.

Scored dead-on 129.0 BPM (KV — Pool, CC BY 4.0) + original procedural studio foley.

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

# ── Master Timeline Constants (KV - Pool @ 129.0 BPM, unbroken build -> Beat 32 Drop @ 14.88s -> Beat 48 Hit @ 22.33s) ──
SECONDS = 25.0
FPS = tokens.FPS
TOTAL_FRAMES = round(SECONDS * FPS)  # 1500 frames

AUDIO_DL = FILM_DIR / "audio" / "downloads"
MUSIC_PATH = AUDIO_DL / "kv-pool.mp3"

# 7 Hero Keyframe Stills for Visual Director Self-Audit
HERO_STILLS = [
    ("01-any-player", 104),                   # 1.73s: "Any music player." + Spotify/YouTube Music/Apple Music/SoundCloud/Tidal/Local
    ("02-phone-chat-overlay", 248),           # 4.13s: Sculptural obsidian Android phone typing in live Chat + slim Floating Lyrics strip
    ("03-phone-maps-minimal-disruption", 386),# 6.43s: Maps navigation with slim strip nudged cleanly below green turn banner ("Never in your way.")
    ("04-macro-sync", 684),                   # 11.40s: 2.2x bright studio macro, cleaned Midnight Drive, +0.2s locked, Studio Version ✓
    ("05-ink-translation", 836),              # 13.93s: Deep slate Hangul + fx.Transfer pronunciation & AI translation + Free BYOK
    ("06-karaoke-stage", 1072),               # 17.87s: Full-bleed Apple Music Sing Karaoke Stage with optical DOF + fx.spill halation
    ("07-end-mark", 1455),                    # 24.25s: Sculptural 168px icon + "Any player. Any app. Never in your way." end hold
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


# ── Beat 1: "Any Music Player." Hook (0.00s - 2.70s · Full-Bleed Obsidian #090D0C) ──
def _render_beat1_any_player(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Obsidian studio hook: bold 'Any music player.' + rhythmic 129 BPM snap of all 6 player pills."""
    orbs = [
        (960.0 + 120.0 * math.sin(t * 1.4), 460.0, 780.0, "#104E3E", 0.56),
        (540.0, 260.0, 520.0, "#193056", 0.36),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1412", base_bot="#060A0A", orbs=orbs)
    c = surface.canvas

    # Giant kinetic headline "Any music player." centered optically in upper half
    p_head = st.arrive(t, 0.0, 0.24)
    sc = 1.07 - 0.07 * p_head
    c.save()
    c.translate(tokens.WIDTH / 2.0, 386.0)
    c.scale(sc, sc)
    w_full, _ = typography.measure_text("Any music player.", 128.0, tokens.FONT_BOLD, tracking=-0.040)
    w_any, _ = typography.measure_text("Any ", 128.0, tokens.FONT_BOLD, tracking=-0.040)
    lx = -w_full / 2.0
    typography.draw_text(
        c,
        "Any",
        lx,
        0.0,
        128.0,
        tokens.argb("#6EE7B7", min(1.0, 0.4 + 0.6 * p_head)),
        tokens.FONT_BOLD,
        align=0.0,
        tracking=-0.040,
        center_y=True,
        blur_sigma=4.0 * (1.0 - p_head),
    )
    typography.draw_text(
        c,
        "music player.",
        lx + w_any,
        0.0,
        128.0,
        tokens.argb("#FFFFFF", min(1.0, 0.4 + 0.6 * p_head)),
        tokens.FONT_BOLD,
        align=0.0,
        tracking=-0.040,
        center_y=True,
        blur_sigma=4.0 * (1.0 - p_head),
    )
    c.restore()

    # Crisp 2-row rhythmic ecosystem snap on 129 BPM half-beats (Spotify, YouTube Music, Apple Music, SoundCloud, Tidal, Local)
    cinema.draw_player_ecosystem_row(c, t, y_center=596.0, start_t=0.22, step_s=0.2325)

    # Subtle unified readout once all 6 have snapped (~1.55s)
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


# ── Beat 2: Sculptural Obsidian Android Phone · Live Chat -> Maps (Drag Nudge) -> Article ──
def _render_beat2_phone_showcase(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Asymmetric hardware cinema: photoreal obsidian-titanium Android phone at x=35%
    showing real active Chat typing, Maps navigation (with touch-drag nudge of slim lyric bar),
    and bright Article scroll — paired with crisp fx.rack negative-space copy on the right."""
    local_t = max(0.0, t - 126 / FPS)

    # Subtle studio ambient lighting shift as phone apps switch (deep obsidian-emerald -> midnight-teal -> warm-slate)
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

    # Phone horizontal framing: commanding left-of-center (cx=668px = 34.8% W, h=906px = 83.9% H!)
    # Slight entrance glide right as Beat 1's fx.split parts open
    phone_in = st.arrive(t, 126 / FPS, 174 / FPS)
    phone_cx = 668.0
    phone_cy = 540.0 + 26.0 * (1.0 - phone_in)

    # App timeline inside the Android screen:
    #   App 0 (Live Chat):       f126 .. f293 (2.10s .. 4.88s)
    #   Swipe 0 -> 1 (Maps):     f293 .. f319 (4.88s .. 5.32s)
    #   App 1 (Live Maps):       f319 .. f433 (5.32s .. 7.22s)
    #   Swipe 1 -> 2 (Article):  f433 .. f459 (7.22s .. 7.65s)
    #   App 2 (Bright Article):  f459 .. f558 (7.65s .. 9.30s)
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

    # Compact Floating Lyrics strip glides in below Android status bar (f144..f168),
    # then in Maps (f332..f366) a translucent touch-ripple gently drags it down below the green turn banner!
    # In Article (f440..f466), it glides smoothly back up to the clean top slot!
    ov_in = st.arrive(t, 144 / FPS, 170 / FPS)
    top_slot_chat = 108.0   # sits right below Chat's header bar, leaving messages & keyboard 100% open!
    maps_open_slot = 186.0  # glides clearly down into open dark map space below Maps' green turn banner!
    top_slot_art = 54.0     # sits ultra-slim right under Android's 9:41 status bar while Article scrolls freely!

    if frame < 328:
        ov_y = top_slot_chat - 22.0 * (1.0 - ov_in)
        drag_touch_p = 0.0
    elif frame < 372:
        # Delicate touch-ripple drags the slim strip smoothly down clear of Maps' green turn banner!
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

    # Synced lyrics advance seamlessly across ALL THREE apps without ever blinking!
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

    # Live player badge flips cleanly Spotify -> YouTube Music at f478 (7.97s) in the Article beat!
    ov_source = ("YouTube Music", "#FF2D46") if frame >= 478 else ("Spotify", "#1DB954")

    strip_rect = cinema.draw_sculptural_android_phone(
        c,
        phone_cx,
        phone_cy,
        w=424.0,
        h=906.0,
        app_from=app_from,
        app_to=app_to,
        swipe_p=swipe_p,
        app_local_t=app_lt,
        overlay_y_rel=ov_y,
        overlay_alpha=ov_in,
        overlay_source=ov_source,
        active_line=small_hours[l_idx],
        next_line=small_hours[l_idx + 1],
        line_slide_dy=l_dy,
        drag_touch_p=drag_touch_p,
        t=t,
    )

    # ── Right Negative-Space Editorial Typography (Asymmetric Cinema, x=1040, ZERO top header!) ──
    tx = 1044.0
    if 158 <= frame < 316:
        # Phase A (Live Chat): "On your phone. / Over any app."
        p1 = st.arrive(t, 158 / FPS, 182 / FPS)
        p2 = st.arrive(t, 174 / FPS, 198 / FPS)
        ex = 1.0 - st.travel(t, 296 / FPS, 316 / FPS)
        a1, a2 = p1 * ex, p2 * ex
        if a1 > 0.01:
            typography.draw_text(c, "On your phone.", tx, 454.0 + 18.0 * (1.0 - p1), 76.0, tokens.argb("#FFFFFF", a1), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p1))
        if a2 > 0.01:
            typography.draw_text(c, "Over any app.", tx, 542.0 + 18.0 * (1.0 - p2), 76.0, tokens.argb("#6EE7B7", a2), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p2))
            typography.draw_text(c, "Reply to messages without leaving the song.", tx, 620.0 + 12.0 * (1.0 - p2), 24.0, tokens.argb("#9CB5AA", 0.92 * a2), tokens.FONT_REGULAR, center_y=True)
            # Subtle active player chip
            surfaces.draw_pill(c, tx, 668.0, "Playing from Spotify", bg_color=tokens.argb("#11261E", 0.92 * a2), text_color=tokens.argb("#A7F3D0", a2), border_color=tokens.argb("#1DB954", 0.55 * a2), size=17.0, height=42.0, pad_x=20.0, dot_color=tokens.argb("#1DB954", a2))

    elif 316 <= frame < 448:
        # Phase B (Maps + Touch-Drag Nudge): "Never in your way."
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
        # Phase C (Bright Article Scroll + Multi-Player Switch): "Read. Scroll. Stay synced."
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

    # Subtle linear-light emerald contact glow when slim strip settles after drag (f366) or switches player (f478)
    if 366 <= frame <= 388:
        u = (frame - 366) / 22.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in strip_rect), math.sin(math.pi * u) * 0.65, radius=24.0, corner_radius=20.0)
    if 478 <= frame <= 498:
        u = (frame - 478) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in strip_rect), math.sin(math.pi * u) * 0.72, color_hex="#FF4D6D", radius=24.0, corner_radius=20.0)

    return cinema.apply_cinema_grain(rgb, frame)


# ── Beat 3: Bright Studio 2.2x Macro Sync & Dirty-Title Auto-Clean (9.30s - 11.90s) ──
def _render_beat3_macro_sync(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Preserves V2's bright architectural studio 2.2x macro overlay: live dirty-title
    cleaning (kinetic.SharedText) + +0.2s timing lock (fx.spill) + Studio Version ✓."""
    cinema.fill_studio_paper(surface)
    c = surface.canvas

    dolly_p = st.arrive(t, 558 / FPS, 598 / FPS)
    sc = 1.03 - 0.03 * dolly_p

    card_w, card_h = 1480.0, 620.0
    card_x = (tokens.WIDTH - card_w) / 2.0
    card_y = (tokens.HEIGHT - card_h) / 2.0 - 8.0

    # Lock states aligned tightly to 129 BPM beats inside 9.30s - 11.90s
    clean_u = st.travel(t, 578 / FPS, 606 / FPS, power=2.2)  # Dirty title strips junk live (9.63s -> 10.10s)
    is_locked = frame >= 628                                 # Beat 22.5 (10.47s): +0.2s timing lock!
    is_studio = frame >= 670                                 # Beat 24   (11.17s): Studio Version ✓!

    c.save()
    c.translate(tokens.WIDTH / 2.0, tokens.HEIGHT / 2.0)
    c.scale(sc, sc)
    c.translate(-tokens.WIDTH / 2.0, -tokens.HEIGHT / 2.0)

    emerald_charge = math.sin(math.pi * (frame - 628) / 24.0) if 628 <= frame <= 652 else 0.0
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

    # Macro Header: Dirty-title cleaning via kinetic.SharedText
    surfaces.draw_app_icon(c, card_x + 48, card_y + 42, 54, shadow=False)
    shared_title = cinema.get_dirty_title_shared()
    c.save()
    c.translate(-34.0, (card_y + 69.0) - 334.8)
    title_paint = sk.Paint(AntiAlias=True, Color=tokens.argb("#E6F4EE", 1.0))
    accent_paint = sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 1.0))
    shared_title.draw(c, clean_u, title_paint, accent=accent_paint if clean_u > 0.15 else None)
    c.restore()

    if clean_u >= 0.72:
        cl_a = min(1.0, (clean_u - 0.72) / 0.28)
        surfaces.draw_pill(
            c, card_x + card_w - 236, card_y + 46, "Auto-cleaned",
            bg_color=tokens.argb("#123C2E", 0.95 * cl_a), text_color=tokens.argb("#6EE7B7", cl_a),
            border_color=tokens.argb("#34D399", 0.65 * cl_a), size=18.5, height=46.0, pad_x=22.0, dot_color=tokens.argb("#34D399", cl_a),
        )
    else:
        surfaces.draw_pill(
            c, card_x + card_w - 236, card_y + 46, "Raw metadata",
            bg_color=tokens.argb("#3A2914", 0.92), text_color=tokens.argb("#FCD34D", 0.96),
            border_color=tokens.argb("#F59E0B", 0.45), size=18.5, height=46.0, pad_x=22.0, dot_color=tokens.argb("#F59E0B", 1.0),
        )

    c.drawLine(card_x + 44, card_y + 126, card_x + card_w - 44, card_y + 126, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.5))

    # Macro Center Active Lyric Band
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
        prev_m, act_m, next_m, mdy = "The city settles into blue", "A little light comes drifting through", "We take the long way home tonight", 0.0
    elif not is_studio:
        prev_m, act_m, next_m = "A little light comes drifting through", "We take the long way home tonight", "And keep the quiet in our sight"
        mdy = 42.0 * (1.0 - st.arrive(t, 628 / FPS, 628 / FPS + 0.22))
    else:
        prev_m, act_m, next_m = "We take the long way home tonight", "And keep the quiet in our sight", "The pages turn, the music stays"
        mdy = 42.0 * (1.0 - st.arrive(t, 670 / FPS, 670 / FPS + 0.22))

    c.save()
    c.clipRect(sk.Rect.MakeLTRB(card_x + 48, card_y + 136, card_x + card_w - 48, card_y + 468))
    mid_y = (band_t + band_b) / 2.0 + mdy
    typography.draw_text(c, prev_m, card_x + 84, mid_y - 96, 30.0, tokens.argb("#9AB2A7", 0.42), tokens.FONT_REGULAR, center_y=True)
    typography.draw_text(c, act_m, card_x + 84, mid_y, 58.0, tokens.argb("#E6FFF3" if is_locked else "#FDE68A", 1.0), tokens.FONT_BOLD, tracking=-0.028, center_y=True)
    typography.draw_text(c, next_m, card_x + 84, mid_y + 96, 31.0, tokens.argb("#B6C8C0", 0.56), tokens.FONT_REGULAR, center_y=True)
    c.restore()

    # Macro Bottom Control Rail: +0.2s Timing Lock + Lyric Switcher
    rail_y = card_y + card_h - 118
    c.drawLine(card_x + 44, rail_y, card_x + card_w - 44, rail_y, sk.Paint(Color=tokens.argb("#FFFFFF", 0.10), StrokeWidth=1.5))

    py = rail_y + 28
    px = card_x + 48
    st_bg = tokens.argb("#114030" if is_locked else "#482F10", 0.96)
    st_fg = tokens.argb("#6EE7B7" if is_locked else "#FCD34D", 1.0)
    r_st = surfaces.draw_pill(
        c, px, py, "Synced   +0.2s" if is_locked else "Lag   -0.2s",
        bg_color=st_bg, text_color=st_fg, border_color=tokens.argb("#34D399" if is_locked else "#F59E0B", 0.55),
        size=22.0, height=58.0, pad_x=26.0, dot_color=st_fg,
    )
    px = r_st[2] + 18
    r_m = surfaces.draw_pill(c, px, py, "-0.2s", bg_color=tokens.argb("#22322D", 0.95), text_color=tokens.argb("#C6D8D0", 0.90), size=21.0, height=58.0, pad_x=24.0)
    px = r_m[2] + 14

    nudge_press = max(0.0, 1.0 - abs(t - 628 / FPS) / 0.22) if 620 <= frame <= 646 else 0.0
    r_plus = surfaces.draw_pill(
        c, px, py, "+0.2s",
        bg_color=tokens.argb("#10A37F" if nudge_press > 0.15 else "#22322D", 0.98),
        text_color=tokens.argb("#FFFFFF" if nudge_press > 0.15 else "#D5E6DF", 1.0),
        border_color=tokens.argb("#6EE7B7", 0.25 + 0.75 * nudge_press), size=21.0, height=58.0, pad_x=26.0,
    )

    sw_label = "Studio Version   " if is_studio else "Live Mix"
    sw_adv, _ = typography.measure_text(sw_label, 21.5, tokens.FONT_SEMIBOLD)
    sw_w = sw_adv + 56.0
    sw_x = card_x + card_w - 48 - sw_w
    sw_rect = surfaces.draw_pill(
        c, sw_x, py, sw_label,
        bg_color=tokens.argb("#134635" if is_studio else "#22322D", 0.98),
        text_color=tokens.argb("#A7F3D0" if is_studio else "#C6D8D0", 1.0),
        border_color=tokens.argb("#34D399" if is_studio else "#FFFFFF", 0.78 if is_studio else 0.16),
        size=21.5, height=58.0, pad_x=28.0,
    )
    if is_studio:
        cinema.draw_checkmark(c, sw_rect[2] - 26.0, py + 29.0, 16.0, tokens.argb("#34D399", 1.0), stroke=3.0)

    c.restore()
    c.restore()

    rgb = surface.to_rgb()
    if 628 <= frame <= 656:
        u = (frame - 628) / 28.0
        gain = math.sin(math.pi * u) * 0.85
        rgb = transitions.emerald_contact_spill(rgb, (round(band_l), round(band_t), round(band_r), round(band_b)), gain, radius=38.0, corner_radius=24.0)
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in r_plus), gain * 0.9, radius=30.0, corner_radius=29.0)
    if 670 <= frame <= 698:
        u = (frame - 670) / 28.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in sw_rect), math.sin(math.pi * u) * 0.85, radius=32.0, corner_radius=29.0)

    return rgb


# ── Beat 4: Foreign Lyrics · fx.Transfer Ink Pronunciation & Free BYOK (11.90s - 14.42s) ──
def _render_beat4_ink_translation(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Preserves V2's deep nocturnal slate studio: 82px Korean Hangul + fx.Transfer ink particles
    into Offline Pronunciation & English AI Translation + 3 fx.rack glass pills (tightened pacing!)."""
    local_t = max(0.0, t - 714 / FPS)
    orbs = [
        (960.0 + 90.0 * math.sin(local_t * 0.7), 410.0, 780.0, "#104E3E", 0.56),
        (1460.0, 780.0, 620.0, "#193052", 0.44),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0D1715", base_bot="#080D0C", orbs=orbs)
    c = surface.canvas

    pre_fade = 1.0 - st.travel(t, 848 / FPS, 868 / FPS) if frame >= 848 else 1.0
    if pre_fade > 0.02:
        c.saveLayerAlpha(None, round(pre_fade * 255))
        surfaces.draw_app_icon(c, 84, 58, 40, shadow=False)
        typography.draw_text(c, "밤의 창가 (Night Window)", 138, 70, 21.0, tokens.argb("#E6F4EE", 0.92), tokens.FONT_KR_BOLD, center_y=True)
        typography.draw_text(c, "Sora Min  ·  Synced Lyrics", 138, 94, 14.5, tokens.argb("#8DA89E", 0.78), tokens.FONT_REGULAR, center_y=True)
        c.restore()

    charge_p = st.travel(t, 846 / FPS, 868 / FPS, power=2.0) if frame >= 846 else 0.0
    bar_rect = (320, 412, 1600, 420)
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(*bar_rect), 4.0, 4.0),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.35 + 0.65 * charge_p)),
    )

    rgb = surface.to_rgb()

    ink = cinema.build_ink_transfers()
    origin = ink["origin"]

    hangul_a = st.arrive(t, 720 / FPS, 734 / FPS)
    rgb = cinema.composite_ink_mask(rgb, ink["m_hangul"], origin, "#F5FFF9", alpha=hangul_a)

    # Ink Transfer 1 (f740 -> f772): Hangul -> emerald Offline Pronunciation
    if frame >= 740:
        p_pron = st.travel(t, 740 / FPS, 772 / FPS, power=1.8)
        if p_pron < 1.0:
            cov = ink["t_pron"].at(p_pron, sigma=1.15, gain=1.35)
            cov = np.clip(cov - ink["m_hangul"] * max(0.0, 1.0 - p_pron * 3.2), 0.0, 1.0)
            rgb = cinema.composite_ink_mask(rgb, cov, origin, "#6EE7B7", alpha=0.96)
        else:
            rgb = cinema.composite_ink_mask(rgb, ink["m_pron"], origin, "#6EE7B7", alpha=0.98)

    # Ink Transfer 2 (f784 -> f816): Pronunciation -> italic English AI Translation
    if frame >= 784:
        p_trans = st.travel(t, 784 / FPS, 816 / FPS, power=1.8)
        if p_trans < 1.0:
            cov = ink["t_trans"].at(p_trans, sigma=1.10, gain=1.30)
            cov = np.clip(cov - ink["m_pron"] * max(0.0, 1.0 - p_trans * 3.2), 0.0, 1.0)
            rgb = cinema.composite_ink_mask(rgb, cov, origin, "#E2F2EC", alpha=0.95)
        else:
            rgb = cinema.composite_ink_mask(rgb, ink["m_trans"], origin, "#E2F2EC", alpha=0.96)

    # Three sculpted glass capability pills rack cleanly into focus (fx.rack)
    pills_spec = [
        (756, "0ms Offline Pronunciation", "#103A2D", "#7AE5BA", "#34D399", "#34D399"),
        (796, "AI Translation", "#143734", "#C8F5E3", "#6EE7B7", "#6EE7B7"),
        (812, "Free BYOK  ·  OpenAI / Gemini / Claude", "#172A42", "#93C5FD", "#60A5FA", "#60A5FA"),
    ]
    patches = [cinema.build_glass_pill_patch(lbl, bg, fg, bd, dot) for _, lbl, bg, fg, bd, dot in pills_spec]
    pad = 44
    real_ws = [p.shape[1] - 2 * pad for p in patches]
    gap = 20
    total_w = sum(real_ws) + gap * (len(real_ws) - 1)
    cur_x = (tokens.WIDTH - total_w) // 2
    pill_cy = 772

    for (onset_f, _, _, _, _, _), patch, rw in zip(pills_spec, patches, real_ws):
        if frame >= onset_f and pre_fade > 0.02:
            rt = min(1.0, (t - onset_f / FPS) / 0.28)
            racked = fx.rack(patch, rt, shift=(0, 22), sigma=6.0, shutter=0.42)
            if pre_fade < 0.99:
                racked = np.rint(racked.astype(np.float32) * pre_fade).astype(np.uint8)
            ph, pw = racked.shape[:2]
            rgb = fx.over(rgb, racked, (cur_x - pad, pill_cy - ph // 2))
        cur_x += rw + gap

    if 770 <= frame <= 792:
        u = (frame - 770) / 22.0
        rgb = transitions.emerald_contact_spill(rgb, (480, 460, 1440, 504), math.sin(math.pi * u) * 0.72, radius=32.0)
    if charge_p > 0.01:
        rgb = transitions.emerald_contact_spill(rgb, bar_rect, 0.4 + 1.5 * charge_p, color_hex="#4ADE80", radius=56.0)

    return cinema.apply_cinema_grain(rgb, frame)


# ── Beat 6: Fullscreen Concert Karaoke Stage (14.88s - 22.20s) ──────────────
def _render_beat6_karaoke_stage(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Preserves V2's zero-caption Apple Music Sing concert stage with optical DOF + fx.spill halation."""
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


# ── Beat 7: Sculptural Brand Finale (22.20s - 25.00s) ───────────────────────
def _render_beat7_finale(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Sculptural 168px official icon + 'Any player. Any app. Never in your way.' + 1.60s static hold."""
    global _SETTLED_FINALE_RGB
    t_land = 1340 / FPS     # 22.333s (Beat 48 — exact final resolving hit of KV - Pool!)
    t_settled = 1404 / FPS  # 23.400s -> 1.60s completely static hold through frame 1500 (25.00s)
    if frame >= 1404 and _SETTLED_FINALE_RGB is not None:
        return _SETTLED_FINALE_RGB
    rgb = cinema.draw_sculptural_finale(surface, t, t_land=t_land, t_settled=t_settled)
    if frame >= 1404:
        _SETTLED_FINALE_RGB = rgb.copy()
    return rgb


# ── Master Scene Router (V3 Beats 1-7 + Real Cinetic v3 fx.py Compositing) ──
def scene(t: float, frame: int) -> np.ndarray:
    """Render exact 1920x1080 uint8 sRGB frame."""
    # Beat 1A: "Any music player." + rhythmic 6-player ecosystem hook (f0..f125)
    if frame < 126:
        return _render_beat1_any_player(_SURF_A, t, frame)

    # Beat 1B -> Beat 2: fx.split parts the player ecosystem hook cleanly to reveal the obsidian Android phone! (f126..f156)
    if frame < 157:
        p = st.travel(t, 126 / FPS, 157 / FPS, power=2.1)
        pa = _render_beat1_any_player(_SURF_A, t, frame)
        pb = _render_beat2_phone_showcase(_SURF_B, t, frame)
        return fx.split(pa, pb, p, axis="x", pivot=0.5, bend=0.28, roll=0.34)

    # Beat 2: Sculptural Obsidian Android Phone (Chat typing -> Maps + Touch-Drag -> Article Scroll + YT Music flip) (f157..f550)
    if frame < 551:
        return _render_beat2_phone_showcase(_SURF_A, t, frame)

    # Transition 2->3: fx.bands horizontal slice from obsidian hardware into bright warm studio paper! (f551..f572)
    if frame < 573:
        p = st.travel(t, 551 / FPS, 573 / FPS, power=2.0)
        pa = _render_beat2_phone_showcase(_SURF_A, t, frame)
        pb = _render_beat3_macro_sync(_SURF_B, t, frame)
        return fx.bands(pa, pb, p, cuts=[250, 540, 820], order=[0.42, 0.0, 0.18, 0.60], lag=0.38, blur=26, direction=-1, axis="x")

    # Beat 3: Bright Studio 2.2x Macro Sync & Dirty-Title Auto-Clean (f573..f712)
    if frame < 713:
        return _render_beat3_macro_sync(_SURF_A, t, frame)

    # Transition 3->4: fx.coarse_cut anchored on lyric baseline into deep slate studio (f713..f729)
    if frame < 730:
        p = (frame - 713) / 17.0
        pa = _render_beat3_macro_sync(_SURF_A, t, frame)
        pb = _render_beat4_ink_translation(_SURF_B, t, frame)
        return fx.coarse_cut(pa, pb, p, cell=44, origin=(960, 420), peak=7 / 17.0)

    # Beat 4: Deep Slate Foreign Lyrics + fx.Transfer Ink Pronunciation & Free BYOK (f730..f864)
    if frame < 865:
        return _render_beat4_ink_translation(_SURF_A, t, frame)

    # Beat 5: The Drop — Micro-cellular fx.Front.from_mask + fx.spill erupting onto Beat 32 Chorus Drop! (f865..f902)
    if frame < 903:
        p = st.travel(t, 865 / FPS, 903 / FPS, power=2.1)
        pa = _render_beat4_ink_translation(_SURF_A, t, frame)
        pb = _render_beat6_karaoke_stage(_SURF_B, t, frame)
        front = cinema.build_stage_eruption_front()
        cover, rim = front.at(p, softness=0.032, width=0.036)
        out = fx.matte(pa, pb, cover)
        return fx.spill(out, rim, tokens.rgb("#4ADE80"), radius=34.0, gain=0.68)

    # Beat 6: Full-Bleed Apple Music Sing Concert Karaoke Stage (f903..f1331)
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
    """Build 129.0 BPM KV - Pool (CC BY 4.0) unbroken build + 0.977 harmonic cut to natural ending + V3 studio foley."""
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
        # Beat 1: Crisp rhythmic player pill snaps on 129 BPM half-beats (Spotify -> Local) + fx.split air whoosh!
        st.Cue(f("taptic_click"), 14, 4.0, 0.0, 0.075, -15.5, "Spotify pill snaps in", pan=-0.28, speed=0.95),
        st.Cue(f("taptic_click"), 42, 4.0, 0.0, 0.075, -15.5, "Apple Music pill snaps in", pan=0.28, speed=1.08),
        st.Cue(f("taptic_click"), 70, 4.0, 0.0, 0.075, -15.0, "Tidal & Local pills lock", pan=0.0, speed=1.18),
        st.Cue(f("air_whoosh"), 140, 220.0, 0.0, 0.48, -11.5, "fx.split reveals obsidian Android phone", pan=-0.12),
        # Beat 2: Android gesture swipes (Chat->Maps f298, Maps->Article f438) + delicate drag glide (f336) + YT Music switch (f478)
        st.Cue(f("taptic_click"), 214, 4.0, 0.0, 0.075, -17.5, "Compact lyric strip advances over Chat", pan=-0.22),
        st.Cue(f("air_whoosh"), 302, 220.0, 0.0, 0.40, -14.5, "Android gesture swipe to Maps", pan=-0.28, speed=1.30),
        st.Cue(f("taptic_click"), 366, 4.0, 0.0, 0.075, -14.0, "Slim lyric bar docks below Maps banner", pan=-0.25, speed=0.92),
        st.Cue(f("air_whoosh"), 442, 220.0, 0.0, 0.40, -14.5, "Android gesture swipe to Article", pan=-0.28, speed=1.35),
        st.Cue(f("taptic_click"), 478, 4.0, 0.0, 0.075, -14.0, "Live player switch to YouTube Music", pan=-0.22, speed=1.22),
        # Beat 3: Crisp fx.bands dark->light slice (f561), title auto-clean (f602), +0.2s sync lock (f628), Studio Version ✓ (f670)
        st.Cue(f("band_slice"), 561, 110.0, 0.0, 0.30, -10.5, "fx.bands slice into bright studio macro", pan=0.0),
        st.Cue(f("taptic_click"), 602, 4.0, 0.0, 0.075, -14.0, "Dirty title auto-cleaned", pan=-0.10),
        st.Cue(f("sync_lock"), 628, 5.0, 0.0, 0.36, -10.0, "+0.2s timing lock clicks dead-on-beat", pan=-0.15),
        st.Cue(f("taptic_click"), 670, 4.0, 0.0, 0.075, -11.5, "Lyric Switcher snaps to Studio Version", pan=0.28, speed=1.15),
        # Beat 4: fx.coarse_cut snap into slate (f720) + organic ink shimmers on fx.Transfer (f754, f798)
        st.Cue(f("band_slice"), 720, 110.0, 0.0, 0.28, -12.0, "fx.coarse_cut into dark slate studio", pan=0.0, speed=0.90),
        st.Cue(f("ink_shimmer"), 754, 180.0, 0.0, 0.60, -11.5, "fx.Transfer offline pronunciation bloom", pan=-0.12),
        st.Cue(f("ink_shimmer"), 798, 180.0, 0.0, 0.60, -12.0, "fx.Transfer AI translation & BYOK bloom", pan=0.12, speed=1.12),
        # Beat 5: Deep sub-bass bloom + glass swell on cellular fx.Front eruption onto Beat 32 Drop (f893)!
        st.Cue(f("stage_bloom"), 893, 420.0, 0.0, 0.88, -8.5, "Cellular fx.Front stage eruption onto chorus drop", pan=0.0),
        # Beat 7: Vertical fx.bands parting (f1340) + sculptural glass resolve chord on Beat 48 final hit!
        st.Cue(f("band_slice"), 1340, 110.0, 0.0, 0.30, -11.0, "fx.bands vertical parting into studio finale", pan=0.0, speed=0.95),
        st.Cue(f("finale_resolve"), 1344, 12.0, 0.0, 0.92, -12.5, "Sculptural brand lockup resolve chord", pan=0.0),
    ]

    ducks = [
        (561, 0.06, 0.16, 2.4),
        (628, 0.06, 0.18, 2.8),
        (754, 0.08, 0.20, 2.4),
        (893, 0.12, 0.14, 2.2),
    ]
    return bed, cues, ducks


def save_hero_stills(out_dir: Path) -> list[Path]:
    """Render and save all 7 crisp 1080p V3 hero keyframe PNGs."""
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
    indices = [round(18 + i * (total - 38) / (n - 1)) for i in range(n)]
    tw, th = 480, 270
    pad = 12
    header_h = 54
    sheet_w = cols * tw + (cols + 1) * pad
    sheet_h = header_h + rows * th + (rows + 1) * pad
    sheet = np.full((sheet_h, sheet_w, 3), 18, dtype=np.uint8)

    cv2.putText(
        sheet,
        "Floating Lyrics - Master Launch Film V3 (01-launch) | 1920x1080 @ 60fps | 25.0s",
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
    parser = argparse.ArgumentParser(description="Build Floating Lyrics 01-launch Master Film V3")
    parser.add_argument("--stills-only", action="store_true", help="Only render the 7 hero keyframe PNGs")
    parser.add_argument("--audio-only", action="store_true", help="Reuse existing picture-<revision>.mp4 and mix audio + stills + contact sheet")
    parser.add_argument("--revision", default="v3", help="Build revision tag")
    args = parser.parse_args()

    out_dir = FILM_DIR / "out"
    work_dir = FILM_DIR / "work"
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    if args.stills_only:
        save_hero_stills(out_dir)
        return

    cuts = [126, 157, 293, 433, 551, 573, 713, 720, 730, 865, 903, 1332, 1358]

    pic_mp4 = work_dir / f"picture-{args.revision}.mp4"
    if not args.audio_only:
        if pic_mp4.exists():
            pic_mp4.unlink()
        print(f"Rendering V3 cinema master picture ({TOTAL_FRAMES} frames @ 1920x1080 60fps Rec.709)...")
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
    print("Mixing 129 BPM score (KV - Pool) + V3 studio procedural foley (-14.5 LUFS)...")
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
    print(f"V3 Master Launch Film complete: {final_mp4}")


if __name__ == "__main__":
    main()
