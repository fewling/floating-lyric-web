# Floating Lyrics — Cinetic Studio v3 Promo Films (`films/`)

Clean, rebuildable motion-graphics workspace producing 1080p60 Rec.709 promotional films for **Floating Lyrics** (Android), built on **Cinetic Studio v3** (`stage.py`, `fx.py`, `lettering.py`, `kinetic.py`, `tempo.py`, `review.py`).

## Workspace Structure

```text
films/
├── .gitignore            # Keeps .venv/, rendered MP4s/WAVs, caches, and third-party audio out of git
├── README.md             # Rebuild and verification instructions
├── SERIES_PLAN.md        # 1-page roadmap for films 02–06
├── shared/               # Reusable Floating Lyrics design system across all 6 films
│   ├── tokens.py         # Brand palette, fonts, paths, 1920x1080@60fps spec
│   ├── typography.py     # HarfBuzz + Skia shaped display type, shared-baseline headlines & 60fps Karaoke sweep
│   ├── cinema.py         # Sculptural portrait & landscape Android hardware, free-form resize, Window Configs UI, prism beam, ink transfers, dynamic concert stage
│   ├── pro_audio.py      # Commercial studio audio engine (ElevenLabs Music v2.5 + SFX v3 pack, Mixkit fallback, unbroken BGM loader, sound-design.md compliant)
│   ├── foley.py          # Legacy procedural foley synthesizer (kept for optional fallback)
│   ├── surfaces.py       # Modular overlay & Android surface primitives
│   └── transitions.py    # Cinetic fx.py transitions, 2.5D perspective swing, RGB chromatic edge-split, whip-blur & converging shutter slams
└── 01-launch/            # Master Launch Film V8 (1920x1080 @ 60fps, beat-synced ElevenLabs Music v2.5 + Bespoke SFX v3)
    ├── SCRIPT.md         # Beat-by-beat storyboard, audio design & transitions
    ├── edit.json         # Timed edit & script manifest for active default preset (verified by review.py --plan, 0 questions)
    ├── CREDITS.md        # ElevenLabs Music v2.5 + SFX v3 generation receipts, Mixkit fallback licenses, font & copy attributions
    ├── PACE_NOTES.md     # tempo.py + review.py + study.py verification metrics
    ├── build.py          # Parameterized beat-synced renderer (`--preset option-a|option-b|option-c|v7-mixkit`, `--sfx-pack elevenlabs|mixkit`)
    └── out/              # (gitignored) Final MP4, audition/*.mp4, contact-sheet.png, stills/*.png, review reports
```

## Prerequisites

- **Python 3.10+** (verified on Python 3.10.6)
- **FFmpeg + ffprobe** on `PATH` (with `libx264`, `aac`, `ebur128`, `loudnorm`)
- **Cinetic Studio v3 scripts** at `C:\Users\Felix\.orca\bots\floating-lyrics\skills\cinetic-studio\scripts` (or override via `CINETIC_SCRIPTS_DIR` environment variable)
- **Windows system sans fonts**: `Segoe UI` (`segoeui.ttf`, `seguisb.ttf`, `segoeuib.ttf`, `segoeuii.ttf`), `Yu Gothic` (`YuGothM.ttc`, `YuGothB.ttc`), and `Malgun Gothic` (`malgun.ttf`, `malgunbd.ttf`)

## Environment Setup

```powershell
python -m venv films\.venv
films\.venv\Scripts\python.exe -m pip install --upgrade pip
films\.venv\Scripts\python.exe -m pip install numpy scipy skia-python uharfbuzz opencv-python-headless
```

## Audio Assets (Gitignored Local Caches)

Generated & third-party audio is excluded by `films/.gitignore` under `films/01-launch/audio/downloads/`:

