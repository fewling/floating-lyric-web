"""Commercial Studio Sound Design Engine (V8) — ElevenLabs Music v2.5 + Bespoke SFX & Mixkit Fallback.

Grounded in Cinetic's measured Apple/Linear launch-film rules (`sound-design.md`):
  - ZERO raw field-mic recordings (no BigSoundBank/Freesound room foley) and ZERO
    synthetic Python sine chimes.
  - Supports both the bespoke ElevenLabs Sound Effects v3 pack (`prepare_elevenlabs_sfx`)
    and the verified Mixkit Commercial SFX fallback (`prepare_mixkit_sfx`).
  - Every UI transient decays cleanly within 60-150 ms (-30 dB); sweeps stay under
    340 ms; peak onset (`hit_ms`) is measured sample-accurately on every clip so the
    attack lands dead-on the visual event frame.
  - Gentle, musical 70-110 ms breath dips before major visual slams (never harsh
    digital clipping or abrupt mute stutters).
  - Unbroken native-master BGM loader (`load_unbroken_bgm`) with zero mid-track splices,
    plus clean `--music <path>` loader for arbitrary custom tracks.
"""

from __future__ import annotations

import subprocess
import urllib.request
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

RATE = 48000

# Verified Mixkit Stock Music & SFX Free License (commercial, no attribution required)
MIXKIT_BGM_DEFAULT = (
    "mixkit-58-sophisticated.mp3",
    "https://assets.mixkit.co/music/58/58.mp3",
)

MIXKIT_SFX_MANIFEST: dict[str, tuple[str, str]] = {
    "switch_tap": ("mx-2585-switch-tap.mp3", "https://assets.mixkit.co/active_storage/sfx/2585/2585-preview.mp3"),
    "switch_quick": ("mx-2582-switch-click-quick.mp3", "https://assets.mixkit.co/active_storage/sfx/2582/2582-preview.mp3"),
    "ui_select": ("mx-1109-ui-select-click.mp3", "https://assets.mixkit.co/active_storage/sfx/1109/1109-preview.mp3"),
    "ui_pop": ("mx-2356-ui-popup-dry.mp3", "https://assets.mixkit.co/active_storage/sfx/2356/2356-preview.mp3"),
    "shutter_click": ("mx-1133-shutter-click.mp3", "https://assets.mixkit.co/active_storage/sfx/1133/1133-preview.mp3"),
    "shutter_hard": ("mx-1430-shutter-hard-click.mp3", "https://assets.mixkit.co/active_storage/sfx/1430/1430-preview.mp3"),
    "fast_swoosh": ("mx-3115-fast-transitions-swoosh.mp3", "https://assets.mixkit.co/active_storage/sfx/3115/3115-preview.mp3"),
    "air_zoom": ("mx-2608-air-zoom-vacuum.mp3", "https://assets.mixkit.co/active_storage/sfx/2608/2608-preview.mp3"),
    "fast_whoosh": ("mx-1490-fast-whoosh-transition.mp3", "https://assets.mixkit.co/active_storage/sfx/1490/1490-preview.mp3"),
    "small_sweep": ("mx-166-fast-small-sweep.mp3", "https://assets.mixkit.co/active_storage/sfx/166/166-preview.mp3"),
    "short_sweep": ("mx-175-sweep-short.mp3", "https://assets.mixkit.co/active_storage/sfx/175/175-preview.mp3"),
    "short_bass": ("mx-2299-short-bass-hit.mp3", "https://assets.mixkit.co/active_storage/sfx/2299/2299-preview.mp3"),
    "future_bass": ("mx-2303-futuristic-bass-hit.mp3", "https://assets.mixkit.co/active_storage/sfx/2303/2303-preview.mp3"),
    "drop_impact": ("mx-1143-cinematic-whoosh-impact.mp3", "https://assets.mixkit.co/active_storage/sfx/1143/1143-preview.mp3"),
}


def _download_if_missing(url: str, dest: Path) -> Path:
    if dest.exists() and dest.stat().st_size > 1024:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        dest.write_bytes(resp.read())
    return dest


def ensure_mixkit_assets(mixkit_dir: Path) -> tuple[Path, Path]:
    """Ensure the default Mixkit BGM and all 14 Mixkit studio SFX are cached locally."""
    bgm_name, bgm_url = MIXKIT_BGM_DEFAULT
    bgm_path = _download_if_missing(bgm_url, mixkit_dir / bgm_name)
    sfx_dir = mixkit_dir / "sfx"
    for _, (fname, url) in MIXKIT_SFX_MANIFEST.items():
        _download_if_missing(url, sfx_dir / fname)
    return bgm_path, sfx_dir


