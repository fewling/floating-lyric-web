# Pace & Technical Verification Report — `04-lyric-stage-karaoke` (*Fullscreen Lyric Stage & Karaoke Mode*)

Verified on `films/04-lyric-stage-karaoke/out/floating-lyrics-karaoke-stage-1080p60.mp4` (`21.30s`, `1,278 frames`, `1920×1080 @ 60.00 fps` progressive Rec.709 H.264 MP4 + `48 kHz` stereo AAC).

---

## 1. Full `review.py --web --launch --auto --html` + `study.py` Verification

| Check | Result | Target / Gate |
| --- | --- | --- |
| **Errors** | **`0`** (`[]`) | `0` |
| **Resolution & Frame Rate** | `1920×1080`, `60.0 fps` progressive, `1,278` frames (`21.30s`) | `1920×1080 @ 60fps` |
| **Colorimetry (Container + AVC + Stream)** | `bt709` (`1 / 1 / 1`), limited-range `tv` (`video_full_range_flag = 0`), `yuv420p`, `SAR 1:1` | Rec.709 limited-range |
| **Frame Integrity** | `0` irregular timestamps, `0` possible doubled frames, `0` near-solid runs | `0` |
| **Audio Loudness & True Peak** | **`-14.3 LUFS` integrated**, **`-1.4 dBTP` true peak**, `48 kHz` stereo AAC, **`0.0 ms` A/V offset** | `-14.5 to -14.0 LUFS`, `< -1.2 dBTP` |
| **Editorial Plan (`edit.json`)** | `17.78s` product / action / result (`83.5%`), `5` named features, **`0` review questions** | `0` review questions |
| **Accuracy & Visual Audit** | Visually audited `contact-sheet.png` + all 6 stills: clean `Karaoke Mode` pill (zero `PRO` / `Word-synced` / `AI synced` badges), accurate `.elrc` + Karaoke Studio Sync pay-per-use credits (`No Subscription`), seamless Landscape Standby match-cut, `2.07s` music-only static End Mark (`study.py --first-look` clean). | 100% accurate |

---

## 2. Audio & `sound-design.md` Mixing Audit

- **Music**: ElevenLabs Music v2.5 (`04-karaoke-stage-125bpm.mp3`, **125.0 BPM**, `b0 = 0.0089s`), single bar-locked splice on Bar 7 (`f691`, `11.52s`) into soaring melodic house drop + silky resolving chord decay (`19.23–21.30s`).
- **SFX**: Shared bespoke 8-clip ElevenLabs SFX v3 pack (`14` restrained cues = `0.66/s`), `100 ms` breath dip into Bar 7 Concert Drop (`el-drop-impact`), last SFX cue at `f920` (`15.33s`, titanium bezel lock) leaving the entire closing `5.97s` & End Mark **100% music-only**.
