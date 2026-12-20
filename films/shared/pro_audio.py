"""Pro Cinema Sound Design Engine (V6) — Real Studio-Miked CC0 Foley + Commercial Mix Bus.

Loads verified CC0 studio recordings from `films/01-launch/audio/downloads/v6/`
(BigSoundBank & Freesound CC0 from Cinetic Studio catalog.json), trims exact transients,
builds cinema risers, stereo L->R motion pans, breath/mute-drops before major slams,
and tight low-end sub-punches (ZERO amateur pure sine beeps or cheesy synth chimes!).
"""

from __future__ import annotations

import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

RATE = 48000


def _decode_stereo(path: Path) -> np.ndarray:
    """Decode any WAV/MP3/OGG to float32 stereo 48 kHz ndarray of shape (N, 2)."""
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(RATE), "-"],
        capture_output=True,
        check=True,
    )
    return np.frombuffer(p.stdout, dtype=np.float32).reshape(-1, 2).copy()


def _write_wav(path: Path, stereo: np.ndarray, peak_target: float = 0.90) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(stereo)))
    if peak > 1e-6:
        stereo = stereo * (peak_target / peak)
    pcm = np.rint(stereo.clip(-1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(RATE)
        wf.writeframes(pcm.tobytes())
    return path


def _highpass(sig: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    nyq = RATE * 0.5
    sos = butter(order, max(20.0, cutoff) / nyq, btype="highpass", output="sos")
    return sosfiltfilt(sos, sig, axis=0)


def _lowpass(sig: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    nyq = RATE * 0.5
    sos = butter(order, min(nyq - 300.0, cutoff) / nyq, btype="lowpass", output="sos")
    return sosfiltfilt(sos, sig, axis=0)


def _bandpass(sig: np.ndarray, lo: float, hi: float, order: int = 3) -> np.ndarray:
    nyq = RATE * 0.5
    sos = butter(order, [max(20.0, lo) / nyq, min(nyq - 300.0, hi) / nyq], btype="bandpass", output="sos")
    return sosfiltfilt(sos, sig, axis=0)


def _fade(sig: np.ndarray, fade_in_ms: float = 4.0, fade_out_ms: float = 18.0) -> np.ndarray:
    out = sig.copy()
    fi = min(len(out) // 3, int(RATE * fade_in_ms / 1000.0))
    fo = min(len(out) // 2, int(RATE * fade_out_ms / 1000.0))
    if fi > 1:
        out[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        out[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return out


def _sub_punch(dur: float = 0.24, f_start: float = 62.0, f_end: float = 31.0) -> np.ndarray:
    """Tight, physical cinema sub-impact (55->31 Hz damped body, zero tonal beep)."""
    n = int(RATE * dur)
    t = np.linspace(0.0, dur, n, endpoint=False, dtype=np.float32)
    freq = f_end + (f_start - f_end) * np.exp(-t * 28.0)
    phase = 2.0 * np.pi * np.cumsum(freq) / RATE
    env = np.minimum(1.0, t / 0.004) * np.exp(-t * 14.5)
    sub = np.sin(phase) * env
    return np.column_stack([sub, sub]).astype(np.float32)


def _slice_around_peak(sig: np.ndarray, pre_ms: float, post_ms: float, search_start_s: float = 0.0, search_end_s: float | None = None) -> tuple[np.ndarray, float]:
    """Slice cleanly around the sharpest transient peak inside [search_start_s, search_end_s].
    Returns (sliced_stereo, hit_ms_inside_slice)."""
    i0 = int(search_start_s * RATE)
    i1 = len(sig) if search_end_s is None else min(len(sig), int(search_end_s * RATE))
    mono = np.abs(sig[i0:i1]).mean(axis=1)
    pk = i0 + int(np.argmax(mono))
    pre = int(RATE * pre_ms / 1000.0)
    post = int(RATE * post_ms / 1000.0)
    s0 = max(0, pk - pre)
    s1 = min(len(sig), pk + post)
    hit_ms = (pk - s0) * 1000.0 / RATE
    return _fade(sig[s0:s1], fade_in_ms=3.0, fade_out_ms=min(25.0, post_ms * 0.35)), hit_ms


def prepare_pro_foley(downloads_v6_dir: Path, out_dir: Path) -> dict[str, tuple[Path, float]]:
    """Extract and master real CC0 studio-recorded foley clips into 48 kHz stereo WAVs.
    Returns {clip_name: (wav_path, hit_ms)}."""
    out_dir.mkdir(parents=True, exist_ok=True)
    clips: dict[str, tuple[Path, float]] = {}

    # 1. Real studio air pass (BigSoundBank whoosh-7-s1800)
    w7 = _decode_stereo(downloads_v6_dir / "bsb-whoosh7-1800.wav")
    w7_s, w7_hit = _slice_around_peak(_highpass(w7, 70.0), pre_ms=260.0, post_ms=360.0)
    clips["whoosh_pass"] = (_write_wav(out_dir / "whoosh_pass.wav", w7_s), w7_hit)

    # 2. Reversed real air pass (BigSoundBank whoosh-8-s1801 -> tight pre-cut suction riser!)
    w8 = _decode_stereo(downloads_v6_dir / "bsb-whoosh8-1801.wav")
    w8_s, _ = _slice_around_peak(_highpass(w8, 90.0), pre_ms=260.0, post_ms=340.0)
    w8_rev = _fade(w8_s[::-1].copy(), fade_in_ms=40.0, fade_out_ms=8.0)
    rev_hit = (len(w8_rev) / RATE * 1000.0) - 20.0
    clips["whoosh_rev"] = (_write_wav(out_dir / "whoosh_rev.wav", w8_rev), rev_hit)

    # 3. Visceral hydraulic sub-riser (reversed metro brakes/motor bsb-metro-3043 -> 1.15s tension suck into drop!)
    metro = _decode_stereo(downloads_v6_dir / "bsb-metro-3043.wav")
    # Take resonant motor/air braking sweep near 97.5..99.2s, reverse & shape into rising cinema swell
    m_i0, m_i1 = int(97.8 * RATE), int(99.1 * RATE)
    m_seg = metro[m_i0:m_i1][::-1].copy()
    m_seg = _bandpass(m_seg, 65.0, 2600.0, order=3)
    t_m = np.linspace(0.0, 1.0, len(m_seg), dtype=np.float32)
    m_env = (t_m ** 2.1) * np.minimum(1.0, (1.0 - t_m) / 0.025)
    m_seg = m_seg * m_env[:, None]
    clips["metro_sub_riser"] = (_write_wav(out_dir / "metro_sub_riser.wav", m_seg), (len(m_seg) / RATE * 1000.0) - 30.0)

    # 4. Real Apple Magic Mouse click (BigSoundBank apple-magic-mouse-single-click-s1742)
    mm = _decode_stereo(downloads_v6_dir / "bsb-magic-mouse-1742.wav")
    mm_s, mm_hit = _slice_around_peak(_highpass(mm, 140.0), pre_ms=12.0, post_ms=95.0)
    clips["magic_click"] = (_write_wav(out_dir / "magic_click.wav", mm_s), mm_hit)

    # 5. Crisp mechanical pen click detent (BigSoundBank pen-click-s0613)
    pen = _decode_stereo(downloads_v6_dir / "bsb-pen-click-0613.wav")
    pen_s, pen_hit = _slice_around_peak(_highpass(pen, 180.0), pre_ms=10.0, post_ms=110.0, search_start_s=0.0, search_end_s=2.5)
    clips["pen_detent"] = (_write_wav(out_dir / "pen_detent.wav", pen_s), pen_hit)

    # 6. Analog camera shutter gate snap (Freesound CC0 515652 by Kinoton)
    sh = _decode_stereo(downloads_v6_dir / "fs-515652.mp3")
    sh_s, sh_hit = _slice_around_peak(_highpass(sh, 120.0), pre_ms=16.0, post_ms=220.0)
    clips["shutter_snap"] = (_write_wav(out_dir / "shutter_snap.wav", sh_s), sh_hit)

    # 7. Mechanical winder ratchet ticks (BigSoundBank winder-7-s2668 — for corner resize drag & sliders!)
    wd = _decode_stereo(downloads_v6_dir / "bsb-winder-2668.wav")
    wd_s = _fade(_highpass(wd[int(0.18 * RATE) : int(1.08 * RATE)], 420.0), fade_in_ms=25.0, fade_out_ms=65.0)
    clips["winder_ratchet"] = (_write_wav(out_dir / "winder_ratchet.wav", wd_s), 80.0)

    # 8. Mechanical stopwatch ticking (Freesound CC0 674234 by Kevin.Gamble.Audio — for "Off-beat lyrics?")
    sw = _decode_stereo(downloads_v6_dir / "fs-674234.mp3")
    sw_s = _fade(_bandpass(sw[int(1.20 * RATE) : int(2.45 * RATE)], 900.0, 9000.0), fade_in_ms=20.0, fade_out_ms=35.0)
    clips["stopwatch_ticks"] = (_write_wav(out_dir / "stopwatch_ticks.wav", sw_s), 50.0)

    # 9. Resonant glass & metal foley panned L -> R across stereo field (Freesound CC0 185596 by qubodup!)
    gm = _decode_stereo(downloads_v6_dir / "fs-185596.mp3")
    # Locate bright resonant glass ring segment around 151.8..153.2s (near its peak)
    gm_seg, _ = _slice_around_peak(_highpass(gm, 1400.0), pre_ms=220.0, post_ms=820.0, search_start_s=150.0, search_end_s=155.0)
    # Smooth stereo L -> R motion pan following the vertical emerald glass-prism beam!
    u = np.linspace(0.0, 1.0, len(gm_seg), dtype=np.float32)
    mono_gm = gm_seg.mean(axis=1)
    pan_r = np.sin(u * (np.pi * 0.5))
    pan_l = np.cos(u * (np.pi * 0.5))
    gm_panned = np.column_stack([mono_gm * pan_l, mono_gm * pan_r])
    gm_panned = _fade(gm_panned, fade_in_ms=45.0, fade_out_ms=140.0)
    clips["prism_glass_sweep"] = (_write_wav(out_dir / "prism_glass_sweep.wav", gm_panned), 240.0)

    # 10. Torn paper seam crack (BigSoundBank torn-paper-8-s3245 — layered on fx.split opening!)
    tp = _decode_stereo(downloads_v6_dir / "bsb-torn-paper-3245.wav")
    tp_s, tp_hit = _slice_around_peak(_highpass(tp, 220.0), pre_ms=140.0, post_ms=260.0)
    clips["paper_tear"] = (_write_wav(out_dir / "paper_tear.wav", tp_s), tp_hit)

    # 11. Cinema impact slam: real recorded slate clapper (Freesound CC0 91292) + damped 62->31 Hz cinema sub-punch!
    cl = _decode_stereo(downloads_v6_dir / "fs-91292.mp3")
    cl_s, cl_hit = _slice_around_peak(_highpass(cl, 110.0), pre_ms=14.0, post_ms=340.0, search_start_s=6.5, search_end_s=8.0)
    cl_norm = cl_s / (float(np.max(np.abs(cl_s))) + 1e-6)
    sub = _sub_punch(dur=0.28, f_start=62.0, f_end=31.0)
    slam = np.zeros((max(len(cl_norm), len(sub) + int(cl_hit * RATE / 1000.0)), 2), dtype=np.float32)
    slam[: len(cl_norm)] += cl_norm * 0.65
    si = int(cl_hit * RATE / 1000.0)
    slam[si : si + len(sub)] += sub * 0.85
    clips["cinema_slam"] = (_write_wav(out_dir / "cinema_slam.wav", _fade(slam, fade_in_ms=2.0, fade_out_ms=35.0)), cl_hit)

    # 12. Crisp lock detent: real Magic Mouse + subtle high glass ping from qubodup glass foley (NO sine beep!)
    gm_ping, gp_hit = _slice_around_peak(_bandpass(gm, 2400.0, 9500.0), pre_ms=10.0, post_ms=260.0, search_start_s=151.0, search_end_s=154.0)
    gm_ping = gm_ping / (float(np.max(np.abs(gm_ping))) + 1e-6)
    mm_norm = mm_s / (float(np.max(np.abs(mm_s))) + 1e-6)
    lock_len = max(len(gm_ping), len(mm_norm) + 200)
    lock = np.zeros((lock_len, 2), dtype=np.float32)
    lock[: len(mm_norm)] += mm_norm * 0.82
    lock[: len(gm_ping)] += gm_ping * 0.55
    clips["tactile_lock"] = (_write_wav(out_dir / "tactile_lock.wav", _fade(lock, fade_in_ms=2.0, fade_out_ms=45.0)), mm_hit)

    return clips


def apply_breath_drops(
    bed: np.ndarray,
    fps: int,
    drops: list[tuple[int, int, float]],
) -> np.ndarray:
    """Carve razor-sharp commercial breath/mute-drops right before major visual slams.
    Each item is (frame_start, frame_end, floor_gain) where floor_gain=0.05 is near-silence (-26 dB)
    or 0.18 is a tight ducked dip (-15 dB), with fast 12ms attack and instantaneous 8ms slam release."""
    out = bed.copy()
    n = len(out)
    for f0, f1, floor in drops:
        i0 = max(0, round(f0 * RATE / fps))
        i1 = min(n, round(f1 * RATE / fps))
        if i1 <= i0:
            continue
        atk = min((i1 - i0) // 3, int(RATE * 0.014))
        rel = min((i1 - i0) // 4, int(RATE * 0.010))
        env = np.full(i1 - i0, floor, dtype=np.float32)
        if atk > 1:
            env[:atk] = np.linspace(1.0, floor, atk, dtype=np.float32)
        if rel > 1:
            env[-rel:] = np.linspace(floor, 1.0, rel, dtype=np.float32)
        # Apply low-pass muffled feel inside the dip + gain drop for true cinema breath!
        seg_lp = _lowpass(out[i0:i1], 320.0, order=2)
        dry_mix = ((env - floor) / max(1e-4, 1.0 - floor))[:, None]
        out[i0:i1] = (out[i0:i1] * dry_mix + seg_lp * (1.0 - dry_mix)) * env[:, None]
    return out
