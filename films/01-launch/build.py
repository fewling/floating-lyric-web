"""Floating Lyrics — Master Launch Film (01-launch)
1920x1080 @ 60fps progressive Rec.709 H.264 MP4 + 48kHz stereo AAC.

Usage:
    # Fast visual check of the 5 hero keyframes (1080p PNGs):
    python films/01-launch/build.py --stills-only

    # Fast rough cut for tempo.py pacing review:
    python films/01-launch/build.py --rough

    # Full 1080p60 master render + audio mix + contact sheet + hero stills:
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

from shared import surfaces, tokens, transitions, typography  # noqa: E402

if str(tokens.CINETIC_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(tokens.CINETIC_SCRIPTS_DIR))

import stage as st  # noqa: E402

# ── Master Timeline Constants (110.0 BPM, 44 beats = 24.00s + 2.00s decay) ───
SECONDS = 26.0
FPS = tokens.FPS
TOTAL_FRAMES = round(SECONDS * FPS)  # 1560

AUDIO_DL = FILM_DIR / "audio" / "downloads"
MUSIC_PATH = AUDIO_DL / "liqwyd-so-good.mp3"
SFX_DIR = AUDIO_DL / "kenney-interface-sounds" / "Audio"

# Hero stills (exact frames for visual inspection & delivery)
HERO_STILLS = [
    ("01-hook", 78),                        # 1.30s: Synced lyrics floating over playing music app
    ("02-overlay-sync", 438),               # 7.30s: Timing nudge locked (+0.4s) + Lyric Switcher Studio selected
    ("03-translation-pronunciation", 768),  # 12.80s: Korean + Offline Pronunciation + AI Translation + Free BYOK
    ("04-karaoke-stage", 1095),             # 18.25s: Fullscreen Lyric Stage & 60fps Pro Karaoke sweep
    ("05-end-mark", 1510),                  # 25.17s: Clean optical-centered brand lockup hold
]

# Fullscreen Lyric Stage Pro Karaoke word-level timeline (stage_t starts at 0.0 at t=15.27s)
KARAOKE_LINES = [
    {
        "start": 0.00,
        "words": [
            ("The", 0.05, 0.30),
            ("city", 0.32, 0.72),
            ("settles", 0.74, 1.24),
            ("into", 1.26, 1.62),
            ("blue", 1.64, 2.08),
        ],
    },
    {
        "start": 2.18,
        "words": [
            ("A", 2.22, 2.40),
            ("little", 2.42, 2.78),
            ("light", 2.80, 3.16),
            ("comes", 3.18, 3.52),
            ("drifting", 3.54, 3.96),
            ("through", 3.98, 4.30),
        ],
    },
    {
        "start": 4.36,
        "words": [
            ("We", 4.40, 4.62),
            ("take", 4.64, 4.94),
            ("the", 4.96, 5.14),
            ("long", 5.16, 5.54),
            ("way", 5.56, 5.84),
            ("home", 5.86, 6.18),
            ("tonight", 6.20, 6.50),
        ],
    },
    {
        "start": 6.55,
        "words": [
            ("And", 6.58, 6.76),
            ("keep", 6.78, 7.06),
            ("the", 7.08, 7.24),
            ("quiet", 7.26, 7.64),
            ("in", 7.66, 7.82),
            ("our", 7.84, 8.02),
            ("sight", 8.04, 8.38),
        ],
    },
]

# Reusable Skia raster surfaces (one main + one secondary for composite transitions)
_SURF_A = surfaces.make_surface()
_SURF_B = surfaces.make_surface()


def _render_act1_overlay_sync(surface: surfaces.DirectSurface, t: float, frame: int) -> tuple[np.ndarray, dict]:
    """Act 1 (0.00s - 8.73s): Hook in action -> App switching -> Timing nudge & version switcher."""
    canvas = surface.canvas

    # Smooth subtle stage tint change across app contexts (matching floating-lyric-web)
    if t < 2.35:
        tint = tokens.STAGE_SAGE
    elif t < 3.75:
        tint = tokens.STAGE_WARM
    else:
        tint = tokens.STAGE_MIST

    surfaces.draw_paper_backdrop(surface, stage_tint=tint, stage_rect=(96, 178, 1728, 840))

    # Camera focus push into the floating overlay starting at t=5.05s (f303)
    focus_p = st.travel(t, 5.05, 5.68, power=2.2)

    # Phone placement (shifts left & rotates slightly as overlay enlarges at t=5.05s)
    phone_w, phone_h = 376.0, 742.0
    phone_x = st.mix(472.0, 170.0, focus_p)
    phone_y = st.mix(234.0, 250.0, focus_p)
    phone_rot = st.mix(-5.5, -10.5, focus_p)

    # App switching inside the Android handset (Music -> Journal at 2.35s/f141 -> Discover at 3.75s/f225)
    if t < 2.35:
        app_from, app_to, app_slide = 0, 0, 0.0
    elif t < 2.78:
        app_from, app_to, app_slide = 0, 1, st.travel(t, 2.35, 2.78, power=2.2)
    elif t < 3.75:
        app_from, app_to, app_slide = 1, 1, 0.0
    elif t < 4.18:
        app_from, app_to, app_slide = 1, 2, st.travel(t, 3.75, 4.18, power=2.2)
    else:
        app_from, app_to, app_slide = 2, 2, 0.0

    play_prog = 0.20 + t * 0.025

    canvas.save()
    canvas.translate(phone_x + phone_w / 2.0, phone_y + phone_h / 2.0)
    canvas.rotate(phone_rot)
    canvas.translate(-phone_w / 2.0, -phone_h / 2.0)
    surfaces.draw_android_phone(
        canvas,
        0.0,
        0.0,
        phone_w,
        phone_h,
        app_from=app_from,
        app_to=app_to,
        app_slide_p=app_slide,
        play_progress=play_prog,
        t=t,
    )
    canvas.restore()

    # Context indicator caption on left of stage (visible during Act 1A/1B, fades on focus push)
    if focus_p < 0.85:
        note_alpha = (1.0 - focus_p) * st.arrive(t, 0.30, 0.65)
        ctx_labels = ["Music Player", "Reading Journal", "Discover Feed"]
        cur_ctx = 0 if t < 2.55 else (1 if t < 3.95 else 2)
        typography.draw_text(
            canvas,
            "UNDERNEATH",
            154,
            344,
            13.0,
            tokens.argb(tokens.MUTED, 0.85 * note_alpha),
            tokens.FONT_SEMIBOLD,
            tracking=0.10,
        )
        typography.draw_text(
            canvas,
            ctx_labels[cur_ctx],
            154,
            378,
            24.0,
            tokens.argb(tokens.INK, 0.92 * note_alpha),
            tokens.FONT_SEMIBOLD,
        )
        # Subtle context dots
        for i in range(3):
            dx = 154 + i * 20
            col = tokens.BRAND_GREEN if i == cur_ctx else "#A7B5AE"
            canvas.drawCircle(dx + 4, 404, 4.5 if i == cur_ctx else 3.5, sk.Paint(AntiAlias=True, Color=tokens.argb(col, note_alpha)))

    # Floating Lyrics Overlay Window: glides in at 0.16s, repositions slightly (proving draggable float) at 1.05s,
    # then expands & centers at 5.05s for timing nudge + lyric version switcher.
    dock_p = st.arrive(t, 0.16, 0.54)
    drag_p = st.travel(t, 1.05, 1.55, power=2.0) if t < 5.05 else 1.0
    ov_w = st.mix(648.0, 960.0, focus_p)
    ov_h = st.mix(316.0, 404.0, focus_p)
    base_x = 852.0 - 44.0 * drag_p + 70.0 * (1.0 - dock_p)
    base_y = 446.0 - 38.0 * drag_p + 28.0 * (1.0 - dock_p)
    ov_x = st.mix(base_x, (tokens.WIDTH - ov_w) / 2.0, focus_p)
    ov_y = st.mix(base_y, 390.0, focus_p)

    # Synced lyric progression for "Small Hours"
    small_hours = [
        "The city settles into blue",
        "A little light comes drifting through",
        "We take the long way home tonight",
        "And keep the quiet in our sight",
        "The pages turn, the music stays",
        "A silver thread through busy days",
    ]
    if t < 1.55:
        idx, slide_dy = 0, 0.0
    elif t < 3.10:
        idx = 1
        slide_dy = 26.0 * (1.0 - st.arrive(t, 1.55, 1.85))
    elif frame < 362:
        # Slightly lagging before timing nudge at frame 362 (6.03s)
        idx = 2
        slide_dy = 26.0 * (1.0 - st.arrive(t, 3.10, 3.40))
    elif frame < 431:
        # Snapped cleanly forward into sync at f362!
        idx = 3
        slide_dy = 24.0 * (1.0 - st.arrive(t, 362 / FPS, 362 / FPS + 0.24))
    else:
        # Lyric version switcher commits Studio Version at f431 (7.18s) -> advances cleanly!
        idx = 4
        slide_dy = 24.0 * (1.0 - st.arrive(t, 431 / FPS, 431 / FPS + 0.24))

    # Timing nudge & version switcher states (latched cleanly on integer frames)
    timing_bar_p = st.arrive(t, 5.20, 5.55)
    is_locked = (t < 5.15) or (frame >= 362)
    timing_offset_str = "+0.4s" if frame >= 362 else "-0.4s lag"
    sync_status = "Synced" if is_locked else "Behind"
    nudge_press = max(0.0, 1.0 - abs(t - 362 / FPS) / 0.22) if 353 <= frame <= 382 else 0.0

    if frame >= 431:
        version_pill = "Version: Studio"
        version_hi = max(0.30, 1.0 - max(0.0, t - 431 / FPS) / 0.65)
    elif frame >= 315:
        version_pill = "Version: Live Mix"
        version_hi = 0.0
    else:
        version_pill = ""
        version_hi = 0.0

    rects = surfaces.draw_floating_overlay(
        canvas,
        ov_x,
        ov_y,
        ov_w,
        ov_h,
        track_label="Small Hours · Floating Lyrics",
        prev_line=small_hours[idx - 1] if idx > 0 else "Small Hours  ·  Intro",
        active_line=small_hours[idx],
        next_line=small_hours[idx + 1] if idx + 1 < len(small_hours) else "",
        line_slide_dy=slide_dy,
        timing_bar_p=timing_bar_p,
        timing_offset_str=timing_offset_str,
        sync_status=sync_status,
        sync_is_locked=is_locked,
        nudge_press=nudge_press,
        version_pill=version_pill,
        version_highlight=version_hi,
        progress=play_prog,
        alpha=dock_p,
    )

    # Tactile Lyric Switcher dropdown card anchored cleanly BELOW Version pill (zero lyric occlusion!)
    if 403 <= frame <= 486 and "version_pill" in rects:
        vp_l, vp_t, vp_r, vp_b = rects["version_pill"]
        pop_in = st.arrive(t, 403 / FPS, 415 / FPS)
        pop_out = 1.0 - st.travel(t, 470 / FPS, 486 / FPS)
        pop_a = pop_in * pop_out
        if pop_a > 0.02:
            pw, ph = 296.0, 114.0
            px = vp_l
            py = vp_b + 16.0 - 12.0 * (1.0 - pop_in)
            pr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(px, py, pw, ph), 18.0, 18.0)
            # Soft shadow under floating menu
            canvas.drawRRect(
                sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(px - 4, py + 10, pw + 8, ph + 6), 20.0, 20.0),
                sk.Paint(AntiAlias=True, Color=tokens.argb("#0E1916", 0.16 * pop_a)),
            )
            canvas.drawRRect(pr, sk.Paint(AntiAlias=True, Color=tokens.argb("#15221E", 0.97 * pop_a)))
            canvas.drawRRect(
                pr,
                sk.Paint(AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=1.5, Color=tokens.argb("#34D399", 0.42 * pop_a)),
            )
            sel_studio = frame >= 431
            # Option 1: Live Mix
            if not sel_studio:
                canvas.drawRRect(
                    sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(px + 10, py + 12, pw - 20, 40), 10, 10),
                    sk.Paint(AntiAlias=True, Color=tokens.argb("#263934", 0.9 * pop_a)),
                )
            typography.draw_text(canvas, "Live Mix  ·  1:12", px + 24, py + 32, 15.5, tokens.argb("#D0DED7" if not sel_studio else "#8FA39A", pop_a), tokens.FONT_SEMIBOLD, center_y=True)
            # Option 2: Studio Version
            if sel_studio:
                canvas.drawRRect(
                    sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(px + 10, py + 60, pw - 20, 42), 10, 10),
                    sk.Paint(AntiAlias=True, Color=tokens.argb("#174636", 0.95 * pop_a)),
                )
                canvas.drawCircle(px + pw - 26, py + 81, 4.5, sk.Paint(AntiAlias=True, Color=tokens.argb("#34D399", pop_a)))
            typography.draw_text(canvas, "Studio Version  ·  1:08", px + 24, py + 81, 15.5, tokens.argb("#A7F3D0" if sel_studio else "#B6C4BC", pop_a), tokens.FONT_SEMIBOLD, center_y=True)

    # Editorial Headlines (one place to read: top paper margin Y=106)
    typography.draw_editorial_headline(canvas, "Synced lyrics.", "Over any app.", t, 0.25, 2.30, y_center=106.0, size=62.0)
    typography.draw_editorial_headline(canvas, "Stay in the song.", "Keep your flow.", t, 2.38, 5.02, y_center=106.0, size=62.0)
    typography.draw_editorial_headline(canvas, "Nudge timing.", "Switch versions fast.", t, 5.12, 8.68, y_center=106.0, size=62.0)

    rgb = surfaces.surface_to_rgb(surface)

    # Contact light spill when timing nudge snaps at f362 or version switches at f431
    if 362 <= frame <= 386 and "active_band" in rects:
        u = (frame - 362) / 24.0
        gain = math.sin(math.pi * min(1.0, u)) * (1.0 - 0.5 * u)
        l, tp, r, b = [round(v) for v in rects["active_band"]]
        rgb = transitions.emerald_contact_spill(rgb, (l, tp, r, b), gain, radius=36.0)
    if 431 <= frame <= 456 and "version_pill" in rects:
        u = (frame - 431) / 25.0
        gain = math.sin(math.pi * min(1.0, u))
        l, tp, r, b = [round(v) for v in rects["version_pill"]]
        rgb = transitions.emerald_contact_spill(rgb, (l, tp, r, b), gain * 0.95, radius=28.0)

    return rgb, rects


def _render_act2_language_byok(surface: surfaces.DirectSurface, t: float, frame: int) -> tuple[np.ndarray, dict]:
    """Act 2 (8.73s - 14.55s): Korean lyrics -> Offline Pronunciation -> AI Translation & Free BYOK -> Stage handoff."""
    canvas = surface.canvas
    surfaces.draw_paper_backdrop(surface, stage_tint=tokens.STAGE_SAGE, stage_rect=(96, 178, 1728, 840))

    # Between 13.70s and 14.55s (musical breath!), switch card back to Small Hours and highlight Lyric Stage button
    in_handoff = frame >= 826  # 13.767s

    ov_w, ov_h = 1040.0, 524.0
    ov_x = (tokens.WIDTH - ov_w) / 2.0
    ov_y = 326.0

    if not in_handoff:
        # Original Korean track: 밤의 창가 (Night Window) — Sora Min
        kr_lines = [
            (
                "창문 너머 달빛이 내려와",
                "chang-mun neo-meo dal-bi-chi nae-ryeo-wa",
                "Moonlight drifts softly past the windowpane",
            ),
            (
                "밤하늘 아래 불빛이 번져",
                "bam-ha-neul a-rae bul-bi-chi beon-jyeo",
                "Beneath the night sky, city lights bloom",
            ),
            (
                "조용한 바람이 창을 두드려",
                "jo-yong-han ba-ra-mi chang-eul du-deu-ryeo",
                "A quiet breeze taps against the glass",
            ),
            (
                "이 노래가 머무는 작은 시간",
                "i no-rae-ga meo-mu-neun ja-geun si-gan",
                "A small hour where this melody stays",
            ),
        ]

        # Live Korean progression: line 0 -> line 1 at f633 (10.55s, proving live offline pronunciation)
        # -> line 2 at f753 (12.55s, proving paired pronunciation + AI translation + Free BYOK)
        if frame < 633:
            idx = 0
            slide_dy = 0.0
        elif frame < 753:
            idx = 1
            slide_dy = 30.0 * (1.0 - st.arrive(t, 633 / FPS, 633 / FPS + 0.28))
        else:
            idx = 2
            slide_dy = 30.0 * (1.0 - st.arrive(t, 753 / FPS, 753 / FPS + 0.28))

        pron_p = st.arrive(t, 582 / FPS, 582 / FPS + 0.28)  # activates at 9.70s (f582)
        trans_p = st.arrive(t, 687 / FPS, 687 / FPS + 0.30)  # activates at 11.45s (f687)
        byok_p = st.arrive(t, 706 / FPS, 706 / FPS + 0.32)

        rects = surfaces.draw_floating_overlay(
            canvas,
            ov_x,
            ov_y,
            ov_w,
            ov_h,
            track_label="밤의 창가 (Night Window) · Sora Min",
            prev_line=kr_lines[idx - 1][0] if idx > 0 else "밤의 창가  ·  Intro",
            active_line=kr_lines[idx][0],
            next_line=kr_lines[idx + 1][0],
            line_slide_dy=slide_dy,
            is_korean=True,
            pronunciation=kr_lines[idx][1],
            pron_p=pron_p,
            translation=kr_lines[idx][2],
            trans_p=trans_p,
            next_pron=kr_lines[idx + 1][1],
            next_trans=kr_lines[idx + 1][2],
            byok_p=byok_p,
            progress=0.42 + (t - 8.73) * 0.04,
            alpha=1.0,
        )

        # Clean feature callout ribbon below overlay card
        ribbon_y = ov_y + ov_h + 44.0
        if pron_p > 0.15 and trans_p < 0.25:
            typography.draw_text(
                canvas,
                "100% on-device  ·  Korean Romanization  ·  Japanese Kana  ·  Mandarin Pinyin",
                tokens.WIDTH / 2.0,
                ribbon_y,
                19.0,
                tokens.argb(tokens.BRAND_GREEN, 0.92 * pron_p),
                tokens.FONT_SEMIBOLD,
                align=0.5,
                center_y=True,
            )
        elif trans_p >= 0.25:
            typography.draw_text(
                canvas,
                "Built-in AI translation  ·  or connect your own API key free (stored in Android Keystore)",
                tokens.WIDTH / 2.0,
                ribbon_y,
                19.0,
                tokens.argb(tokens.MUTED, 0.95 * trans_p),
                tokens.FONT_SEMIBOLD,
                align=0.5,
                center_y=True,
            )

        typography.draw_editorial_headline(canvas, "Read every word.", "Offline pronunciation.", t, 8.95, 11.40, y_center=106.0, size=62.0)
        typography.draw_editorial_headline(canvas, "AI translation.", "Or bring your own key.", t, 11.48, 13.72, y_center=106.0, size=62.0)

        rgb = surfaces.surface_to_rgb(surface)

        # Subtle emerald contact spill on pronunciation toggle (f582), translation toggle (f687), and BYOK pill (f706)
        if 582 <= frame <= 606 and "pron_pill" in rects:
            u = (frame - 582) / 24.0
            l, tp, r, b = [round(v) for v in rects["pron_pill"]]
            rgb = transitions.emerald_contact_spill(rgb, (l, tp, r, b), math.sin(math.pi * u) * 0.85, radius=28.0)
        if 687 <= frame <= 710 and "trans_pill" in rects:
            u = (frame - 687) / 23.0
            l, tp, r, b = [round(v) for v in rects["trans_pill"]]
            rgb = transitions.emerald_contact_spill(rgb, (l, tp, r, b), math.sin(math.pi * u) * 0.85, radius=28.0)
        if 708 <= frame <= 732 and "byok_pill" in rects:
            u = (frame - 708) / 24.0
            l, tp, r, b = [round(v) for v in rects["byok_pill"]]
            rgb = transitions.emerald_contact_spill(rgb, (l, tp, r, b), math.sin(math.pi * u) * 0.75, color_hex="#60A5FA", radius=26.0)
        return rgb, rects

    else:
        # Musical breath (13.77s - 14.55s): return to Small Hours, pulse Lyric Stage button before expanding
        pulse_p = st.arrive(t, 848 / FPS, 872 / FPS)
        rects = surfaces.draw_floating_overlay(
            canvas,
            ov_x,
            ov_y,
            ov_w,
            ov_h,
            track_label="Small Hours · Floating Lyrics",
            prev_line="Small Hours  ·  Intro",
            active_line="The city settles into blue",
            next_line="A little light comes drifting through",
            stage_btn_highlight=0.35 + 0.65 * pulse_p,
            progress=0.22,
            alpha=1.0,
        )
        typography.draw_editorial_headline(canvas, "Ready for the stage.", "", t, 13.80, 14.70, y_center=106.0, size=62.0)
        rgb = surfaces.surface_to_rgb(surface)
        if 854 <= frame <= 878 and "stage_btn" in rects:
            u = (frame - 854) / 24.0
            l, tp, r, b = [round(v) for v in rects["stage_btn"]]
            rgb = transitions.emerald_contact_spill(rgb, (l, tp, r, b), math.sin(math.pi * u), radius=34.0)
        return rgb, rects


# Fast uint8 1-LSB dither masks to prevent 8-bit gradient banding on dark stage (~1ms via cv2.add/subtract).
_RNG = np.random.default_rng(42)
_DITHER_RAW = _RNG.integers(0, 3, size=(tokens.HEIGHT, tokens.WIDTH, 1), dtype=np.uint8)
_DITHER_UP = np.broadcast_to((_DITHER_RAW == 2).astype(np.uint8), (tokens.HEIGHT, tokens.WIDTH, 3)).copy()
_DITHER_DN = np.broadcast_to((_DITHER_RAW == 0).astype(np.uint8), (tokens.HEIGHT, tokens.WIDTH, 3)).copy()
_SETTLED_LOCKUP_RGB: np.ndarray | None = None


def _render_act3_karaoke_stage(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Act 3 (15.27s - 23.70s): Fullscreen Lyric Stage & Pro Karaoke Mode word-level sweep."""
    canvas = surface.canvas
    stage_t = max(0.0, t - 916 / FPS)
    surfaces.draw_lyric_stage(
        surface,
        t,
        stage_t,
        lines=KARAOKE_LINES,
        track_title="Small Hours",
        artist="Floating Lyrics · Studio",
        stage_duration=8.5,
    )
    # Crisp headline in upper focal space during first phrase, then let Karaoke sweep own the stage
    typography.draw_editorial_headline(
        canvas,
        "Fullscreen Lyric Stage.",
        "Word-by-word karaoke.",
        t,
        15.48,
        19.45,
        y_center=152.0,
        size=48.0,
        dark_ground=True,
    )
    rgb = surfaces.surface_to_rgb(surface)
    return cv2.subtract(cv2.add(rgb, _DITHER_UP), _DITHER_DN)