def _decode_stereo(path: Path) -> np.ndarray:
    """Decode any WAV/MP3/FLAC/M4A to float32 stereo 48 kHz ndarray of shape (N, 2)."""
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(RATE), "-"],
        capture_output=True,
        check=True,
    )
    return np.frombuffer(p.stdout, dtype=np.float32).reshape(-1, 2).copy()


def _write_wav(path: Path, stereo: np.ndarray, peak_target: float = 0.90) -> tuple[Path, float]:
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
    return path, len(stereo) / RATE


def _highpass(sig: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    nyq = RATE * 0.5
    sos = butter(order, max(20.0, cutoff) / nyq, btype="highpass", output="sos")
    return sosfiltfilt(sos, sig, axis=0)


def _lowpass(sig: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    nyq = RATE * 0.5
    sos = butter(order, min(nyq - 300.0, cutoff) / nyq, btype="lowpass", output="sos")
    return sosfiltfilt(sos, sig, axis=0)


def _fade(sig: np.ndarray, fade_in_ms: float = 3.0, fade_out_ms: float = 20.0) -> np.ndarray:
    out = sig.copy()
    fi = min(len(out) // 3, int(RATE * fade_in_ms / 1000.0))
    fo = min(len(out) // 2, int(RATE * fade_out_ms / 1000.0))
    if fi > 1:
        out[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        out[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return out


def _slice_around_peak(
    sig: np.ndarray,
    pre_ms: float,
    post_ms: float,
    fade_in_ms: float = 4.0,
    fade_out_ms: float = 28.0,
) -> tuple[np.ndarray, float]:
    """Slice cleanly around the sharpest transient peak. Returns (stereo, hit_ms)."""
    mono = np.abs(sig).mean(axis=1)
    pk = int(np.argmax(mono))
    pre = int(RATE * pre_ms / 1000.0)
    post = int(RATE * post_ms / 1000.0)
    s0 = max(0, pk - pre)
    s1 = min(len(sig), pk + post)
    hit_ms = (pk - s0) * 1000.0 / RATE
    clipped = _fade(sig[s0:s1], fade_in_ms=fade_in_ms, fade_out_ms=min(fade_out_ms, post_ms * 0.55))
    return clipped, hit_ms


def _measure_decay_30db_ms(sig: np.ndarray, hit_ms: float) -> float:
    mono = np.abs(sig).mean(axis=1)
    pk = min(len(mono) - 1, int(hit_ms * RATE / 1000.0))
    pk_v = float(np.max(mono))
    if pk_v < 1e-6:
        return 0.0
    post = np.where(mono[pk:] > pk_v * 0.0316)[0]
    return (float(post[-1]) * 1000.0 / RATE) if len(post) else 0.0


def prepare_mixkit_sfx(sfx_dir: Path, out_dir: Path) -> dict[str, tuple[Path, float, float]]:
    """Trim and master 100% Mixkit commercial SFX strictly adhering to `sound-design.md`:
      - Dry UI clicks/taps decay within 60-180 ms (-30 dB)
      - Sweeps/transitions stay tightly under 350 ms
      - Hero bass/drop hits have clean, non-boomy studio tails
    Returns {clip_name: (wav_path, hit_ms, dur_s)}."""
    out_dir.mkdir(parents=True, exist_ok=True)
    clips: dict[str, tuple[Path, float, float]] = {}

    def _add(name: str, sig: np.ndarray, hit_ms: float) -> None:
        p, dur_s = _write_wav(out_dir / f"{name}.wav", sig)
        clips[name] = (p, hit_ms, dur_s)

    # ── 1. Ultra-dry commercial UI clicks & shutter transients (all <= 180 ms decay) ──
    for key, pre_ms, post_ms, hp_hz in [
        ("switch_tap", 6.0, 84.0, 120.0),      # mx-2585: ultra-dry 90ms tap
        ("switch_quick", 12.0, 118.0, 120.0),  # mx-2582: snappy 130ms switch click
        ("ui_select", 16.0, 144.0, 100.0),     # mx-1109: crisp 160ms UI select click
        ("ui_pop", 14.0, 146.0, 110.0),        # mx-2356: dry 160ms UI popup
        ("shutter_click", 40.0, 105.0, 110.0), # mx-1133: clean 145ms camera shutter click
        ("shutter_hard", 36.0, 140.0, 100.0),  # mx-1430: crisp 176ms hard shutter snap
    ]:
        raw = _decode_stereo(sfx_dir / MIXKIT_SFX_MANIFEST[key][0])
        seg, hit = _slice_around_peak(_highpass(raw, hp_hz), pre_ms=pre_ms, post_ms=post_ms, fade_in_ms=2.5, fade_out_ms=34.0)
        _add(key, seg, hit)

    # ── 2. Glossy commercial transition sweeps (strictly <= 340 ms) ──
    for key, pre_ms, post_ms, hp_hz in [
        ("fast_swoosh", 112.0, 168.0, 75.0),   # mx-3115: 280ms tight transition swoosh
        ("air_zoom", 195.0, 125.0, 65.0),      # mx-2608: 320ms sleek air zoom vacuum
        ("fast_whoosh", 215.0, 105.0, 75.0),   # mx-1490: 320ms razor-clean whoosh
        ("small_sweep", 155.0, 155.0, 90.0),   # mx-166:  310ms light small sweep
        ("short_sweep", 205.0, 95.0, 95.0),    # mx-175:  300ms short crisp sweep
    ]:
        raw = _decode_stereo(sfx_dir / MIXKIT_SFX_MANIFEST[key][0])
        seg, hit = _slice_around_peak(_highpass(raw, hp_hz), pre_ms=pre_ms, post_ms=post_ms, fade_in_ms=14.0, fade_out_ms=42.0)
        _add(key, seg, hit)

    # Smooth stereo L -> R panned sweep for the Playhead-to-Prism laser match-cut (based on mx-175)
    raw_175 = _decode_stereo(sfx_dir / MIXKIT_SFX_MANIFEST["short_sweep"][0])
    s175, h175 = _slice_around_peak(_highpass(raw_175, 160.0), pre_ms=225.0, post_ms=115.0, fade_in_ms=18.0, fade_out_ms=55.0)
    u = np.linspace(0.0, 1.0, len(s175), dtype=np.float32)
    mono_s = s175.mean(axis=1)
    panned = np.column_stack([mono_s * np.cos(u * np.pi * 0.5), mono_s * np.sin(u * np.pi * 0.5)])
    _add("prism_sweep_lr", panned, h175)

    # ── 3. Tight commercial bass / match-cut hits (tail shaped clean, zero muddy boom) ──
    for key, pre_ms, post_ms, fade_out_ms in [
        ("short_bass", 38.0, 262.0, 110.0),    # mx-2299: 300ms tight commercial bass hit
        ("future_bass", 110.0, 220.0, 105.0),  # mx-2303: 330ms sleek futuristic match-cut hit
        ("drop_impact", 260.0, 320.0, 155.0),  # mx-1143: 580ms trimmed tight ONLY for main Karaoke drop!
    ]:
        raw = _decode_stereo(sfx_dir / MIXKIT_SFX_MANIFEST[key][0])
        seg, hit = _slice_around_peak(_highpass(raw, 35.0), pre_ms=pre_ms, post_ms=post_ms, fade_in_ms=10.0, fade_out_ms=fade_out_ms)
        _add(key, seg, hit)

    return clips


def apply_breath_drops(
    bed: np.ndarray,
    fps: int,
    drops: list[tuple[int, int, float]],
) -> np.ndarray:
    """Apply subtle, musical 70-110 ms low-pass & gain breath dips right before major slams.
    Keeps floor >= 0.20 with silky 16 ms ramps so the music breathes naturally into the drop
    without any harsh digital clipping or stutter."""
    out = bed.copy()
    n = len(out)
    for f0, f1, floor in drops:
        i0 = max(0, round(f0 * RATE / fps))
        i1 = min(n, round(f1 * RATE / fps))
        if i1 <= i0:
            continue
        atk = min((i1 - i0) // 3, int(RATE * 0.018))
        rel = min((i1 - i0) // 3, int(RATE * 0.014))
        env = np.full(i1 - i0, floor, dtype=np.float32)
        if atk > 1:
            env[:atk] = np.linspace(1.0, floor, atk, dtype=np.float32)
        if rel > 1:
            env[-rel:] = np.linspace(floor, 1.0, rel, dtype=np.float32)
        seg_lp = _lowpass(out[i0:i1], 480.0, order=2)
        dry_mix = ((env - floor) / max(1e-4, 1.0 - floor))[:, None]
        out[i0:i1] = (out[i0:i1] * dry_mix + seg_lp * (1.0 - dry_mix)) * env[:, None]
    return out


def load_custom_music_bed(music_path: Path, seconds: float, fps: int) -> tuple[np.ndarray, float, float]:
    """Load an external custom track (`--music <path>`, e.g. Suno Pro) cleanly:
    1. Automatically skips dead intro silence and locks onto the first energetic beat.
    2. Estimates BPM via onset autocorrelation for diagnostic logging.
    3. Slices `seconds` of stereo 48 kHz audio with a natural 1.5s closing tail fade.
    Returns (bed_stereo, start_offset_s, est_bpm)."""
    sig = _decode_stereo(music_path)
    need = round(seconds * RATE)
    mono = sig.mean(axis=1)

    # Estimate energetic entry point (first 50ms window exceeding -24 dB relative to track peak)
    win = int(RATE * 0.05)
    hop = int(RATE * 0.01)
    peak_rms = float(np.sqrt(np.mean(mono ** 2))) + 1e-6
    start_idx = 0
    for i in range(0, max(1, len(mono) - need), hop):
        rms = float(np.sqrt(np.mean(mono[i : i + win] ** 2)))
        if rms > peak_rms * 0.18:
            start_idx = max(0, i - int(0.015 * RATE))
            break

    # Quick onset-envelope autocorrelation BPM estimate (90..150 BPM range)
    hop_o = 512
    frames = max(1, (len(mono) - hop_o) // hop_o)
    env = np.array(
        [float(np.sqrt(np.mean(mono[k * hop_o : (k + 1) * hop_o] ** 2))) for k in range(min(frames, 4000))],
        dtype=np.float32,
    )
    odf = np.maximum(0.0, np.diff(env))
    est_bpm = 128.0
    if len(odf) > 400:
        ac = np.correlate(odf, odf, mode="full")[len(odf) - 1 :]
        sr_o = RATE / hop_o
        lag_min = int(round(sr_o * 60.0 / 150.0))
        lag_max = min(len(ac) - 1, int(round(sr_o * 60.0 / 90.0)))
        if lag_max > lag_min:
            best_lag = lag_min + int(np.argmax(ac[lag_min : lag_max + 1]))
            est_bpm = 60.0 * sr_o / best_lag

    # Slice or pad cleanly
    if start_idx + need <= len(sig):
        bed = sig[start_idx : start_idx + need].copy()
    else:
        bed = np.zeros((need, 2), dtype=np.float32)
        avail = max(0, len(sig) - start_idx)
        bed[:avail] = sig[start_idx : start_idx + avail]

    # Gentle 15ms entry anti-click + silky 1.5s closing tail fade for clean music-only ending
    fi = min(len(bed) // 10, int(0.015 * RATE))
    fo = min(len(bed) // 4, int(1.50 * RATE))
    if fi > 1:
        bed[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        curve = np.linspace(1.0, 0.0, fo, dtype=np.float32) ** 1.65
        bed[-fo:] *= curve[:, None]

    return bed, start_idx / RATE, est_bpm


# Bespoke ElevenLabs Sound Effects v3 Pack (cached in films/01-launch/audio/downloads/elevenlabs-sfx/)
ELEVENLABS_SFX_FILES: dict[str, str] = {
    "tap_soft": "el-tap-soft.mp3",
    "sync_lock": "el-sync-lock.mp3",
    "whoosh_fast": "el-whoosh-fast.mp3",
    "whoosh_short": "el-whoosh-short.mp3",
    "prism_beam": "el-prism-beam.mp3",
    "ink_burst": "el-ink-burst.mp3",
    "drop_impact": "el-drop-impact.mp3",
    "shutter_snap": "el-shutter-snap.mp3",
}


def prepare_elevenlabs_sfx(sfx_dir: Path, out_dir: Path) -> dict[str, tuple[Path, float, float]]:
    """Trim, filter, and master all 8 bespoke ElevenLabs Sound Effects v3 clips strictly
    following `sound-design.md`:
      - Dry UI clicks/taps/detents decay cleanly within 60-150 ms (-30 dB)
      - Sweeps stay tight (<= 320 ms)
      - Playhead-to-Prism beam (`prism_beam_lr`) is stereo-panned smoothly Left -> Right
      - Hero drop impact has punchy sub weight with a clean, non-muddy studio release
    Returns {clip_name: (wav_path, hit_ms, dur_s)}."""
    out_dir.mkdir(parents=True, exist_ok=True)
    clips: dict[str, tuple[Path, float, float]] = {}

    def _add(name: str, sig: np.ndarray, hit_ms: float) -> None:
        p, dur_s = _write_wav(out_dir / f"{name}.wav", sig)
        clips[name] = (p, hit_ms, dur_s)

    def _load(key: str) -> np.ndarray:
        path = sfx_dir / ELEVENLABS_SFX_FILES[key]
        if not path.exists():
            raise FileNotFoundError(f"Missing ElevenLabs SFX clip: {path}")
        return _decode_stereo(path)

    # 1. Ultra-dry tactile haptic tap (<= 110 ms)
    raw = _highpass(_load("tap_soft"), 100.0)
    seg, hit = _slice_around_peak(raw, pre_ms=6.0, post_ms=96.0, fade_in_ms=2.0, fade_out_ms=28.0)
    _add("tap_soft", seg, hit)

    # 2. Precision mechanical-glass detent click with subtle low-mid weight (<= 140 ms)
    raw = _highpass(_load("sync_lock"), 75.0)
    seg, hit = _slice_around_peak(raw, pre_ms=16.0, post_ms=124.0, fade_in_ms=3.0, fade_out_ms=36.0)
    _add("sync_lock", seg, hit)

    # 3. Precision micro-shutter lock snap (<= 115 ms)
    raw = _highpass(_load("shutter_snap"), 100.0)
    seg, hit = _slice_around_peak(raw, pre_ms=8.0, post_ms=104.0, fade_in_ms=1.5, fade_out_ms=32.0)
    _add("shutter_snap", seg, hit)

    # 4. Sleek matte commercial air-zoom sweep (<= 315 ms)
    raw = _highpass(_load("whoosh_fast"), 75.0)
    seg, hit = _slice_around_peak(raw, pre_ms=115.0, post_ms=195.0, fade_in_ms=14.0, fade_out_ms=48.0)
    _add("whoosh_fast", seg, hit)

    # 5. Tight micro-swipe air flick (<= 195 ms)
    raw = _highpass(_load("whoosh_short"), 95.0)
    seg, hit = _slice_around_peak(raw, pre_ms=95.0, post_ms=95.0, fade_in_ms=10.0, fade_out_ms=36.0)
    _add("whoosh_short", seg, hit)

    # 6. Futuristic glassy optical scanner sweep, trimmed tight & smoothly panned L -> R in stereo
    raw = _highpass(_load("prism_beam"), 160.0)
    seg, hit = _slice_around_peak(raw, pre_ms=175.0, post_ms=385.0, fade_in_ms=22.0, fade_out_ms=90.0)
    u = np.linspace(0.0, 1.0, len(seg), dtype=np.float32)
    mono_s = seg.mean(axis=1)
    panned = np.column_stack([mono_s * np.cos(u * np.pi * 0.5), mono_s * np.sin(u * np.pi * 0.5)])
    _add("prism_beam_lr", panned, hit)

    # 7. Crisp satin granular particle scatter (<= 295 ms)
    raw = _highpass(_load("ink_burst"), 140.0)
    seg, hit = _slice_around_peak(raw, pre_ms=115.0, post_ms=175.0, fade_in_ms=12.0, fade_out_ms=55.0)
    _add("ink_burst", seg, hit)

    # 8. Tight punchy modern commercial sub-bass drop impact + clean airy release (Bar 9 Drop only!)
    raw = _highpass(_load("drop_impact"), 34.0)
    seg, hit = _slice_around_peak(raw, pre_ms=42.0, post_ms=418.0, fade_in_ms=4.0, fade_out_ms=125.0)
    _add("drop_impact", seg, hit)

    return clips


def load_unbroken_bgm(
    music_path: Path,
    seconds: float,
    *,
    offset_s: float = 0.0,
    fade_in_s: float = 0.008,
    fade_out_s: float = 0.40,
) -> np.ndarray:
    """Decode an unbroken commercial BGM master (zero mid-track splices) starting at `offset_s`
    for exact `seconds` duration with anti-click entry and silky closing tail fade."""
    sig = _decode_stereo(music_path)
    start_idx = max(0, round(offset_s * RATE))
    need = round(seconds * RATE)
    if start_idx + need <= len(sig):
        bed = sig[start_idx : start_idx + need].copy()
    else:
        bed = np.zeros((need, 2), dtype=np.float32)
        avail = max(0, len(sig) - start_idx)
        bed[:avail] = sig[start_idx : start_idx + avail]

    fi = min(len(bed) // 20, round(fade_in_s * RATE))
    fo = min(len(bed) // 4, round(fade_out_s * RATE))
    if fi > 1:
        bed[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        curve = np.linspace(1.0, 0.0, fo, dtype=np.float32) ** 1.55
        bed[-fo:] *= curve[:, None]
    return bed
