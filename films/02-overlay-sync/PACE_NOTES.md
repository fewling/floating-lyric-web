# Pace & Technical Verification Report — `02-overlay-sync` (*Floating Overlay & Instant Sync*)

Verified on `films/02-overlay-sync/out/floating-lyrics-overlay-sync-1080p60.mp4` (`22.90s`, `1,374 frames`, `1920×1080 @ 60.00 fps` progressive Rec.709 H.264 MP4 + `48 kHz` stereo AAC).

---

## 1. Full `review.py --web --launch --auto --html` + `study.py` Verification

| Check | Result | Target / Gate |
| --- | --- | --- |
| **Errors** | **`0`** (`[]`) | `0` |
| **Resolution & Frame Rate** | `1920×1080`, `60.0 fps` progressive, `1,374` frames (`22.90s`) | `1920×1080 @ 60fps` |
| **Colorimetry (Container + AVC + Stream)** | `bt709` (`1 / 1 / 1`), limited-range `tv` (`video_full_range_flag = 0`), `yuv420p`, `SAR 1:1` | Rec.709 limited-range |
| **Frame Integrity** | `0` irregular timestamps, `0` possible doubled frames, `0` near-solid runs | `0` |
| **Audio Loudness & True Peak** | **`-14.3 LUFS` integrated**, **`-1.8 dBTP` true peak**, `48 kHz` stereo AAC, **`0.0 ms` A/V offset** | `-14.5 to -14.0 LUFS`, `< -1.2 dBTP` |
| **Editorial Plan (`edit.json`)** | `19.88s` product / action / result (`86.8%`), `7` named features, **`0` review questions** | `0` review questions |
| **End Mark Hold & Study** | Optically centered official Floating Lyrics mark (`study.py --first-look` clean), `1.95s` completely stationary, **100% music-only** closing hold (`20.95s → 22.90s`). | Optical center, clean music-only hold |

---

## 2. Audio & `sound-design.md` Mixing Audit

- **Music**: Unbroken ElevenLabs Music v2.5 (`02-overlay-sync-126bpm.mp3`, **126.05 BPM**, `b0 = 0.0121s`, zero mid-track splices).
- **SFX**: Shared bespoke 8-clip ElevenLabs Sound Effects v3 pack (`16` restrained cues across `22.90s` = `0.70 events/sec`), gentle `83 ms` musical breath dips before One-Tap Sync (`f514`) and Quick Lyric Switcher (`f774`), last SFX cue at `f1022` (`17.03s`, Podcasts toggle OFF) leaving the entire closing `5.87s` & End Mark **100% music-only**.