def _render_act4_brand_lockup(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    """Act 4 (23.70s - 26.00s): Clean optical-centered Floating Lyrics mark & 1.60s stationary hold."""
    global _SETTLED_LOCKUP_RGB
    if frame >= 1464 and _SETTLED_LOCKUP_RGB is not None:
        return _SETTLED_LOCKUP_RGB
    # Settle finishes completely at frame 1464 (24.40s) -> 100% static hold through frame 1560 (26.00s)
    p_settle = 1.0 if frame >= 1464 else st.arrive(t, 1420 / FPS, 1464 / FPS)
    surfaces.draw_brand_lockup(surface, p_settle)
    rgb = surfaces.surface_to_rgb(surface)
    if frame >= 1464:
        _SETTLED_LOCKUP_RGB = rgb.copy()
    return rgb


def scene(t: float, frame: int) -> np.ndarray:
    """Master frame renderer: returns (1080, 1920, 3) uint8 sRGB."""
    # Transition 1: Act 1 -> Act 2 via Cinetic fx.bands (frames 518..544, 8.63s..9.07s)
    if frame < 518:
        rgb, _ = _render_act1_overlay_sync(_SURF_A, t, frame)
        return rgb
    if frame < 544:
        p = st.travel(t, 518 / FPS, 544 / FPS, power=2.0)
        plate_a, _ = _render_act1_overlay_sync(_SURF_A, t, frame)
        plate_b, _ = _render_act2_language_byok(_SURF_B, t, frame)
        return transitions.bands_transition(plate_a, plate_b, p)

    # Act 2 body (frames 544..872)
    if frame < 873:
        rgb, _ = _render_act2_language_byok(_SURF_A, t, frame)
        return rgb

    # Transition 2: Floating card blooms into Fullscreen Lyric Stage right on the chorus drop! (frames 873..916)
    if frame < 916:
        p = st.travel(t, 873 / FPS, 916 / FPS, power=2.2)
        plate_a, _ = _render_act2_language_byok(_SURF_A, t, frame)
        plate_b = _render_act3_karaoke_stage(_SURF_B, t, frame)
        return transitions.stage_bloom_transition(plate_a, plate_b, p, cx=960.0, cy=588.0, rx=460.0, ry=210.0)

    # Act 3 body: Fullscreen Lyric Stage & Pro Karaoke Mode (frames 916..1407)
    if frame < 1407:
        return _render_act3_karaoke_stage(_SURF_A, t, frame)

    # Transition 3: Dark stage contracts cleanly into the optical-centered app icon lockup (frames 1407..1444)
    if frame < 1444:
        p = st.travel(t, 1407 / FPS, 1444 / FPS, power=2.1)
        plate_a = _render_act3_karaoke_stage(_SURF_A, t, frame)
        plate_b = _render_act4_brand_lockup(_SURF_B, t, frame)
        return transitions.stage_bloom_transition(plate_a, plate_b, p, cx=960.0, cy=412.0, rx=60.0, ry=60.0, invert=True)

    # Act 4 body: Brand lockup settle + 1.60s stationary clean hold (frames 1444..1560)
    return _render_act4_brand_lockup(_SURF_A, t, frame)


def build_audio_plan():
    """Return (music_bed_array, cues, ducks) aligned to 110.0 BPM So Good & visual actions."""
    # Seamless two-segment music_cut at 110.0 BPM:
    # Beat 40 (21.826s) -> Beat 76 (41.463s, 36 beats = 19.636s = frame 1178)
    # Cut to Beat 224 (122.190s) -> Beat 232 (126.553s, final chord at 24.000s = frame 1440) + 2.0s natural decay!
    bed = st.music_cut(
        str(MUSIC_PATH),
        [
            (0, 21.826),
            (1178, 122.190),
        ],
        seconds=SECONDS,
        fps=FPS,
        overlap=0.032,
    )

    def sfx(name: str) -> str:
        return str(SFX_DIR / name)

    cues = [
        # Act 1: Floating overlay docks over player (right side -> slight right pan)
        st.Cue(sfx("drop_003.ogg"), 14, 0.5, 0.0, 0.18, -14.0, "Overlay docks over music player", pan=0.22),
        # Lyric line advance
        st.Cue(sfx("tick_001.ogg"), 93, 0.6, 0.0, 0.045, -18.0, "Lyric line advances", pan=0.18),
        # Underlying app switches (Music -> Journal at f141, Journal -> Discover at f225) — stereo left where phone sits
        st.Cue(sfx("scroll_003.ogg"), 141, 1.0, 0.0, 0.24, -15.0, "Switch to Journal app", pan=-0.28, speed=1.35),
        st.Cue(sfx("scroll_003.ogg"), 225, 1.0, 0.0, 0.24, -15.0, "Switch to Discover app", pan=-0.28, speed=1.45),
        # Timing nudge +0.4s snap + lock confirmation (f362)
        st.Cue(sfx("click_002.ogg"), 362, 0.1, 0.0, 0.012, -10.5, "Tap timing nudge +0.4s", pan=-0.05),
        st.Cue(sfx("confirmation_002.ogg"), 364, 0.2, 0.0, 0.42, -13.0, "Sync lock confirmation", pan=0.0),
        # Lyric version switcher open (f403) + Studio Version select (f431)
        st.Cue(sfx("tick_001.ogg"), 403, 0.6, 0.0, 0.045, -16.0, "Open Lyric Switcher", pan=0.12),
        st.Cue(sfx("switch_004.ogg"), 431, 107.4, 0.0, 0.34, -12.5, "Switch lyric version to Studio", pan=0.16),
        # Band wipe into Korean track
        st.Cue(sfx("maximize_006.ogg"), 526, 64.1, 0.0, 0.34, -13.5, "Transition to Korean lyrics", pan=0.0),
        # Instant Offline Pronunciation toggle (f582) + live Korean line advance (f633)
        st.Cue(sfx("glass_001.ogg"), 582, 0.1, 0.0, 0.26, -12.0, "Enable Offline Pronunciation", pan=-0.16),
        st.Cue(sfx("tick_001.ogg"), 633, 0.6, 0.0, 0.045, -18.5, "Live Korean line with pronunciation", pan=0.0),
        # AI Translation + Free BYOK toggle (f687) + next translated line (f753)
        st.Cue(sfx("pluck_001.ogg"), 687, 1.8, 0.0, 0.10, -11.5, "Enable AI Translation & BYOK", pan=0.08),
        st.Cue(sfx("tick_001.ogg"), 753, 0.6, 0.0, 0.045, -18.5, "Next translated Korean line", pan=0.0),
        # Tap Lyric Stage during musical breath
        st.Cue(sfx("click_004.ogg"), 866, 0.3, 0.0, 0.022, -11.0, "Tap Lyric Stage button", pan=0.30),
        # Bloom swell into Fullscreen Lyric Stage on chorus drop (f916)
        st.Cue(sfx("maximize_008.ogg"), 916, 154.2, 0.0, 0.22, -11.0, "Bloom into Fullscreen Lyric Stage", pan=0.0),
        st.Cue(sfx("glass_004.ogg"), 918, 0.0, 0.0, 0.48, -15.5, "Karaoke Mode shimmer", pan=0.0),
        # Brand lockup gentle resolve on final chord (f1440)
        st.Cue(sfx("confirmation_002.ogg"), 1440, 0.2, 0.0, 0.48, -14.5, "Brand lockup settles", pan=0.0, speed=0.92),
    ]

    # Gentle surgical ducks so key UI contacts cut cleanly through the score
    ducks = [
        (362, 0.08, 0.18, 2.8),
        (431, 0.07, 0.16, 2.2),
        (582, 0.08, 0.20, 2.5),
        (687, 0.08, 0.20, 2.5),
        (866, 0.10, 0.22, 3.0),
    ]
    return bed, cues, ducks


def save_hero_stills(out_dir: Path) -> list[Path]:
    """Render and save the 5 crisp 1080p hero keyframe PNGs."""
    stills_dir = out_dir / "stills"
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
    # Sample evenly from first active beat (frame 24) to end hold (frame total-20)
    indices = [round(24 + i * (total - 44) / (n - 1)) for i in range(n)]
    tw, th = 480, 270
    pad = 12
    header_h = 54
    sheet_w = cols * tw + (cols + 1) * pad
    sheet_h = header_h + rows * th + (rows + 1) * pad
    sheet = np.full((sheet_h, sheet_w, 3), 24, dtype=np.uint8)

    cv2.putText(
        sheet,
        "Floating Lyrics - Master Launch Film (01-launch) | 1920x1080 @ 60fps | 26.0s",
        (pad + 4, 36),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.82,
        (235, 244, 240),
        2,
        cv2.LINE_AA,
    )

    for idx, fno in enumerate(indices):
        cap.set(cv2.CAP_PROP_POS_FRAMES, fno)
        ok, bgr = cap.read()
        if not ok:
            continue
        thumb = cv2.resize(bgr, (tw, th), interpolation=cv2.INTER_AREA)
        # Timestamp badge in bottom-right corner of tile
        label = f"f{fno:04d} | {fno/FPS:05.2f}s"
        cv2.rectangle(thumb, (tw - 146, th - 28), (tw - 6, th - 6), (18, 26, 24), -1)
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
    parser = argparse.ArgumentParser(description="Build Floating Lyrics 01-launch Master Film")
    parser.add_argument("--stills-only", action="store_true", help="Only render the 5 hero keyframe PNGs")
    parser.add_argument("--rough", action="store_true", help="Render fast 1-sample rough cut for tempo.py")
    parser.add_argument("--revision", default="v1", help="Cache revision tag")
    args = parser.parse_args()

    out_dir = FILM_DIR / "out"
    work_dir = FILM_DIR / "work"
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    if args.stills_only:
        save_hero_stills(out_dir)
        return

    cuts = [518, 826, 873, 916, 1407]

    if args.rough:
        rough_mp4 = work_dir / "rough-cut.mp4"
        if rough_mp4.exists():
            rough_mp4.unlink()
        print(f"Rendering rough cut ({TOTAL_FRAMES} frames @ 1920x1080 60fps, 1 sample)...")
        st.render(
            scene,
            str(rough_mp4),
            SECONDS,
            fps=FPS,
            cuts=cuts,
            samples=1,
            crf=22,
            threads=4,
        )
        print(f"Rough cut complete: {rough_mp4}")
        return

    # Full master render (adaptive shutter samples: 2 samples during fast moves/transitions, 1 on crisp holds)
    def sample_schedule(t_s: float) -> int:
        if 0.14 <= t_s <= 0.60 or 2.98 <= t_s <= 3.46 or 4.18 <= t_s <= 4.66:
            return 2
        if 5.42 <= t_s <= 6.12 or 8.60 <= t_s <= 9.12 or 14.52 <= t_s <= 15.32 or 23.42 <= t_s <= 24.45:
            return 2
        return 1

    pic_mp4 = work_dir / f"picture-{args.revision}.mp4"
    if pic_mp4.exists():
        pic_mp4.unlink()

    print(f"Rendering master picture ({TOTAL_FRAMES} frames @ 1920x1080 60fps Rec.709)...")
    st.render(
        scene,
        str(pic_mp4),
        SECONDS,
        fps=FPS,
        cuts=cuts,
        samples=sample_schedule,
        crf=16,
        threads=4,
    )

    final_mp4 = out_dir / "floating-lyrics-launch-1080p60.mp4"
    if final_mp4.exists():
        final_mp4.unlink()
    cues_log = work_dir / f"cues-{args.revision}.json"
    if cues_log.exists():
        cues_log.unlink()

    bed, cues, ducks = build_audio_plan()
    print("Mixing score + foley cues and loudness-normalizing to -14.5 LUFS...")
    st.finish(
        str(pic_mp4),
        str(final_mp4),
        SECONDS,
        FPS,
        bed=bed,
        cues=cues,
        ducks=ducks,
        fade=0.38,
        lufs=-14.5,
        log=str(cues_log),
    )

    # Sync check against delivered master
    matches = st.sync_cues(str(final_mp4), cues, fps=FPS)
    matches_path = work_dir / "matches.json"
    matches_path.write_text(json.dumps(matches, indent=2), encoding="utf-8")
    print(f"Saved audio sync check: {matches_path}")

    save_hero_stills(out_dir)
    save_contact_sheet(final_mp4, out_dir / "contact-sheet.png")
    print(f"Master Launch Film complete: {final_mp4}")


if __name__ == "__main__":
    main()
