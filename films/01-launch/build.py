"""Floating Lyrics — Master Launch Film V8 (01-launch)
Apple / Linear / Spotify-caliber 1920x1080 @ 60fps progressive Rec.709 H.264 MP4 + 48kHz stereo AAC.

V8 preserves 100% of V7's approved visuals (all match-cuts, dynamic portrait & landscape Android
phone choreography, Free-Form Resize, all 3 real non-Special Window Configs Tab sections, and
zero-dropped-feature accuracy) while driving the entire visual edit natively off each unbroken
ElevenLabs Music v2.5 commercial BGM track + bespoke ElevenLabs Sound Effects v3 pack:
  - --preset option-a  : Apple Pop-Electronic (124.0 BPM, Bar 9 drop 15.49s, 28.20s)
  - --preset option-b  : Sleek UK Garage / Future Pop (128.0 BPM, Bar 9 drop 15.01s, 27.40s)
  - --preset option-c  : Melodic Future Bass (126.05 BPM, Bar 9 drop 15.25s, 28.80s)
  - --preset v7-mixkit : Legacy V7 Mixkit #58 Sophisticated (130.0 BPM, 24.80s)
  - --sfx-pack elevenlabs | mixkit : Bespoke 8-clip ElevenLabs SFX v3 pack (default for V8)
    or verified 14-clip Mixkit SFX pack.

Usage:
    python films/01-launch/build.py --preset option-a --sfx-pack elevenlabs --copy-default
    python films/01-launch/build.py --preset option-b --sfx-pack elevenlabs
    python films/01-launch/build.py --preset option-c --sfx-pack elevenlabs
    python films/01-launch/build.py --preset option-a --stills-only
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
from dataclasses import dataclass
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

FPS = tokens.FPS
MIXKIT_DIR = FILM_DIR / "audio" / "downloads" / "mixkit"
ELEVENLABS_BGM_DIR = FILM_DIR / "audio" / "downloads" / "elevenlabs-options"
ELEVENLABS_SFX_DIR = FILMS_ROOT / "shared" / "audio" / "elevenlabs-sfx"


@dataclass
class Timeline:
    preset: str
    title: str
    bpm: float
    beat_zero_s: float
    seconds: float
    bgm_file: Path | None  # None => V7 Mixkit spliced default
    out_filename: str
    fade_out_s: float
    # Key frame anchors
    f_t1_start: int
    f_t1_end: int
    f_maps: int
    f_t2_start: int
    f_t2_end: int
    f_yt_flip: int
    f_t2b_start: int
    f_t2b_end: int
    f_act2b: int
    f_vis: int
    f_trans: int
    f_t3_start: int
    f_t3_hit: int
    f_t3_end: int
    f_sync_snap: int
    f_studio_ver: int
    f_t4_start: int
    f_t4_wipe_start: int
    f_t4_end: int
    f_kr_morph: int
    f_t5_start: int
    f_bar9: int
    f_t5_end: int
    f_word_aha: int
    f_bar10: int
    f_pal_start: int
    f_act5c: int
    f_t6_start: int
    f_finale_land: int
    f_t6_end: int
    f_settled: int
    total_frames: int
    karaoke_lines: list[dict]
    stage_duration: float


def _distribute_words(words: list[str], t0: float, t1: float) -> list[tuple[str, float, float]]:
    """Distribute word sweep timestamps smoothly proportional to syllable/character weight."""
    weights = [max(2.0, float(len(w))) for w in words]
    total_w = sum(weights)
    span = max(0.25, t1 - t0)
    cur = t0
    out: list[tuple[str, float, float]] = []
    for w, wt in zip(words, weights):
        dur = span * (wt / total_w)
        out.append((w, round(cur, 3), round(cur + dur, 3)))
        cur += dur
    return out


def make_beat_synced_timeline(
    preset: str,
    title: str,
    bpm: float,
    beat_zero_s: float,
    end_slam_beat: float,
    seconds: float,
    bgm_file: Path,
    out_filename: str,
    fade_out_s: float = 0.42,
) -> Timeline:
    """Build an exact bar-and-beat-locked Timeline directly from an unbroken ElevenLabs BGM track.
    Bars 1-8 (beats 0..32) pace Acts 1-4; Bar 9 (beat 32) slams the Karaoke Stage cellular eruption;
    Bars 9-12 drive 4 full-bar Karaoke lines; Bar 13 (beat 48) shrinks smoothly into the Landscape
    Standby Phone; end_slam_beat slams the End Mark for a 100% music-only resolving chord hold."""
    beat_s = 60.0 / bpm
    bar_s = 4.0 * beat_s

    def bf(b: float) -> int:
        return round((beat_zero_s + b * beat_s) * FPS)

    f_t1_start = bf(3.5)
    f_t1_end = f_t1_start + 26
    f_maps = bf(7.0)
    f_t2_start = bf(10.0)
    f_t2_end = f_t2_start + 10
    f_yt_flip = bf(11.2)
    f_t2b_start = bf(13.0)
    f_t2b_end = f_t2b_start + 10
    f_act2b = bf(16.0)          # Exact Bar 5!
    f_vis = bf(17.6)
    f_trans = bf(19.2)
    f_t3_hit = bf(21.0)
    f_t3_start = f_t3_hit - 5   # 83 ms breath dip right before slam!
    f_t3_end = f_t3_hit + 7
    f_sync_snap = bf(23.5)
    f_studio_ver = bf(24.3)
    f_t4_start = bf(25.8)
    f_t4_wipe_start = f_t4_start + 10
    f_t4_end = f_t4_wipe_start + 54  # Crisp 0.90s L->R prism wipe
    f_kr_morph = bf(29.0)
    f_bar9 = bf(32.0)           # Exact Bar 9 Drop!
    f_t5_start = f_bar9 - 6     # 100 ms breath dip dead-on Bar 9!
    f_t5_end = f_bar9 + 15
    f_word_aha = bf(33.4)       # 1.16x macro punch into Word-by-word Karaoke Aha!
    f_bar10 = bf(36.0)
    f_pal_start = bf(39.0)      # Smooth emerald -> indigo/violet/amber concert bloom across Bars 10.75-12.5
    f_act5c = bf(48.0)          # Exact Bar 13: Shrink-Into-Bezel Landscape Standby Phone!
    f_finale_land = bf(end_slam_beat)
    f_t6_start = f_finale_land - 7
    f_t6_end = f_finale_land + 8
    f_settled = f_finale_land + 62  # ~1.03s spring settle -> ~2.0s completely stationary music-only hold!
    total_frames = round(seconds * FPS)

    # 5 crisp 1-bar-per-line Karaoke lyrics locked straight onto Bars 9, 10, 11, 12, 13!
    word_aha_dt = (f_word_aha - f_bar9) / FPS
    stage_dur = (f_finale_land - f_bar9) / FPS
    karaoke_lines = [
        {
            "start": 0.00,
            "words": _distribute_words(
                ["The", "city", "settles", "into", "blue"],
                word_aha_dt,
                bar_s * 0.94,
            ),
        },
        {
            "start": round(bar_s * 1.00, 3),
            "words": _distribute_words(
                ["A", "little", "light", "comes", "drifting", "through"],
                bar_s * 1.02,
                bar_s * 1.94,
            ),
        },
        {
            "start": round(bar_s * 2.00, 3),
            "words": _distribute_words(
                ["We", "take", "the", "long", "way", "home", "tonight"],
                bar_s * 2.02,
                bar_s * 2.94,
            ),
        },
        {
            "start": round(bar_s * 3.00, 3),
            "words": _distribute_words(
                ["Every", "word", "alive", "right", "on", "time"],
                bar_s * 3.02,
                bar_s * 3.94,
            ),
        },
        {
            "start": round(bar_s * 4.00, 3),
            "words": _distribute_words(
                ["And", "keep", "the", "quiet", "in", "our", "sight"],
                bar_s * 4.04,
                min(stage_dur - 0.08, bar_s * 4.96),
            ),
        },
    ]

    return Timeline(
        preset=preset,
        title=title,
        bpm=bpm,
        beat_zero_s=beat_zero_s,
        seconds=seconds,
        bgm_file=bgm_file,
        out_filename=out_filename,
        fade_out_s=fade_out_s,
        f_t1_start=f_t1_start,
        f_t1_end=f_t1_end,
        f_maps=f_maps,
        f_t2_start=f_t2_start,
        f_t2_end=f_t2_end,
        f_yt_flip=f_yt_flip,
        f_t2b_start=f_t2b_start,
        f_t2b_end=f_t2b_end,
        f_act2b=f_act2b,
        f_vis=f_vis,
        f_trans=f_trans,
        f_t3_start=f_t3_start,
        f_t3_hit=f_t3_hit,
        f_t3_end=f_t3_end,
        f_sync_snap=f_sync_snap,
        f_studio_ver=f_studio_ver,
        f_t4_start=f_t4_start,
        f_t4_wipe_start=f_t4_wipe_start,
        f_t4_end=f_t4_end,
        f_kr_morph=f_kr_morph,
        f_t5_start=f_t5_start,
        f_bar9=f_bar9,
        f_t5_end=f_t5_end,
        f_word_aha=f_word_aha,
        f_bar10=f_bar10,
        f_pal_start=f_pal_start,
        f_act5c=f_act5c,
        f_t6_start=f_t6_start,
        f_finale_land=f_finale_land,
        f_t6_end=f_t6_end,
        f_settled=f_settled,
        total_frames=total_frames,
        karaoke_lines=karaoke_lines,
        stage_duration=stage_dur,
    )


def make_v7_mixkit_timeline() -> Timeline:
    """Legacy V7 Mixkit #58 Sophisticated 130.0 BPM exact timeline (24.80s)."""
    v7_lines = [
        {
            "start": 0.00,
            "words": [
                ("The", 0.68, 0.84), ("city", 0.84, 1.04), ("settles", 1.04, 1.28),
                ("into", 1.28, 1.48), ("blue", 1.48, 1.80),
            ],
        },
        {
            "start": 1.84,
            "words": [
                ("A", 1.86, 1.96), ("little", 1.96, 2.12), ("light", 2.12, 2.30),
                ("comes", 2.30, 2.44), ("drifting", 2.44, 2.60), ("through", 2.60, 2.76),
            ],
        },
        {
            "start": 2.78,
            "words": [
                ("We", 2.78, 2.88), ("take", 2.88, 3.02), ("the", 3.02, 3.12),
                ("long", 3.12, 3.26), ("way", 3.26, 3.38), ("home", 3.38, 3.52), ("tonight", 3.52, 3.68),
            ],
        },
        {
            "start": 3.70,
            "words": [
                ("And", 3.72, 3.90), ("keep", 3.90, 4.14), ("the", 4.14, 4.30),
                ("quiet", 4.30, 4.66), ("in", 4.66, 4.84), ("our", 4.84, 5.04), ("sight", 5.04, 5.42),
            ],
        },
    ]
    return Timeline(
        preset="v7-mixkit",
        title="Mixkit #58 Sophisticated (130 BPM)",
        bpm=130.0,
        beat_zero_s=0.0,
        seconds=24.80,
        bgm_file=None,
        out_filename="floating-lyrics-launch-1080p60.mp4",
        fade_out_s=0.45,
        f_t1_start=104, f_t1_end=132, f_maps=208,
        f_t2_start=316, f_t2_end=326, f_yt_flip=352,
        f_t2b_start=412, f_t2b_end=422, f_act2b=516, f_vis=568, f_trans=616,
        f_t3_start=660, f_t3_hit=665, f_t3_end=672,
        f_sync_snap=734, f_studio_ver=758,
        f_t4_start=804, f_t4_wipe_start=814, f_t4_end=874, f_kr_morph=902,
        f_t5_start=991, f_bar9=997, f_t5_end=1012, f_word_aha=1038,
        f_bar10=1108, f_pal_start=1094, f_act5c=1218,
        f_t6_start=1322, f_finale_land=1329, f_t6_end=1337, f_settled=1392,
        total_frames=1488, karaoke_lines=v7_lines, stage_duration=5.54,
    )