- **ElevenLabs Music v2.5 BGM Options** (`audio/downloads/elevenlabs-options/`):
  - `option-a-apple-pop-124bpm.mp3` — Apple Pop-Electronic (`124.0 BPM`, Bar 9 drop `15.49s`, `28.20s` film)
  - `option-b-uk-garage-128bpm.mp3` — Sleek UK Garage / Future Pop (`128.0 BPM`, Bar 9 drop `15.01s`, `27.40s` film)
  - `option-c-future-bass-126bpm.mp3` — Melodic Future Bass (`126.05 BPM`, Bar 9 drop `15.25s`, `28.80s` film)
- **Bespoke ElevenLabs Sound Effects v3 Pack** (`audio/downloads/elevenlabs-sfx/`):
  - 8 trimmed commercial studio clips (`el-tap-soft.mp3`, `el-sync-lock.mp3`, `el-whoosh-fast.mp3`, `el-whoosh-short.mp3`, `el-prism-beam.mp3`, `el-ink-burst.mp3`, `el-drop-impact.mp3`, `el-shutter-snap.mp3`)
- **Mixkit Commercial Fallback** (`audio/downloads/mixkit/`, auto-downloaded when `--preset v7-mixkit` or `--sfx-pack mixkit` is used).

## One-Command Rebuild (`01-launch` V8)

```powershell
# 1. Fast visual check of hero keyframe stills (1080p PNGs):
films\.venv\Scripts\python.exe films\01-launch\build.py --preset option-a --stills-only

# 2. Render all 3 beat-synced 1080p60 V8 audition MP4s with bespoke ElevenLabs SFX:
films\.venv\Scripts\python.exe films\01-launch\build.py --preset option-a --sfx-pack elevenlabs --copy-default
films\.venv\Scripts\python.exe films\01-launch\build.py --preset option-b --sfx-pack elevenlabs
films\.venv\Scripts\python.exe films\01-launch\build.py --preset option-c --sfx-pack elevenlabs

# 3. Optional: remix audio only on an already-rendered picture or use legacy V7 Mixkit pack:
films\.venv\Scripts\python.exe films\01-launch\build.py --preset option-a --sfx-pack mixkit --audio-only
films\.venv\Scripts\python.exe films\01-launch\build.py --preset v7-mixkit --sfx-pack mixkit
```

Outputs written to `films/01-launch/out/`:
- `audition/01-launch-v8-option-a-apple-pop.mp4` (+ `contact-sheet-option-a.png`)
- `audition/01-launch-v8-option-b-uk-garage.mp4` (+ `contact-sheet-option-b.png`)
- `audition/01-launch-v8-option-c-future-bass.mp4` (+ `contact-sheet-option-c.png`)
- `floating-lyrics-launch-1080p60.mp4` (default master copy when `--copy-default` is passed)
- `contact-sheet.png` and `stills/*.png`

## Verification Commands (Cinetic Studio Gate)

```powershell
$S = "C:\Users\Felix\.orca\bots\floating-lyrics\skills\cinetic-studio\scripts"

# Verify Option A (28.20s), Option B (27.40s), Option C (28.80s):
films\.venv\Scripts\python.exe "$S\review.py" films\01-launch\out\audition\01-launch-v8-option-a-apple-pop.mp4 --fps 60 --size 1920x1080 --seconds 28.20 --max-peak -1.2 --web --launch --edit films\01-launch\work\edit-v8-option-a.json --cues films\01-launch\work\matches-v8-option-a.json --auto --html --out films\01-launch\out\review-option-a
films\.venv\Scripts\python.exe "$S\review.py" films\01-launch\out\audition\01-launch-v8-option-b-uk-garage.mp4 --fps 60 --size 1920x1080 --seconds 27.40 --max-peak -1.2 --web --launch --edit films\01-launch\work\edit-v8-option-b.json --cues films\01-launch\work\matches-v8-option-b.json --auto --html --out films\01-launch\out\review-option-b
films\.venv\Scripts\python.exe "$S\review.py" films\01-launch\out\audition\01-launch-v8-option-c-future-bass.mp4 --fps 60 --size 1920x1080 --seconds 28.80 --max-peak -1.2 --web --launch --edit films\01-launch\work\edit-v8-option-c.json --cues films\01-launch\work\matches-v8-option-c.json --auto --html --out films\01-launch\out\review-option-c
```
