# Pace & Technical Verification Report — `01-launch` Master Launch Film (V7)

Verified on `films/01-launch/out/floating-lyrics-launch-1080p60.mp4` (`24.80s`, `1,488 frames`, `1920×1080 @ 60.00 fps` progressive Rec.709 H.264 MP4 + `48 kHz` stereo AAC).

---

## 1. Full `review.py --web --launch --auto --html` Verification

| Check | Result | Target / Gate |
| --- | --- | --- |
| **Errors** | **`0`** (`[]`) | `0` |
| **Resolution & Frame Rate** | `1920×1080`, `60.0 fps` progressive, `1,488` frames (`24.80s`) | `1920×1080 @ 60fps` |
| **Colorimetry (Container + AVC + Stream)** | `bt709` (`1 / 1 / 1`), limited-range `tv` (`video_full_range_flag = 0`), `yuv420p`, `SAR 1:1` | Rec.709 limited-range |
| **Frame Integrity** | `0` irregular timestamps, `0` possible doubled frames, `0` near-solid runs | `0` |
| **Audio Loudness & True Peak** | **`-14.4 LUFS` integrated**, **`-1.8 dBTP` true peak**, `48 kHz` stereo AAC, **`0.0 ms` A/V offset** | `-14.5 to -14.0 LUFS`, `< -1.2 dBTP` |
| **Editorial Plan (`edit.json`)** | `19.95s` product / action / result (`80.4%`), `9` named features, **`0` review questions** | `0` review questions |
| **Final Lockup Centering (`study.py`)** | Optical offset **`[0.0%, -1.01%]`**, `1.60s` completely stationary hold (`f1392..1488`) | Optical center, `1.5–1.6s` clean hold |

---

## 2. Commercial Audio & `sound-design.md` Discipline Audit (V7)

- **Winning Commercial BGM**: *Sophisticated* (Mixkit Stock Music #58, **130.0 BPM**, Mixkit Stock Music Free License) selected over 6 auditioned Mixkit tracks for its instant `-10.1 dB` frame-0 commercial hook (`b008`), massive `+6.5 dB` Bar 9 drop (`b200`), `-4.9 dB` Bar 10 concert peak (`b204`), and natural resolving chord tail at Bar 12 (`b212 = 98.197s`).
- **Custom Track Hook**: `--music <path>` verified via `pro_audio.load_custom_music_bed(...)` for effortless Suno Pro / mastered track swaps.
- **100% Mixkit Commercial Studio SFX**: All raw BigSoundBank/Freesound room recordings and synthetic sine beeps removed (`0` raw field mics, `0` synthetic beeps, `0` unverified assets).
  - **Restraint & Density**: **21 cues across `24.80s` = `0.85 events/sec`** (squarely inside `0.8–1.4 events/sec`).
  - **Dry UI Decay (`-30 dB`)**: `switch_tap` `15 ms`, `shutter_click` `39 ms`, `switch_quick` `92 ms`, `shutter_hard` `120 ms`, `ui_pop` `124 ms`, `ui_select` `127 ms` — all strictly `≤ 127 ms` (under the `180 ms` cap).
  - **Transition Sweeps**: `fast_swoosh` `280 ms`, `short_sweep` `300 ms`, `small_sweep` `310 ms`, `air_zoom` `320 ms`, `fast_whoosh` `320 ms`, `prism_sweep_lr` `340 ms` — all strictly `< 350 ms`.
  - **Musical Breath Dips**: Gentle `83 ms` (`f660–665`, `floor=0.24`) and `100 ms` (`f991–997`, `floor=0.22`) low-pass/gain dips before Bar 6 One-Tap Sync and Bar 9 Karaoke Drop.
  - **100% Music-Only Ending**: Last SFX cue lands at **`f1224` (`20.40s`)**; **`0` SFX cues** during the entire **`2.65s` End Mark (`22.15s–24.80s`)**. Monotonic exported MP4 tail decay: `-13.3 → -16.4 → -18.9 → -21.0 → -23.4 → -26.8 → -29.3 → -30.7 → -43.3 dBFS`.

---

## 3. `tempo.py --tail 1.6` Pace Review

- **Median changed area**: `3.5%` (high-energy visual rhythm with `≥ 8%` motion in `23.0%` of comparisons, peaking at `25.1%` during the `19.3–20.7s` Bar 10→11 Karaoke concert & shrink-into-bezel match-cut).
- **Flagged calm windows inspected muted**:
  - `0.1–1.8s` (`mean 0.6%`): Deliberate legible display lock of `"Any music player."` while the 6 player ecosystem pills snap sequentially on the 130 BPM 8th-note grid.
  - `2.2–3.4s` & `4.0–5.2s` (`mean 1.1–1.4%`): Deliberate reading clarity on the sculptural Android phone's live Chat typing and Maps banner dodge (`"Never in your way."`) before the high-velocity Left→Right polarity slam (`5.27s`).