PRESETS: dict[str, Timeline] = {
    "option-a": make_beat_synced_timeline(
        preset="option-a",
        title="Option A - Apple Pop-Electronic (124.0 BPM)",
        bpm=124.0,
        beat_zero_s=0.0061,
        end_slam_beat=52.0,  # Bar 14 (25.17s) -> settles 26.20s -> resolving chord 26.54..28.20s!
        seconds=28.20,
        bgm_file=ELEVENLABS_BGM_DIR / "option-a-apple-pop-124bpm.mp3",
        out_filename="01-launch-v8-option-a-apple-pop.mp4",
        fade_out_s=0.42,
    ),
    "option-b": make_beat_synced_timeline(
        preset="option-b",
        title="Option B - Sleek UK Garage / Future Pop (128.0 BPM)",
        bpm=128.0,
        beat_zero_s=0.0073,
        end_slam_beat=52.0,  # Bar 14 (24.38s) -> settles 25.42s -> Bar 15 final chord hit 26.26s -> clean decay to 27.40s!
        seconds=27.40,
        bgm_file=ELEVENLABS_BGM_DIR / "option-b-uk-garage-128bpm.mp3",
        out_filename="01-launch-v8-option-b-uk-garage.mp4",
        fade_out_s=0.35,
    ),
    "option-c": make_beat_synced_timeline(
        preset="option-c",
        title="Option C - Melodic Future Bass (126.05 BPM)",
        bpm=126.05,
        beat_zero_s=0.0158,
        end_slam_beat=54.0,  # Bar 14.5 (25.72s) -> settles 26.75s -> full resolving chord 28.04..28.80s!
        seconds=28.80,
        bgm_file=ELEVENLABS_BGM_DIR / "option-c-future-bass-126bpm.mp3",
        out_filename="01-launch-v8-option-c-future-bass.mp4",
        fade_out_s=0.32,
    ),
    "v7-mixkit": make_v7_mixkit_timeline(),
}

# Active timeline (updated in main() according to --preset; Option B UK Garage 128 BPM locked default!)
TL: Timeline = PRESETS["option-b"]

_SURF_A = surfaces.make_surface()
_SURF_B = surfaces.make_surface()
_SETTLED_FINALE_RGB: np.ndarray | None = None


def build_hero_stills(tl: Timeline) -> list[tuple[str, int]]:
    return [
        ("01-any-player", max(60, tl.f_t1_start - 14)),
        ("02-phone-right-article", min(tl.f_t2b_start - 12, tl.f_yt_flip + 16)),
        ("03-resize-and-window-configs", tl.f_act2b + 36),
        ("04-one-tap-sync", min(tl.f_t4_start - 14, tl.f_studio_ver + 12)),
        ("05-jp-prism-translation", tl.f_t4_wipe_start + 26),
        ("06-kr-ai-translation", min(tl.f_t5_start - 14, tl.f_kr_morph + 42)),
        ("07-karaoke-bar9-drop", tl.f_bar9 + 24),
        ("07-karaoke-shrink-matchcut", tl.f_act5c + 14),
        ("08-end-mark", tl.total_frames - 40),
    ]


