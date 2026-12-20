# Pace & Technical Verification Report — `06-window-customization` (*Free-Form Resize & Real Window Configs*)

Verified on `films/06-window-customization/out/floating-lyrics-window-customization-1080p60.mp4` (`21.30s`, `1,278 frames`, `1920×1080 @ 60.00 fps` progressive Rec.709 H.264 MP4 + `48 kHz` stereo AAC).

---

## 1. Full `review.py --web --launch --auto --html` + `study.py` Verification

| Check | Result | Target / Gate |
| --- | --- | --- |
| **Errors** | **`0`** (`[]`) | `0` |
| **Resolution & Frame Rate** | `1920×1080`, `60.0 fps` progressive, `1,278` frames (`21.30s`) | `1920×1080 @ 60fps` |
| **Colorimetry (Container + AVC + Stream)** | `bt709` (`1 / 1 / 1`), limited-range `tv` (`video_full_range_flag = 0`), `yuv420p`, `SAR 1:1` | Rec.709 limited-range |
| **Frame Integrity** | `0` irregular timestamps, `0` possible doubled frames, `0` near-solid runs | `0` |
| **Audio Loudness & True Peak** | **`-14.3 LUFS` integrated**, **`-1.8 dBTP` true peak**, `48 kHz` stereo AAC, **`0.0 ms` A/V offset** | `-14.5 to -14.0 LUFS`, `< -1.2 dBTP` |
| **Editorial Plan (`edit.json`)** | `18.27s` product / action / result (`85.8%`), `4` named features, **`0` review questions** | `0` review questions |
| **Accuracy & Visual Audit** | Visually audited `contact-sheet.png` + all 5 stills: live glowing corner resize arc (`_ResizeCornerPainter`), all 3 real non-Special `Window Configs` sections (`Styling`, `Element Visibilities`, `Translation Settings`), sharp CJK/Latin glyphs (`繁體中文` / `日本語` / `한국어` / `夜風が窓を叩く`), zero `Special Settings` / `Ignore Touch` / `PRO` / `BYOK` / `Offline Pronunciation`, `1.92s` music-only static End Mark (`study.py --first-look` clean). | 100% accurate |

---

## 2. Audio & `sound-design.md` Mixing Audit

- **Music**: ElevenLabs Music v2.5 (`06-window-customization-124bpm.mp3`, **124.0 BPM**, `b0 = 0.0095s`), beat-locked bar grid landing the resolving chord on the `1.92s` stationary End Mark hold (`f1163–f1278`).
- **SFX**: Shared bespoke 8-clip ElevenLabs SFX v3 pack (`13` restrained cues = `0.61/s`), `80 ms` breath dips into Section 2 polarity flip and Section 3 translation view, final SFX cue cleanly before the End Mark leaving the closing `1.92s` logo hold **100% music-only**.
