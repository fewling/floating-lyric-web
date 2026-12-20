# Pace & Technical Verification Report — `05-local-lrc-oem` (*Local `.lrc` Library & OEM Health Troubleshooter*)

Verified on `films/05-local-lrc-oem/out/floating-lyrics-local-lrc-oem-1080p60.mp4` (`20.00s`, `1,200 frames`, `1920×1080 @ 60.00 fps` progressive Rec.709 H.264 MP4 + `48 kHz` stereo AAC).

---

## 1. Full `review.py --web --launch --auto --html` + `study.py` Verification

| Check | Result | Target / Gate |
| --- | --- | --- |
| **Errors** | **`0`** (`[]`) | `0` |
| **Resolution & Frame Rate** | `1920×1080`, `60.0 fps` progressive, `1,200` frames (`20.00s`) | `1920×1080 @ 60fps` |
| **Colorimetry (Container + AVC + Stream)** | `bt709` (`1 / 1 / 1`), limited-range `tv` (`video_full_range_flag = 0`), `yuv420p`, `SAR 1:1` | Rec.709 limited-range |
| **Frame Integrity** | `0` irregular timestamps, `0` possible doubled frames, `0` near-solid runs | `0` |
| **Audio Loudness & True Peak** | **`-14.3 LUFS` integrated**, **`-1.8 dBTP` true peak**, `48 kHz` stereo AAC, **`0.0 ms` A/V offset** | `-14.5 to -14.0 LUFS`, `< -1.2 dBTP` |
| **Editorial Plan (`edit.json`)** | `16.88s` product / action / result (`84.4%`), `3` named features, **`0` review questions** | `0` review questions |
| **Accuracy & Visual Audit** | Visually audited `contact-sheet.png` + all 5 stills: sharp CJK auto-encoding repair (`夜風が窓を叩く`), authentic 5-check OEM Health Troubleshooter (`3/5 → 4/5 → 5/5 All Systems Ready ✓`), Play-safe deep links only, `2.00s` music-only static End Mark (`study.py --first-look` clean). | 100% accurate |

---

## 2. Audio & `sound-design.md` Mixing Audit

- **Music**: ElevenLabs Music v2.5 (`05-local-lrc-oem-120bpm.mp3`, **120.0 BPM**, `b0 = 0.0054s`), 1-bar beat-locked extension landing the resolving crash dead-on `f1080` (`18.00s`) over the `2.00s` stationary End Mark hold.
- **SFX**: Shared bespoke 8-clip ElevenLabs SFX v3 pack (`13` restrained cues = `0.65/s`), `100 ms` breath dip into OEM Troubleshooter, last SFX cue at `f812` (`13.53s`, 5/5 Emerald lock) leaving the entire closing `6.47s` & End Mark **100% music-only**.