def build_edit_manifest(tl: Timeline) -> list[dict]:
    """Generate an exact beat-synced Cinetic edit.json manifest matching `tl` for review.py."""
    return [
        {
            "frame": 0, "kind": "copy",
            "label": f"Obsidian hook 'Any music player.' snaps 6 music players on {tl.bpm:.1f} BPM groove",
            "line": "Any music player.", "role": "promise",
            "feature": "Universal Music Player Support", "motion": "snap",
            "carry": "emerald accent cracking open via fx.split + 2.5D perspective swing",
            "readable": 12, "read_until": tl.f_t1_start - 2, "sample": max(50, tl.f_t1_start - 14),
        },
        {
            "frame": tl.f_t1_start, "kind": "product",
            "label": "High-velocity fx.split + 2.5D perspective swing reveals sculptural Android phone typing live in Chat",
            "line": "On your phone. Over any app.", "role": "proof",
            "feature": "Mobile Floating Overlay", "motion": "swing",
            "carry": "compact translucent lyric strip docked below status bar",
            "readable": tl.f_t1_start + 18, "read_until": tl.f_maps + 4, "sample": tl.f_t1_end + 36,
        },
        {
            "frame": tl.f_maps, "kind": "action",
            "label": "Macro 1.16x camera punch-in onto Maps navigation while touch-ripple glides lyric strip below banner",
            "line": "Never in your way.", "role": "proof",
            "feature": "Minimal-Disruption Mobile Overlay", "motion": "punch",
            "carry": "slim lyric strip repositioned smoothly clear of Maps banner",
            "readable": tl.f_maps + 14, "read_until": tl.f_t2_start - 2, "sample": tl.f_maps + 46,
        },
        {
            "frame": tl.f_t2_start, "kind": "action",
            "label": "Staggered fx.bands polarity slam shifts Android phone LEFT -> RIGHT on bright Article + YT Music flip",
            "line": "Keep scrolling. Stay in sync.", "role": "proof",
            "feature": "Cross-App & Multi-Player Continuity", "motion": "bands",
            "carry": "dynamic right-side phone framing with slim dark-glass lyric strip",
            "readable": tl.f_t2_end, "read_until": tl.f_t2b_start - 2, "sample": min(tl.f_t2b_start - 12, tl.f_yt_flip + 14),
        },
        {
            "frame": tl.f_t2b_start, "kind": "action",
            "label": "Elastic whip-pull reveals Free-Form Corner Resize stretching slim strip -> tall card -> wide bar",
            "line": "Resize freely.", "role": "proof",
            "feature": "Free-Form Window Resize", "motion": "stretch",
            "carry": "glowing corner resize arc and live window dimension reflow",
            "readable": tl.f_t2b_end + 8, "read_until": tl.f_act2b - 2, "sample": tl.f_t2b_end + 36,
        },
        {
            "frame": tl.f_act2b, "kind": "action",
            "label": "Explosive staggered card ejection launches real 3-section Window Configs Tab morphing phone live",
            "line": "Style every detail.", "role": "proof",
            "feature": "Window Configs Tab (Styling, Visibilities & Translation)", "motion": "eject",
            "carry": "live border, colors, opacity, outline, alignment, milliseconds, progress bar and translation modes",
            "readable": tl.f_act2b + 14, "read_until": tl.f_t3_start - 2, "sample": tl.f_act2b + 36,
        },
        {
            "frame": tl.f_t3_start, "kind": "action",
            "label": "83ms musical breath dip + vertical whip slam into 'Off-beat lyrics?' -> +0.4s emerald shockwave -> 'Locked in one tap.'",
            "line": "Off-beat lyrics? Locked in one tap.", "role": "proof",
            "feature": "One-Tap Timing Sync & Lyric Switcher", "motion": "whip",
            "carry": f"live {round(tl.bpm)} BPM audio waveform beat-grid and glowing vertical emerald playhead",
            "readable": tl.f_t3_end + 2, "read_until": tl.f_t4_start - 2, "sample": min(tl.f_t4_start - 12, tl.f_studio_ver + 10),
        },
        {
            "frame": tl.f_t4_start, "kind": "result",
            "label": "TRUE MATCH-CUT: glowing waveform playhead sweeps L->R as emerald glass-prism beam revealing JP -> KR AI Translation",
            "line": "Sing every language.", "role": "proof",
            "feature": "Built-in AI Translation & Shared Instant Cache", "motion": "matchcut",
            "carry": "playhead laser wiping bright studio into nocturnal obsidian AI translation",
            "readable": tl.f_t4_wipe_start + 14, "read_until": tl.f_t5_start - 2, "sample": tl.f_t4_wipe_start + 26,
        },
        {
            "frame": tl.f_t5_start, "kind": "effect",
            "label": f"100ms musical breath dip erupts via cellular fx.Front + chromatic bloom dead-on Bar 9 Climax Drop ({tl.f_bar9/FPS:.2f}s)",
            "motion": "erupt", "carry": "charged emerald divider bar erupting edge-to-edge",
            "sample": tl.f_bar9 + 4,
        },
        {
            "frame": tl.f_t5_end, "kind": "action",
            "label": "1.16x macro punch-in on Standard line -> Word-by-word Karaoke Aha! + energetic 4-bar concert sweep",
            "feature": "Word-by-Word Karaoke Mode", "motion": "punch",
            "carry": "Small Hours 90px lyric sweeping word-by-word with active syllable halation",
            "readable": tl.f_t5_end + 8, "read_until": tl.f_act5c - 1, "sample": tl.f_bar10 + 30,
        },
        {
            "frame": tl.f_act5c, "kind": "result",
            "label": "Seamless physical shrink-into-titanium-bezel match-cut frames live Karaoke Stage inside horizontal Landscape Standby phone",
            "line": "Fullscreen Karaoke Stage.", "role": "proof",
            "feature": "Fullscreen / Standby Landscape Lyric Stage", "motion": "dolly",
            "carry": "live full-bleed OLED concert stage shrinking directly into horizontal titanium hardware",
            "readable": tl.f_act5c + 16, "read_until": tl.f_t6_start - 2, "sample": tl.f_act5c + 14,
        },
        {
            "frame": tl.f_t6_start, "kind": "brand",
            "label": "Converging fx.bands shutter slam punches out sculptural 168px icon + stationary 100% music-only resolving chord hold",
            "line": "Any player. Any app. Never in your way.", "role": "lockup",
            "motion": "slam", "carry": "converging shutters collapsing onto optical-centered mark",
            "readable": tl.f_t6_end + 20, "read_until": tl.total_frames, "sample": tl.total_frames - 40,
        },
    ]


# ── Act 1A: "Any Music Player." Hook ──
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

    step_s = max(0.135, min(0.155, (TL.f_t1_start / FPS - 0.80) / 6.0))
    cinema.draw_player_ecosystem_row(c, t, y_center=596.0, start_t=0.14, step_s=step_s)

    sub_start = min(1.02, TL.f_t1_start / FPS - 0.58)
    if t >= sub_start:
        sub_p = st.arrive(t, sub_start, sub_start + 0.24)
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


# ── Act 1B-Left: Chat (1.0x) -> Macro 1.16x Punch-In Maps! ──
def _render_act1_chat_and_maps(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    f0 = TL.f_t1_start
    fm = TL.f_maps
    local_t = max(0.0, t - f0 / FPS)
    is_maps = frame >= fm
    o_col = "#0E4C68" if is_maps else "#105242"

    orbs = [
        (640.0 + 50.0 * math.sin(local_t * 0.9), 480.0, 780.0, o_col, 0.56),
        (1460.0, 280.0, 620.0, "#152647", 0.36),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    if frame < fm:
        app_from, app_to, swipe_p = 0, 0, 0.0
        app_lt = max(0.0, t - (f0 + 18) / FPS)
    elif frame < fm + 16:
        app_from, app_to = 0, 1
        swipe_p = st.travel(t, fm / FPS, (fm + 16) / FPS, power=2.3)
        app_lt = 0.0
    else:
        app_from, app_to, swipe_p = 1, 1, 0.0
        app_lt = max(0.0, t - (fm + 16) / FPS)

    ov_in = st.arrive(t, (f0 + 10) / FPS, (f0 + 30) / FPS)
    top_slot_chat = 108.0
    maps_open_slot = 186.0

    if frame < fm + 20:
        ov_y = top_slot_chat - 22.0 * (1.0 - ov_in)
        drag_touch_p = 0.0
    elif frame < fm + 50:
        dp = st.travel(t, (fm + 22) / FPS, (fm + 46) / FPS, power=2.1)
        ov_y = st.mix(top_slot_chat, maps_open_slot, dp)
        drag_touch_p = math.sin(math.pi * st.phase(t, (fm + 20) / FPS, (fm + 50) / FPS))
    else:
        ov_y = maps_open_slot
        drag_touch_p = 0.0

    small_hours = [
        "The city settles into blue",
        "A little light comes drifting through",
        "We take the long way home tonight",
        "And keep the quiet in our sight",
    ]
    l1_f = f0 + 64
    l2_f = fm + 30
    if frame < l1_f:
        l_idx, l_dy = 0, 0.0
    elif frame < l2_f:
        l_idx = 1
        l_dy = 22.0 * (1.0 - st.arrive(t, l1_f / FPS, l1_f / FPS + 0.20))
    else:
        l_idx = 2
        l_dy = 22.0 * (1.0 - st.arrive(t, l2_f / FPS, l2_f / FPS + 0.20))

    strip_rect = cinema.draw_sculptural_android_phone(
        c, 668.0, 540.0, w=424.0, h=906.0,
        app_from=app_from, app_to=app_to, swipe_p=swipe_p, app_local_t=app_lt,
        overlay_y_rel=ov_y, overlay_alpha=ov_in, overlay_source=("Spotify", "#1DB954"),
        active_line=small_hours[l_idx], next_line=small_hours[l_idx + 1],
        line_slide_dy=l_dy, drag_touch_p=drag_touch_p, t=t,
    )

    tx = 1044.0
    if f0 + 16 <= frame < fm + 10:
        p1 = st.arrive(t, (f0 + 16) / FPS, (f0 + 34) / FPS)
        p2 = st.arrive(t, (f0 + 28) / FPS, (f0 + 46) / FPS)
        ex = 1.0 - st.travel(t, (fm - 4) / FPS, (fm + 10) / FPS)
        a1, a2 = p1 * ex, p2 * ex
        if a1 > 0.01:
            typography.draw_text(c, "On your phone.", tx, 454.0 + 18.0 * (1.0 - p1), 76.0, tokens.argb("#FFFFFF", a1), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p1))
        if a2 > 0.01:
            typography.draw_text(c, "Over any app.", tx, 542.0 + 18.0 * (1.0 - p2), 76.0, tokens.argb("#6EE7B7", a2), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p2))
            typography.draw_text(c, "Reply to messages without leaving the song.", tx, 620.0 + 12.0 * (1.0 - p2), 24.0, tokens.argb("#9CB5AA", 0.92 * a2), tokens.FONT_REGULAR, center_y=True)
            surfaces.draw_pill(c, tx, 668.0, "Playing from Spotify", bg_color=tokens.argb("#11261E", 0.92 * a2), text_color=tokens.argb("#A7F3D0", a2), border_color=tokens.argb("#1DB954", 0.55 * a2), size=17.0, height=42.0, pad_x=20.0, dot_color=tokens.argb("#1DB954", a2))
    elif frame >= fm + 10:
        p1 = st.arrive(t, (fm + 10) / FPS, (fm + 26) / FPS)
        p2 = st.arrive(t, (fm + 20) / FPS, (fm + 36) / FPS)
        if p1 > 0.01:
            typography.draw_text(c, "Never in", tx, 388.0 + 18.0 * (1.0 - p1), 72.0, tokens.argb("#FFFFFF", p1), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p1))
        if p2 > 0.01:
            typography.draw_text(c, "your way.", tx, 470.0 + 18.0 * (1.0 - p2), 72.0, tokens.argb("#6EE7B7", p2), tokens.FONT_BOLD, tracking=-0.036, center_y=True, blur_sigma=3.5 * (1.0 - p2))
            typography.draw_text(c, "Compact, translucent, glides anywhere.", tx, 542.0 + 12.0 * (1.0 - p2), 22.5, tokens.argb("#9CB5AA", 0.92 * p2), tokens.FONT_REGULAR, center_y=True)
            surfaces.draw_pill(c, tx, 590.0, "Zero obstruction on Maps", bg_color=tokens.argb("#0E2532", 0.92 * p2), text_color=tokens.argb("#BAE6FD", p2), border_color=tokens.argb("#38BDF8", 0.50 * p2), size=16.5, height=40.0, pad_x=18.0, dot_color=tokens.argb("#38BDF8", p2))

    rgb = surface.to_rgb()
    if fm + 44 <= frame <= fm + 64:
        u = (frame - (fm + 44)) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in strip_rect), math.sin(math.pi * u) * 0.78, radius=26.0, corner_radius=20.0)

    if frame >= fm:
        pz = st.arrive(t, fm / FPS, (fm + 22) / FPS)
        zoom = 1.0 + 0.16 * pz
        rgb = transitions.zoom_crop_plate(rgb, zoom=zoom, cx=860.0, cy=360.0)
        if fm <= frame <= fm + 12:
            vel = math.sin(math.pi * (frame - fm) / 12.0)
            rgb = transitions.directional_motion_blur(rgb, dx=22.0 * vel, dy=0.0)

    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 1B-Right: Dynamic Phone Shift RIGHT (x=65%) on Bright Article! ──
