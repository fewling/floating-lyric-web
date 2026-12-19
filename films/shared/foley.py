"""Studio-grade procedural foley generator (48 kHz stereo WAV) for Apple/Linear-grade sound design.

Synthesizes restrained, non-gamey tactile audio cues using filtered air noise,
damped physical-modeled hardware micro-clicks, and warm harmonic shimmers.
100% original procedural audio — zero external rights required.
"""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

RATE = 48000


def _write_wav(path: Path, stereo: np.ndarray) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(stereo)))
    if peak > 1e-6:
        stereo = stereo * (0.88 / peak)
    pcm = np.rint(stereo.clip(-1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(RATE)
        wf.writeframes(pcm.tobytes())
    return path


def _bandpass(sig: np.ndarray, lo: float, hi: float, order: int = 3) -> np.ndarray:
    nyq = RATE * 0.5
    sos = butter(order, [max(20.0, lo) / nyq, min(nyq - 200.0, hi) / nyq], btype="bandpass", output="sos")
    return sosfiltfilt(sos, sig, axis=0)


def _lowpass(sig: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    nyq = RATE * 0.5
    sos = butter(order, min(nyq - 200.0, cutoff) / nyq, btype="lowpass", output="sos")
    return sosfiltfilt(sos, sig, axis=0)


def generate_studio_foley(out_dir: Path) -> dict[str, Path]:
    """Generate all studio foley WAVs deterministically and return {name: Path}."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026)
    files: dict[str, Path] = {}

    # 1. Velvet air whoosh (for fx.split / fx.bands / fx.stamp passes)
    # Peak centered cleanly at t = 0.22s (hit_ms = 220)
    dur = 0.52
    n = int(RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = rng.normal(0.0, 1.0, (n, 2))
    # Smooth asymmetric air envelope peaking at 0.22s
    env = np.exp(-0.5 * ((t - 0.22) / np.where(t < 0.22, 0.065, 0.115)) ** 2)
    low_air = _bandpass(noise, 140, 780, order=3) * env[:, None]
    mid_air = _bandpass(noise, 650, 2600, order=3) * (env ** 1.35)[:, None]
    # Subtle stereo width via tiny 1.5ms decorrelation
    whoosh = low_air * 0.85 + mid_air * 0.45
    whoosh[:, 1] = np.roll(whoosh[:, 1], 48)
    files["air_whoosh"] = _write_wav(out_dir / "air_whoosh.wav", whoosh)

    # 2. Crisp quick air slice (for fx.bands sharp dark->light snap, peak at 110ms)
    dur = 0.30
    n = int(RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = rng.normal(0.0, 1.0, (n, 2))
    env = np.exp(-0.5 * ((t - 0.11) / np.where(t < 0.11, 0.028, 0.058)) ** 2)
    slice_s = (_bandpass(noise, 300, 3800, order=3) * env[:, None]) + (
        _lowpass(noise, 240, order=2) * (env ** 2)[:, None] * 0.9
    )
    files["band_slice"] = _write_wav(out_dir / "band_slice.wav", slice_s)

    # 3. Tactile Apple-taptic hardware micro-click (peak at 4ms)
    dur = 0.075
    n = int(RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    body = (
        np.sin(2 * np.pi * 185 * t * np.exp(-t * 24)) * np.exp(-t * 95) * 0.85
        + np.sin(2 * np.pi * 1650 * t) * np.exp(-t * 280) * 0.45
        + np.sin(2 * np.pi * 3400 * t) * np.exp(-t * 460) * 0.22
    )
    tap_noise = _bandpass(rng.normal(0, 1, (n, 1)), 900, 4800, order=2)[:, 0] * np.exp(-t * 320) * 0.35
    mono = body + tap_noise
    files["taptic_click"] = _write_wav(out_dir / "taptic_click.wav", np.column_stack([mono, mono]))

    # 4. Crisp sync lock double-detent + warm glassy harmonic ping (hit at 5ms)
    dur = 0.36
    n = int(RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    click = np.sin(2 * np.pi * 240 * t) * np.exp(-t * 140) * 0.7
    chime = (
        np.sin(2 * np.pi * 880 * t) * np.exp(-t * 14) * 0.42
        + np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 17) * 0.28
        + np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 24) * 0.14
    ) * np.minimum(1.0, t / 0.005)
    L = click + chime
    R = click + chime * 0.96 + np.sin(2 * np.pi * 1321.0 * t) * np.exp(-t * 17) * 0.06
    files["sync_lock"] = _write_wav(out_dir / "sync_lock.wav", np.column_stack([L, R]))

    # 5. Organic ink-shimmer dust (for fx.Transfer pronunciation & translation bloom, peak at 180ms)
    dur = 0.65
    n = int(RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    noise = rng.normal(0, 1, (n, 2))
    env = np.exp(-0.5 * ((t - 0.18) / np.where(t < 0.18, 0.07, 0.17)) ** 2)
    air = _bandpass(noise, 1800, 6200, order=3) * env[:, None] * 0.42
    # Warm major-9th crystalline shimmer (F#5, C#6, G#6)
    shimmer_l = (
        np.sin(2 * np.pi * 739.99 * t) * 0.26
        + np.sin(2 * np.pi * 1108.73 * t) * 0.18
        + np.sin(2 * np.pi * 1661.22 * t) * 0.10
    ) * (env ** 1.1)
    shimmer_r = (
        np.sin(2 * np.pi * 741.5 * t) * 0.26
        + np.sin(2 * np.pi * 1110.2 * t) * 0.18
        + np.sin(2 * np.pi * 1659.8 * t) * 0.10
    ) * (env ** 1.1)
    files["ink_shimmer"] = _write_wav(out_dir / "ink_shimmer.wav", air + np.column_stack([shimmer_l, shimmer_r]))

    # 6. Deep sub-bass bloom + cinematic glass swell (for fx.Front Stage Eruption into chorus drop, peak at 420ms)
    dur = 0.90
    n = int(RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    rise = np.where(t < 0.42, (t / 0.42) ** 2.2, np.exp(-(t - 0.42) * 5.8))
    # Sub sweep from 46 Hz -> 72 Hz -> 52 Hz
    freq = np.where(t < 0.42, 46.0 + 26.0 * (t / 0.42), 72.0 * np.exp(-(t - 0.42) * 1.4))
    phase = 2 * np.pi * np.cumsum(freq) / RATE
    sub = np.sin(phase) * rise * 0.72
    air = _bandpass(rng.normal(0, 1, (n, 2)), 420, 3400, order=3) * (rise ** 1.4)[:, None] * 0.42
    chord_env = np.where(t >= 0.40, np.minimum(1.0, (t - 0.40) / 0.03) * np.exp(-(t - 0.40) * 4.5), 0.0)
    chord_l = (np.sin(2 * np.pi * 523.25 * t) * 0.20 + np.sin(2 * np.pi * 783.99 * t) * 0.16) * chord_env
    chord_r = (np.sin(2 * np.pi * 524.5 * t) * 0.20 + np.sin(2 * np.pi * 987.77 * t) * 0.15) * chord_env
    files["stage_bloom"] = _write_wav(
        out_dir / "stage_bloom.wav",
        np.column_stack([sub + chord_l, sub + chord_r]) + air,
    )

    # 7. Finale sculptural glass resolve chord (peak at 12ms)
    dur = 0.95
    n = int(RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    attack = np.minimum(1.0, t / 0.012)
    env = attack * np.exp(-t * 3.8)
    f_l = (
        np.sin(2 * np.pi * 392.00 * t) * 0.34
        + np.sin(2 * np.pi * 587.33 * t) * 0.24
        + np.sin(2 * np.pi * 987.77 * t) * 0.14
        + np.sin(2 * np.pi * 1174.66 * t) * 0.08
    ) * env
    f_r = (
        np.sin(2 * np.pi * 392.8 * t) * 0.34
        + np.sin(2 * np.pi * 586.5 * t) * 0.24
        + np.sin(2 * np.pi * 989.1 * t) * 0.14
        + np.sin(2 * np.pi * 1479.98 * t) * 0.07
    ) * env
    files["finale_resolve"] = _write_wav(out_dir / "finale_resolve.wav", np.column_stack([f_l, f_r]))

    # 8. Luminous glass-prism scan sweep (for Beat 4A live Japanese prism sweep, stereo L->R pan, peak at 340ms)
    dur = 0.92
    n = int(RATE * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    env = np.exp(-0.5 * ((t - 0.34) / np.where(t < 0.34, 0.16, 0.24)) ** 2)
    air = _bandpass(rng.normal(0, 1, (n, 2)), 1400, 5600, order=3) * env[:, None] * 0.35
    # Rising crystalline harmonic sweep (E5 -> B5 -> F#6 -> C#7) moving left -> right
    pan_r = np.clip(0.20 + 0.72 * (t / dur), 0.1, 0.95)
    pan_l = np.sqrt(1.0 - pan_r ** 2)
    tone = (
        np.sin(2 * np.pi * (659.25 + 90.0 * (t / dur)) * t) * 0.26
        + np.sin(2 * np.pi * (987.77 + 120.0 * (t / dur)) * t) * 0.18
        + np.sin(2 * np.pi * 1479.98 * t) * 0.12
    ) * env
    prism = air + np.column_stack([tone * pan_l, tone * pan_r])
    files["prism_sweep"] = _write_wav(out_dir / "prism_sweep.wav", prism)

    return files
