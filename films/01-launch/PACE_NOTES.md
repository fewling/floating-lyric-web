# Pace & Technical Verification Report — `01-launch` Master Launch Film (V8 Final · Option B Locked)

Verified on locked master `films/01-launch/out/floating-lyrics-launch-1080p60.mp4` (`27.40s`, `1,644 frames`, `1920×1080 @ 60.00 fps` progressive Rec.709 H.264 MP4 + `48 kHz` stereo AAC).

---

## 1. Full `review.py --web --launch --auto --html` Verification

| Check | Result | Target / Gate |
| --- | --- | --- |
| **Errors** | **`0`** (`[]`) | `0` |
| **Resolution & Frame Rate** | `1920×1080`, `60.0 fps` progressive, `1,644` frames (`27.40s`) | `1920×1080 @ 60fps` |
| **Colorimetry (Container + AVC + Stream)** | `bt709` (`1 / 1 / 1`), limited-range `tv` (`video_full_range_flag = 0`), `yuv420p`, `SAR 1:1` | Rec.709 limited-range |
| **Frame Integrity** | `0` irregular timestamps, `0` possible doubled frames, `0` near-solid runs | `0` |
| **Audio Loudness & True Peak** | **`-14.3 LUFS` integrated**, **`-1.6 dBTP` true peak**, `48 kHz` stereo AAC, **`0.0 ms` A/V offset** | `-14.5 to -14.0 LUFS`, `< -1.2 dBTP` |
| **Editorial Plan (`edit.json`)** | `22.27s` product / action / result (`81.3%`), `9` named features, **`0` review questions** | `0` review questions |
| **Product Accuracy Audit** | Visually audited stills (`05-jp-prism-translation.png`, `06-kr-ai-translation.png`, `07-karaoke-bar9-drop.png`, `07-karaoke-shrink-matchcut.png`, `08-end-mark.png`): **0 `PRO` badges**, **0 subscription claims**, **0 dropped features**. | 100% accurate |

---

## 2. Locked Option B Audio & `sound-design.md` Discipline

- **BGM**: Unbroken `option-b-uk-garage-128bpm.mp3` (**128.0 BPM**, `b0 = 0.0073s`, ElevenLabs Music v2.5) with zero mid-track splices — Bar 9 Karaoke cellular eruption slams dead-on `15.00s` (`f900`), Bar 14 End Mark slams at `24.38s` (`f1463`), and Bar 15's decisive resolving chord hit (`26.26s`) rings cleanly over the `1.98s` stationary End Mark hold.
- **Bespoke ElevenLabs SFX v3 Pack**: `23` restrained cues across `27.40s` (**`0.84 events/sec`**), all UI clicks `≤ 140 ms` (`-30 dB` decay `23–50 ms`), sweeps `≤ 310 ms`, stereo **L→R** `prism_beam_lr`, `83–100 ms` breath dips before One-Tap Sync & Bar 9 Drop, and **0 SFX** during the entire closing `3.02s` End Mark (`24.38s → 27.40s`).