def _render_act1_right_article(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    f0 = TL.f_t2_start
    f_yt = TL.f_yt_flip
    local_t = max(0.0, t - f0 / FPS)
    orbs = [
        (1260.0 + 40.0 * math.sin(local_t * 0.8), 520.0, 780.0, "#145A48", 0.56),
        (420.0, 320.0, 620.0, "#1E294E", 0.40),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0B1312", base_bot="#060909", orbs=orbs)
    c = surface.canvas

    is_yt = frame >= f_yt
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
    p1 = st.arrive(t, (f0 + 6) / FPS, (f0 + 24) / FPS)
    p2 = st.arrive(t, (f0 + 18) / FPS, (f0 + 36) / FPS)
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
    if f_yt <= frame <= f_yt + 20:
        u = (frame - f_yt) / 20.0
        rgb = transitions.emerald_contact_spill(rgb, tuple(round(v) for v in strip_rect), math.sin(math.pi * u) * 0.82, color_hex="#FF4D6D", radius=26.0, corner_radius=20.0)
    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 2A: Elastic Pull + Free-Form Corner Resize! ──
def _render_act2a_resize(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    f0 = TL.f_t2b_end
    f1 = TL.f_act2b
    rgb = cinema.draw_act2a_freeform_resize(surface, t, frame, f_start=f0, f_end=f1)
    in_p = st.arrive(t, f0 / FPS, (f0 + 20) / FPS)
    stretch_breath = 0.035 * math.sin(math.pi * st.phase(t, (f0 + 10) / FPS, max(f0 + 20, f1 - 10) / FPS))
    zoom = 1.07 - 0.07 * in_p + stretch_breath
    return transitions.zoom_crop_plate(rgb, zoom=zoom, cx=760.0, cy=420.0)


# ── Act 2B: Explosive Card Ejection Window Configs Tab! ──
def _render_act2b_configs(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    f0 = TL.f_act2b
    rgb = cinema.draw_act2b_window_configs(surface, t, frame, f_start=f0, f_vis=TL.f_vis, f_trans=TL.f_trans, f_end=TL.f_t3_hit)
    if f0 <= frame <= f0 + 6:
        vel = math.sin(math.pi * (frame - f0) / 6.0)
        rgb = transitions.directional_motion_blur(rgb, dx=16.0 * vel, dy=0.0)
    return rgb


# ── Act 3: One-Tap Sync + Expanding Emerald Shockwave Ring! ──
def _render_act3_one_tap_sync(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    cinema.fill_studio_paper(surface)
    c = surface.canvas

    f0 = TL.f_t3_hit
    snap_f = TL.f_sync_snap
    studio_f = TL.f_studio_ver
    is_locked = frame >= snap_f
    is_studio = frame >= studio_f

    lock_p = st.arrive(t, snap_f / FPS, (snap_f + 12) / FPS) if is_locked else 0.0
    dolly_p = st.arrive(t, f0 / FPS, (f0 + 30) / FPS)
    sc = 1.04 - 0.04 * dolly_p

    h_in = st.arrive(t, (f0 + 2) / FPS, (f0 + 18) / FPS)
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
    typography.draw_text(c, f"Live Lyric Timing  ·  {round(TL.bpm)} BPM", card_x + 114, card_y + 76, 16.0, tokens.argb("#91ABA0", 0.85), tokens.FONT_SEMIBOLD, center_y=True)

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
    scroll_px = ((t * TL.bpm / 60.0) % 1.0) * beat_px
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

    f_ign = TL.f_t4_start - 12
    ignite = st.travel(t, f_ign / FPS, TL.f_t4_start / FPS) if frame >= f_ign else 0.0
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


# ── Act 4: Playhead-to-Prism Match-Cut -> Chromatic KR Morph! ──
def _render_act4_ai_translation(
    surface: surfaces.DirectSurface,
    t: float,
    frame: int,
    *,
    external_beam_x: float | None = None,
) -> np.ndarray:
    f0 = TL.f_t4_start
    f_kr = TL.f_kr_morph
    f_bar9 = TL.f_bar9
    local_t = max(0.0, t - f0 / FPS)
    is_kr_phase = frame >= f_kr
    orbs = [
        (960.0 + 130.0 * math.sin(local_t * 1.1), 410.0, 820.0, "#105844" if not is_kr_phase else "#144A68", 0.58),
        (1460.0 - 90.0 * math.cos(local_t * 0.9), 760.0, 680.0, "#1A3260" if not is_kr_phase else "#105844", 0.48),
    ]
    cinema.fill_ambient_mesh(surface, t, base_top="#0C1715", base_bot="#070C0C", orbs=orbs)
    c = surface.canvas

    pre_fade = 1.0 - st.travel(t, (f_bar9 - 14) / FPS, f_bar9 / FPS) if frame >= f_bar9 - 14 else 1.0
    head_in = 1.0 if external_beam_x is not None else st.arrive(t, f0 / FPS, (f0 + 16) / FPS)
    head_a = head_in * pre_fade

    if head_a > 0.01:
        typography.draw_two_tone_headline(
            c, "Sing", "every language.", tokens.WIDTH / 2.0, 128.0, 64.0,
            tokens.argb("#FFFFFF", head_a), tokens.argb("#6EE7B7", head_a),
            tokens.FONT_BOLD, tracking=-0.036,
        )
        lang_lbl = "KO  ->  EN   ·   Shared Instant Cache" if frame >= f_kr + 8 else "JA  ->  EN   ·   Built-in AI Translation"
        l_adv, _ = typography.measure_text(lang_lbl, 16.5, tokens.FONT_SEMIBOLD)
        lw = l_adv + 54.0
        l_col = "#60A5FA" if frame >= f_kr + 8 else "#34D399"
        l_bg = "#132942" if frame >= f_kr + 8 else "#10352A"
        l_fg = "#BFDBFE" if frame >= f_kr + 8 else "#A7F3D0"
        surfaces.draw_pill(
            c, (tokens.WIDTH - lw) / 2.0, 188.0, lang_lbl,
            bg_color=tokens.argb(l_bg, 0.92 * head_a), text_color=tokens.argb(l_fg, head_a),
            border_color=tokens.argb(l_col, 0.58 * head_a), size=16.5, height=38.0, pad_x=20.0,
            dot_color=tokens.argb(l_col, head_a),
        )

    charge_p = st.travel(t, (f_bar9 - 22) / FPS, f_bar9 / FPS, power=2.0) if frame >= f_bar9 - 22 else 0.0
    bar_rect = (320, 488, 1600, 496)
    c.drawRRect(
        sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(*bar_rect), 4.0, 4.0),
        sk.Paint(AntiAlias=True, Color=tokens.argb("#6EE7B7", 0.34 + 0.66 * charge_p)),
    )

    rgb = surface.to_rgb()

    ms = cinema.build_multiscript_ink_transfers()
    ox, oy = ms["origin"]

    if frame < f_kr:
        rgb = cinema.composite_ink_mask(rgb, ms["m_jp"], (ox, oy), "#F5FFF9", alpha=1.0)
        rgb = cinema.composite_ink_mask(rgb, ms["m_jp_trans"], (ox, oy), "#A7F3D0", alpha=0.98)
    else:
        morph_p = st.travel(t, f_kr / FPS, (f_kr + 30) / FPS, power=1.7)
        if morph_p < 1.0:
            cov_main = ms["t_jp_to_kr"].at(morph_p, sigma=1.15, gain=1.40)
            rgb = cinema.composite_ink_mask(rgb, cov_main, (ox, oy), "#F5FFF9", alpha=0.98)
        else:
            rgb = cinema.composite_ink_mask(rgb, ms["m_kr"], (ox, oy), "#F5FFF9", alpha=1.0)

        trans_p = st.travel(t, (f_kr + 4) / FPS, (f_kr + 34) / FPS, power=1.7)
        if trans_p < 1.0:
            cov_t = ms["t_trans_morph"].at(trans_p, sigma=1.12, gain=1.34)
            rgb = cinema.composite_ink_mask(rgb, cov_t, (ox, oy), "#A7F3D0", alpha=0.98)
        else:
            rgb = cinema.composite_ink_mask(rgb, ms["m_kr_trans"], (ox, oy), "#A7F3D0", alpha=0.98)

    pills_spec = [
        (f0 + 18, "Built-in AI Translation", "#103A2D", "#7AE5BA", "#34D399", "#34D399"),
        (f0 + 30, "Shared Instant Cache", "#143734", "#C8F5E3", "#6EE7B7", "#6EE7B7"),
        (f0 + 42, "Stacked & Side-by-Side", "#172A42", "#93C5FD", "#60A5FA", "#60A5FA"),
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

    if f_kr + 6 <= frame <= f_kr + 22:
        vel = math.sin(math.pi * (frame - (f_kr + 6)) / 16.0)
        rgb = transitions.chromatic_edge_split(rgb, shift_px=round(5.0 * vel))

    if charge_p > 0.01:
        rgb = transitions.emerald_contact_spill(rgb, bar_rect, 0.50 + 1.80 * charge_p, color_hex="#4ADE80", radius=60.0)

    return cinema.apply_cinema_grain(rgb, frame)


# ── Act 5A + 5B: Macro Punch-In Word-by-Word + Dynamic Concert! ──
def _render_act5_ab_karaoke(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    f_b9 = TL.f_bar9
    f_wa = TL.f_word_aha
    stage_t = max(0.0, t - f_b9 / FPS)

    cmp_in = st.arrive(t, (f_b9 + 6) / FPS, (f_b9 + 18) / FPS)
    cmp_out_start = f_wa + 34
    cmp_out_end = f_wa + 48
    cmp_out = 1.0 - st.travel(t, cmp_out_start / FPS, cmp_out_end / FPS) if frame >= cmp_out_start else 1.0
    cmp_alpha = cmp_in * cmp_out if frame < cmp_out_end else 0.0
    is_word_mode = frame >= f_wa
    flip_glow = math.sin(math.pi * (frame - f_wa) / 18.0) if f_wa <= frame <= f_wa + 18 else 0.0

    if frame < f_wa:
        punch_z = 1.0
    elif frame < f_wa + 48:
        p_in = st.arrive(t, f_wa / FPS, (f_wa + 12) / FPS)
        p_rel = st.travel(t, (f_wa + 18) / FPS, (f_wa + 48) / FPS)
        punch_z = 1.0 + 0.15 * p_in * (1.0 - 0.85 * p_rel)
    else:
        punch_z = 1.02

    pal_shift = st.travel(t, TL.f_pal_start / FPS, (TL.f_act5c - 2) / FPS, power=1.35) if frame >= TL.f_pal_start else 0.0

    rgb = cinema.draw_v4_karaoke_stage(
        surface, t, stage_t, frame,
        lines=TL.karaoke_lines,
        track_title="Small Hours",
        artist="Floating Lyrics  ·  Studio",
        stage_duration=TL.stage_duration,
        palette_shift=pal_shift,
        flat_line_mode=not is_word_mode,
        compare_pill_alpha=cmp_alpha,
        compare_is_karaoke=is_word_mode,
        compare_flip_glow=flip_glow,
        show_beat_dots=(f_wa <= frame < f_wa + 46),
        punch_zoom=punch_z,
    )
    if f_wa <= frame <= f_wa + 6:
        rgb = transitions.chromatic_edge_split(rgb, shift_px=4)
    return rgb


# ── Act 5C: SEAMLESS PHYSICAL SHRINK-INTO-BEZEL MATCH-CUT! ──
def _render_act5_c_landscape_phone(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    stage_t = max(0.0, t - TL.f_bar9 / FPS)
    pull_p = st.arrive(t, TL.f_act5c / FPS, (TL.f_act5c + 38) / FPS)
    text_p = st.arrive(t, (TL.f_act5c + 12) / FPS, (TL.f_act5c + 36) / FPS)
    return cinema.draw_landscape_android_phone_stage(
        surface, t, stage_t, frame, lines=TL.karaoke_lines, pull_p=pull_p, text_p=text_p,
    )


# ── Act 6: Spring-Overshoot Sculptural End Mark (100% static music-only hold) ──
def _render_act6_finale(surface: surfaces.DirectSurface, t: float, frame: int) -> np.ndarray:
    global _SETTLED_FINALE_RGB
    t_land = TL.f_finale_land / FPS
    t_settled = TL.f_settled / FPS
    if frame >= TL.f_settled and _SETTLED_FINALE_RGB is not None:
        return _SETTLED_FINALE_RGB
    rgb = cinema.draw_sculptural_finale(surface, t, t_land=t_land, t_settled=t_settled)
    if frame >= TL.f_settled:
        _SETTLED_FINALE_RGB = rgb.copy()
    return rgb


# ── Master Scene Router (V8: 100% V7 Visuals Driven Organically by Preset Beat Grid!) ──
def scene(t: float, frame: int) -> np.ndarray:
    """Render exact 1920x1080 uint8 sRGB frame."""
    if frame < TL.f_t1_start:
        return _render_act1_any_player(_SURF_A, t, frame)

    if frame < TL.f_t1_end:
        p = st.travel(t, TL.f_t1_start / FPS, TL.f_t1_end / FPS, power=2.1)
        pa = _render_act1_any_player(_SURF_A, t, frame)
        pb = _render_act1_chat_and_maps(_SURF_B, t, frame)
        yaw = 14.0 * (1.0 - p)
        zoom_punch = 1.0 + 0.16 * math.sin(math.pi * p)
        pb_3d = transitions.perspective_25d_swing(pb, yaw_deg=yaw, zoom=zoom_punch, blur_x=18.0 * math.sin(math.pi * p))
        out = fx.split(pa, pb_3d, p, axis="x", pivot=0.5, bend=0.32, roll=0.38)
        mid0 = TL.f_t1_start + 7
        mid1 = mid0 + 12
        if mid0 <= frame <= mid1:
            vel = math.sin(math.pi * (frame - mid0) / 12.0)
            out = transitions.chromatic_edge_split(out, shift_px=round(7.0 * vel))
        return out

    if frame < TL.f_t2_start:
        return _render_act1_chat_and_maps(_SURF_A, t, frame)

    if frame < TL.f_t2_end:
        p = st.travel(t, TL.f_t2_start / FPS, TL.f_t2_end / FPS, power=1.9)
        pa = _render_act1_chat_and_maps(_SURF_A, t, frame)
        pb = _render_act1_right_article(_SURF_B, t, frame)
        out = fx.bands(pa, pb, p, cuts=[260, 540, 820], order=[0.0, 0.25, 0.12, 0.38], lag=0.32, blur=32, direction=1, axis="x")
        if TL.f_t2_start + 2 <= frame <= TL.f_t2_end - 2:
            out = transitions.chromatic_edge_split(out, shift_px=5)
        return out

    if frame < TL.f_t2b_start:
        return _render_act1_right_article(_SURF_A, t, frame)

    if frame < TL.f_t2b_end:
        p = st.travel(t, TL.f_t2b_start / FPS, TL.f_t2b_end / FPS, power=2.0)
        pa = _render_act1_right_article(_SURF_A, t, frame)
        pb = _render_act2a_resize(_SURF_B, t, frame)
        out = fx.bands(pa, pb, p, cuts=[340, 720], order=[0.20, 0.0, 0.30], lag=0.30, blur=34, direction=-1, axis="x")
        return transitions.directional_motion_blur(out, dx=20.0 * math.sin(math.pi * p), dy=0.0)

    if frame < TL.f_act2b:
        return _render_act2a_resize(_SURF_A, t, frame)

    if frame < TL.f_t3_start:
        return _render_act2b_configs(_SURF_A, t, frame)

    if frame < TL.f_t3_end:
        p = st.travel(t, TL.f_t3_start / FPS, TL.f_t3_end / FPS, power=1.9)
        pa = _render_act2b_configs(_SURF_A, t, frame)
        pb = _render_act3_one_tap_sync(_SURF_B, t, frame)
        return transitions.vertical_whip_slam(pa, pb, p)

    if frame < TL.f_t4_start:
        return _render_act3_one_tap_sync(_SURF_A, t, frame)

    if frame < TL.f_t4_end:
        if frame < TL.f_t4_wipe_start:
            u = st.travel(t, TL.f_t4_start / FPS, TL.f_t4_wipe_start / FPS, power=2.0)
            beam_x = st.mix(960.0, 40.0, u)
            pa = _render_act3_one_tap_sync(_SURF_A, t, frame)
            return cinema.apply_glass_prism_beam(pa, beam_x, y_top=0, y_bot=tokens.HEIGHT, intensity=0.85 + 0.35 * u)
        else:
            u = st.travel(t, TL.f_t4_wipe_start / FPS, TL.f_t4_end / FPS, power=1.18)
            beam_x = st.mix(40.0, 1890.0, u)
            pa = _render_act3_one_tap_sync(_SURF_A, t, frame)
            pb = _render_act4_ai_translation(_SURF_B, t, frame, external_beam_x=beam_x)
            xx = np.arange(tokens.WIDTH, dtype=np.float32)[None, :]
            mask = np.clip((beam_x - xx) / 22.0, 0.0, 1.0)[..., None]
            comp = np.rint(pa.astype(np.float32) * (1.0 - mask) + pb.astype(np.float32) * mask).clip(0, 255).astype(np.uint8)
            beam_int = 1.15 * (math.sin(math.pi * min(1.0, max(0.05, u))) ** 0.45)
            return cinema.apply_glass_prism_beam(comp, beam_x, y_top=0, y_bot=tokens.HEIGHT, intensity=beam_int)

    if frame < TL.f_t5_start:
        return _render_act4_ai_translation(_SURF_A, t, frame)

    if frame < TL.f_t5_end:
        p = st.travel(t, TL.f_t5_start / FPS, TL.f_t5_end / FPS, power=2.1)
        pa = _render_act4_ai_translation(_SURF_A, t, frame)
        pb = _render_act5_ab_karaoke(_SURF_B, t, frame)
        front = cinema.build_stage_eruption_front()
        cover, rim = front.at(p, softness=0.030, width=0.042)
        out = fx.matte(pa, pb, cover)
        out = fx.spill(out, rim, tokens.rgb("#4ADE80"), radius=38.0, gain=0.82)
        if TL.f_bar9 - 1 <= frame <= TL.f_bar9 + 7:
            out = transitions.chromatic_edge_split(out, shift_px=6)
        return out

    if frame < TL.f_act5c:
        return _render_act5_ab_karaoke(_SURF_A, t, frame)

    if frame < TL.f_t6_start:
        return _render_act5_c_landscape_phone(_SURF_A, t, frame)

    if frame < TL.f_t6_end:
        p = st.travel(t, TL.f_t6_start / FPS, TL.f_t6_end / FPS, power=2.0)
        pa = _render_act5_c_landscape_phone(_SURF_A, t, frame)
        pb = _render_act6_finale(_SURF_B, t, frame)
        return transitions.converging_shutter_slam(pa, pb, p)

    return _render_act6_finale(_SURF_A, t, frame)


def build_audio_plan(
    tl: Timeline,
    work_dir: Path,
    *,
    sfx_pack: str = "elevenlabs",
    custom_music: Path | None = None,
):
    """Build V8 Commercial Studio Audio Plan driven organically by `tl`:
    - Unbroken ElevenLabs Music v2.5 master (zero mid-track splices) for option-a/b/c,
      or V7 Mixkit #58 Sophisticated, or arbitrary --music <path>.
    - Bespoke 8-clip ElevenLabs Sound Effects v3 pack (default for V8) or 14-clip Mixkit SFX pack.
    - Restrained ~0.82-0.84 events/sec density, exact leadMs attack alignment, subtle 83-100ms
      musical breath dips before One-Tap Sync & Bar 9 Drop, L->R stereo-panned prism beam,
      and 100% MUSIC-ONLY closing End Mark + resolving chord hold."""
    if custom_music is not None:
        raw_bed, start_s, est_bpm = pro_audio.load_custom_music_bed(custom_music, tl.seconds, FPS)
        print(f"Loaded custom music: {custom_music} (entry={start_s:.2f}s, est_bpm={est_bpm:.1f})")
    elif tl.bgm_file is not None:
        if not tl.bgm_file.exists():
            raise FileNotFoundError(f"Missing ElevenLabs BGM track: {tl.bgm_file}")
        raw_bed = pro_audio.load_unbroken_bgm(
            tl.bgm_file,
            tl.seconds,
            offset_s=0.0,
            fade_in_s=0.008,
            fade_out_s=tl.fade_out_s,
        )
        print(f"Loaded unbroken BGM: {tl.bgm_file.name} ({tl.bpm:.2f} BPM, Bar 9 @ {tl.f_bar9/FPS:.2f}s, dur={tl.seconds:.2f}s)")
    else:
        default_bgm, _ = pro_audio.ensure_mixkit_assets(MIXKIT_DIR)
        raw_bed = st.music_cut(
            str(default_bgm),
            [(0, 4.0430), (997, 92.6584)],
            seconds=tl.seconds,
            fps=FPS,
            overlap=0.025,
        )

    # Subtle, musical 83-100 ms breath dips right before One-Tap Sync & Bar 9 Karaoke Drop
    bed = pro_audio.apply_breath_drops(
        raw_bed,
        FPS,
        drops=[
            (tl.f_t3_start, tl.f_t3_hit, 0.24),
            (tl.f_t5_start, tl.f_bar9, 0.22),
        ],
    )

    f_t1_hit = tl.f_t1_start + 7
    f_t2_hit = tl.f_t2_start + 5
    f_t2b_hit = tl.f_t2b_start + 5
    f_prism_hit = tl.f_t4_wipe_start + 18
    f_maps_dock = tl.f_maps + 46
    f_resize_grip = tl.f_t2b_end + 14
    f_bezel_snap = tl.f_act5c + 34

    if sfx_pack == "elevenlabs":
        clips = pro_audio.prepare_elevenlabs_sfx(ELEVENLABS_SFX_DIR, work_dir / "elevenlabs_sfx")
        c_path = lambda k: str(clips[k][0])
        c_hit = lambda k: clips[k][1]
        c_dur = lambda k: clips[k][2]

        # 23 restrained bespoke ElevenLabs studio SFX cues (~0.80-0.84 events/sec; ZERO SFX on End Mark!)
        cues = [
            st.Cue(c_path("tap_soft"), 10, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -13.2, "Spotify pill snaps in (el-tap-soft)", pan=-0.28),
            st.Cue(c_path("tap_soft"), 29, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -13.5, "Apple Music pill snaps in (el-tap-soft)", pan=0.28),
            st.Cue(c_path("tap_soft"), 48, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -13.0, "Tidal & Local pills lock (el-tap-soft)", pan=0.0),
            st.Cue(c_path("whoosh_fast"), f_t1_hit, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.8, "fx.split + 2.5D Android phone arrival (el-whoosh-fast)", pan=-0.18),
            st.Cue(c_path("whoosh_short"), tl.f_maps, c_hit("whoosh_short"), 0.0, c_dur("whoosh_short"), -10.8, "Macro 1.16x punch-in on Maps (el-whoosh-short)", pan=-0.20),
            st.Cue(c_path("tap_soft"), f_maps_dock, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.8, "Slim lyric strip docks below Maps banner (el-tap-soft)", pan=-0.22),
            st.Cue(c_path("whoosh_fast"), f_t2_hit, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.6, "fx.bands shifts phone Left->Right (el-whoosh-fast)", pan=0.30),
            st.Cue(c_path("tap_soft"), tl.f_yt_flip, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -11.8, "Live player flips to YouTube Music (el-tap-soft)", pan=0.32),
            st.Cue(c_path("whoosh_short"), f_t2b_hit, c_hit("whoosh_short"), 0.0, c_dur("whoosh_short"), -10.6, "Elastic pull into Free-Form Resize (el-whoosh-short)", pan=-0.22),
            st.Cue(c_path("tap_soft"), f_resize_grip, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.4, "Corner resize handle engages (el-tap-soft)", pan=-0.24),
            st.Cue(c_path("whoosh_fast"), tl.f_act2b, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -10.4, "Window Configs — Styling cards eject (el-whoosh-fast)", pan=0.26),
            st.Cue(c_path("tap_soft"), tl.f_vis, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.0, "Window Configs — Element Visibilities (el-tap-soft)", pan=0.24),
            st.Cue(c_path("tap_soft"), tl.f_trans, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -12.0, "Window Configs — Translation Settings (el-tap-soft)", pan=0.24),
            st.Cue(c_path("tap_soft"), tl.f_trans + 26, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -13.0, "Translation Side-by-side toggle (el-tap-soft)", pan=0.26),
            st.Cue(c_path("whoosh_fast"), tl.f_t3_hit, c_hit("whoosh_fast"), 0.0, c_dur("whoosh_fast"), -9.4, "Vertical whip polarity slam into One-Tap Sync (el-whoosh-fast)", pan=0.0),
            st.Cue(c_path("sync_lock"), tl.f_sync_snap, c_hit("sync_lock"), 0.0, c_dur("sync_lock"), -9.0, "+0.4s emerald shockwave beat lock (el-sync-lock)", pan=0.0),
            st.Cue(c_path("tap_soft"), tl.f_studio_ver, c_hit("tap_soft"), 0.0, c_dur("tap_soft"), -11.6, "Studio Version ✓ locked (el-tap-soft)", pan=0.28),
            st.Cue(c_path("prism_beam_lr"), f_prism_hit, c_hit("prism_beam_lr"), 0.0, c_dur("prism_beam_lr"), -9.2, "Playhead-to-Prism L->R optical sweep (el-prism-beam panned)", pan=0.0),
            st.Cue(c_path("ink_burst"), tl.f_kr_morph, c_hit("ink_burst"), 0.0, c_dur("ink_burst"), -10.2, "Chromatic fx.Transfer ink burst JP->KR (el-ink-burst)", pan=0.0),
            st.Cue(c_path("drop_impact"), tl.f_bar9, c_hit("drop_impact"), 0.0, c_dur("drop_impact"), -8.6, "Karaoke Stage cellular eruption on Bar 9 Drop (el-drop-impact)", pan=0.0),
            st.Cue(c_path("shutter_snap"), tl.f_word_aha, c_hit("shutter_snap"), 0.0, c_dur("shutter_snap"), -10.4, "1.16x macro punch into Word-by-word Karaoke (el-shutter-snap)", pan=0.0),
            st.Cue(c_path("whoosh_short"), tl.f_act5c + 4, c_hit("whoosh_short"), 0.0, c_dur("whoosh_short"), -10.6, "Shrink-into-bezel Landscape Phone dolly-out (el-whoosh-short)", pan=0.0),
            st.Cue(c_path("shutter_snap"), f_bezel_snap, c_hit("shutter_snap"), 0.0, c_dur("shutter_snap"), -10.6, "Titanium bezel lock settled on desk (el-shutter-snap)", pan=0.0),
            # Closing End Mark (f_finale_land..total_frames): 100% MUSIC ONLY — zero SFX!
        ]
    else:
        _, sfx_dir = pro_audio.ensure_mixkit_assets(MIXKIT_DIR)
        clips = pro_audio.prepare_mixkit_sfx(sfx_dir, work_dir / "mixkit_sfx")
        c_path = lambda k: str(clips[k][0])
        c_hit = lambda k: clips[k][1]
        c_dur = lambda k: clips[k][2]

        cues = [
            st.Cue(c_path("switch_tap"), 10, c_hit("switch_tap"), 0.0, c_dur("switch_tap"), -13.0, "Spotify pill snaps in (Mixkit 2585)", pan=-0.28),
            st.Cue(c_path("switch_quick"), 30, c_hit("switch_quick"), 0.0, c_dur("switch_quick"), -13.2, "Apple Music pill snaps in (Mixkit 2582)", pan=0.28),
            st.Cue(c_path("ui_select"), 50, c_hit("ui_select"), 0.0, c_dur("ui_select"), -12.8, "Tidal & Local pills lock (Mixkit 1109)", pan=0.0),
            st.Cue(c_path("air_zoom"), f_t1_hit, c_hit("air_zoom"), 0.0, c_dur("air_zoom"), -9.6, "fx.split + 2.5D Android phone arrival (Mixkit 2608)", pan=-0.18),
            st.Cue(c_path("shutter_click"), tl.f_maps, c_hit("shutter_click"), 0.0, c_dur("shutter_click"), -11.4, "Macro 1.16x punch-in on Maps (Mixkit 1133)", pan=-0.20),
            st.Cue(c_path("switch_tap"), f_maps_dock, c_hit("switch_tap"), 0.0, c_dur("switch_tap"), -12.8, "Slim lyric strip docks below Maps banner (Mixkit 2585)", pan=-0.22),
            st.Cue(c_path("fast_swoosh"), f_t2_hit, c_hit("fast_swoosh"), 0.0, c_dur("fast_swoosh"), -9.8, "fx.bands shifts phone Left->Right (Mixkit 3115)", pan=0.30),
            st.Cue(c_path("ui_pop"), tl.f_yt_flip, c_hit("ui_pop"), 0.0, c_dur("ui_pop"), -11.6, "Live player flips to YouTube Music (Mixkit 2356)", pan=0.32),
            st.Cue(c_path("small_sweep"), f_t2b_hit, c_hit("small_sweep"), 0.0, c_dur("small_sweep"), -10.8, "Elastic pull into Free-Form Resize (Mixkit 166)", pan=-0.22),
            st.Cue(c_path("switch_quick"), f_resize_grip, c_hit("switch_quick"), 0.0, c_dur("switch_quick"), -12.2, "Corner resize handle engages (Mixkit 2582)", pan=-0.24),
            st.Cue(c_path("shutter_hard"), tl.f_act2b, c_hit("shutter_hard"), 0.0, c_dur("shutter_hard"), -10.8, "Window Configs — Styling cards eject (Mixkit 1430)", pan=0.26),
            st.Cue(c_path("switch_tap"), tl.f_vis, c_hit("switch_tap"), 0.0, c_dur("switch_tap"), -11.8, "Window Configs — Element Visibilities (Mixkit 2585)", pan=0.24),
            st.Cue(c_path("switch_quick"), tl.f_trans, c_hit("switch_quick"), 0.0, c_dur("switch_quick"), -11.8, "Window Configs — Translation Settings (Mixkit 2582)", pan=0.24),
            st.Cue(c_path("future_bass"), tl.f_t3_hit, c_hit("future_bass"), 0.0, c_dur("future_bass"), -9.2, "Vertical whip polarity slam into One-Tap Sync (Mixkit 2303)", pan=0.0),
            st.Cue(c_path("short_bass"), tl.f_sync_snap, c_hit("short_bass"), 0.0, c_dur("short_bass"), -9.6, "+0.4s emerald shockwave beat lock (Mixkit 2299)", pan=0.0),
            st.Cue(c_path("ui_pop"), tl.f_studio_ver, c_hit("ui_pop"), 0.0, c_dur("ui_pop"), -11.2, "Studio Version ✓ locked (Mixkit 2356)", pan=0.28),
            st.Cue(c_path("prism_sweep_lr"), f_prism_hit, c_hit("prism_sweep_lr"), 0.0, c_dur("prism_sweep_lr"), -9.2, "Playhead-to-Prism L->R laser sweep (Mixkit 175 panned)", pan=0.0),
            st.Cue(c_path("shutter_click"), tl.f_kr_morph, c_hit("shutter_click"), 0.0, c_dur("shutter_click"), -10.4, "Chromatic fx.Transfer ink burst JP->KR (Mixkit 1133)", pan=0.0),
            st.Cue(c_path("drop_impact"), tl.f_bar9, c_hit("drop_impact"), 0.0, c_dur("drop_impact"), -8.6, "Karaoke Stage cellular eruption on Bar 9 Drop (Mixkit 1143)", pan=0.0),
            st.Cue(c_path("shutter_hard"), tl.f_word_aha, c_hit("shutter_hard"), 0.0, c_dur("shutter_hard"), -10.4, "1.16x macro punch into Word-by-word Karaoke (Mixkit 1430)", pan=0.0),
            st.Cue(c_path("fast_whoosh"), tl.f_act5c + 6, c_hit("fast_whoosh"), 0.0, c_dur("fast_whoosh"), -10.0, "Seamless shrink-into-bezel Landscape Phone dolly-out (Mixkit 1490)", pan=0.0),
        ]

    # Subtle sidechain ducking strictly under key hero hits (fast 10ms attack / 110ms release)
    ducks = [
        (f_t1_hit, 0.03, 0.11, 2.2),
        (f_t2_hit, 0.03, 0.10, 2.0),
        (tl.f_t3_hit, 0.03, 0.12, 2.6),
        (tl.f_sync_snap, 0.03, 0.11, 2.5),
        (f_prism_hit, 0.04, 0.14, 2.2),
        (tl.f_bar9, 0.03, 0.12, 3.0),
        (tl.f_word_aha, 0.03, 0.10, 2.0),
        (tl.f_act5c + 4, 0.03, 0.10, 2.0),
    ]
    return bed, cues, ducks


def save_hero_stills(tl: Timeline, out_dir: Path) -> list[Path]:
    stills_dir = out_dir / "stills"
    if stills_dir.exists():
        for old in stills_dir.glob("*.png"):
            old.unlink()
    stills_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, f in build_hero_stills(tl):
        rgb = scene(f / FPS, f)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        p = stills_dir / f"{name}.png"
        cv2.imwrite(str(p), bgr)
        paths.append(p)
        print(f"Saved still: {p} (frame {f}, {f/FPS:.2f}s)")
    return paths


def save_contact_sheet(tl: Timeline, movie_path: Path, out_path: Path, cols: int = 4, rows: int = 4) -> None:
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
        f"Floating Lyrics 01-launch V8 | {tl.title} | 1920x1080@60 | {tl.seconds:.2f}s",
        (pad + 4, 36),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.74,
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
    global TL, _SETTLED_FINALE_RGB
    parser = argparse.ArgumentParser(description="Build Floating Lyrics 01-launch Master Film V8")
    parser.add_argument("--preset", choices=list(PRESETS.keys()), default="option-b", help="Musical beat-grid preset (default: option-b UK Garage 128 BPM)")
    parser.add_argument("--sfx-pack", choices=["elevenlabs", "mixkit"], default=None, help="SFX pack (default: elevenlabs for V8 presets, mixkit for v7-mixkit)")
    parser.add_argument("--stills-only", action="store_true", help="Only render hero keyframe PNGs")
    parser.add_argument("--audio-only", action="store_true", help="Reuse existing picture-<revision>.mp4 and mix audio")
    parser.add_argument("--music", type=Path, default=None, help="Optional custom music track (.mp3/.wav/.flac)")
    parser.add_argument("--out-mp4", type=Path, default=None, help="Optional explicit output MP4 path")
    parser.add_argument("--copy-default", action="store_true", help="Also copy finished MP4 & edit.json as default out/floating-lyrics-launch-1080p60.mp4")
    parser.add_argument("--revision", default=None, help="Build revision tag (defaults to v8-<preset>)")
    args = parser.parse_args()

    TL = PRESETS[args.preset]
    _SETTLED_FINALE_RGB = None
    sfx_pack = args.sfx_pack or ("mixkit" if args.preset == "v7-mixkit" else "elevenlabs")
    revision = args.revision or f"v8-{args.preset}"

    out_dir = FILM_DIR / "out"
    audition_dir = out_dir / "audition"
    work_dir = FILM_DIR / "work"
    out_dir.mkdir(parents=True, exist_ok=True)
    audition_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    edit_manifest = build_edit_manifest(TL)
    edit_work_path = work_dir / f"edit-{revision}.json"
    edit_work_path.write_text(json.dumps(edit_manifest, indent=2) + "\n", encoding="utf-8")

    if args.stills_only:
        save_hero_stills(TL, out_dir)
        return

    cuts = sorted(set([
        TL.f_t1_start, TL.f_t1_end, TL.f_maps, TL.f_t2_start, TL.f_t2_end,
        TL.f_t2b_start, TL.f_t2b_end, TL.f_act2b, TL.f_vis, TL.f_trans,
        TL.f_t3_start, TL.f_t3_end, TL.f_t4_start, TL.f_t4_end, TL.f_kr_morph,
        TL.f_t5_start, TL.f_t5_end, TL.f_act5c, TL.f_t6_start, TL.f_t6_end,
    ]))

    pic_mp4 = work_dir / f"picture-{revision}.mp4"
    if not args.audio_only:
        if pic_mp4.exists():
            pic_mp4.unlink()
        print(f"Rendering {TL.title} picture ({TL.total_frames} frames @ 1920x1080 60fps Rec.709)...")
        st.render(
            scene,
            str(pic_mp4),
            TL.seconds,
            fps=FPS,
            cuts=cuts,
            samples=1,
            crf=16,
            threads=4,
        )
    elif not pic_mp4.exists():
        raise FileNotFoundError(f"Expected pre-rendered picture at {pic_mp4}")

    if args.out_mp4 is not None:
        final_mp4 = args.out_mp4
    elif args.preset == "v7-mixkit":
        final_mp4 = out_dir / TL.out_filename
    else:
        final_mp4 = audition_dir / TL.out_filename
    final_mp4.parent.mkdir(parents=True, exist_ok=True)
    if final_mp4.exists():
        final_mp4.unlink()

    cues_log = work_dir / f"cues-{revision}.json"
    if cues_log.exists():
        cues_log.unlink()

    bed, cues, ducks = build_audio_plan(TL, work_dir, sfx_pack=sfx_pack, custom_music=args.music)
    print(f"Mixing {TL.title} + {len(cues)} {sfx_pack} SFX cues (-14.2 LUFS target, music-only End Mark)...")
    st.finish(
        str(pic_mp4),
        str(final_mp4),
        TL.seconds,
        FPS,
        bed=bed,
        cues=cues,
        ducks=ducks,
        fade=0.30,
        lufs=-14.3,
        log=str(cues_log),
    )

    matches = st.sync_cues(str(final_mp4), cues, fps=FPS)
    matches_path = work_dir / f"matches-{revision}.json"
    matches_path.write_text(json.dumps(matches, indent=2), encoding="utf-8")
    print(f"Saved audio sync check: {matches_path}")

    cs_path = audition_dir / f"contact-sheet-{args.preset}.png" if args.preset != "v7-mixkit" else out_dir / "contact-sheet.png"
    save_contact_sheet(TL, final_mp4, cs_path)

    if args.copy_default:
        default_mp4 = out_dir / "floating-lyrics-launch-1080p60.mp4"
        shutil.copy2(final_mp4, default_mp4)
        shutil.copy2(cs_path, out_dir / "contact-sheet.png")
        (FILM_DIR / "edit.json").write_text(json.dumps(edit_manifest, indent=2) + "\n", encoding="utf-8")
        shutil.copy2(matches_path, work_dir / "matches.json")
        save_hero_stills(TL, out_dir)
        print(f"Copied default master: {default_mp4}")

    print(f"Build complete: {final_mp4}")


if __name__ == "__main__":
    main()
