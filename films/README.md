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
│   ├── pro_audio.py      # 100% Mixkit commercial BGM & studio SFX engine (sound-design.md compliant) + --music Suno swap loader
│   ├── foley.py          # Legacy procedural foley synthesizer (kept for optional fallback)
│   ├── surfaces.py       # Modular overlay & Android surface primitives
│   └── transitions.py    # Cinetic fx.py transitions, 2.5D perspective swing, RGB chromatic edge-split, whip-blur & converging shutter slams
└── 01-launch/            # Master Launch Film V7 (24.8s, 1920x1080 @ 60fps, 130 BPM Mixkit Commercial Audio)
    ├── SCRIPT.md         # Beat-by-beat V7 storyboard, Mixkit audio design & transitions
    ├── edit.json         # Timed edit & script manifest verified by review.py --plan (0 questions)
    ├── CREDITS.md        # 100% Mixkit Stock Music & SFX Free License, font, and original-content attributions
    ├── PACE_NOTES.md     # tempo.py + review.py + study.py verification metrics
    ├── build.py          # Complete rebuildable renderer + audio mixer + stills/contact-sheet generator
    └── out/              # (gitignored) Final MP4, contact-sheet.png, stills/*.png, review reports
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

## Audio Downloads (Auto-Fetched & Kept Out of Git)

Third-party audio is excluded by `films/.gitignore`. On rebuild, `films/shared/pro_audio.py` automatically downloads and caches all verified **Mixkit Free License** commercial audio assets documented in `films/01-launch/CREDITS.md` into `films/01-launch/audio/downloads/mixkit/`:

- Default BGM: `mixkit-58-sophisticated.mp3` — *Sophisticated* (Mixkit Stock Music Free License, 130.0 BPM)
- 14 verified Mixkit Commercial Studio SFX clips (`mx-*.mp3`, Mixkit SFX Free License)

## One-Command Rebuild (`01-launch` V7)

```powershell
# 1. Fast visual check of the 8 hero keyframe stills (1080p PNGs):
films\.venv\Scripts\python.exe films\01-launch\build.py --stills-only

# 2. Full 1920x1080 @ 60fps Rec.709 master render + Mixkit commercial BGM/SFX mix + contact sheet + 8 hero stills:
films\.venv\Scripts\python.exe films\01-launch\build.py --revision v7

# 3. Optional: swap in a custom Suno Pro / mastered track (auto-locks energetic entry + 1.5s clean closing tail):
films\.venv\Scripts\python.exe films\01-launch\build.py --revision v7-custom --audio-only --music path\to\your-suno-track.wav
```

Outputs written to `films/01-launch/out/`:
- `floating-lyrics-launch-1080p60.mp4`
- `contact-sheet.png`
- `stills/01-any-player.png`, `02-phone-right-article.png`, `03-resize-and-window-configs.png`, `04-one-tap-sync.png`, `05-playhead-prism-matchcut.png`, `06-kr-ai-translation.png`, `07-karaoke-shrink-matchcut.png`, `08-end-mark.png`

## Verification Commands (Cinetic Studio Gate)

```powershell
$S = "C:\Users\Felix\.orca\bots\floating-lyrics\skills\cinetic-studio\scripts"

# Timed script plan validation (zero questions):
films\.venv\Scripts\python.exe "$S\review.py" --plan films\01-launch\edit.json --seconds 24.8 --fps 60

# Pace / weak-seconds review:
films\.venv\Scripts\python.exe "$S\tempo.py" films\01-launch\out\floating-lyrics-launch-1080p60.mp4 --out films\01-launch\out\pace.json --tail 1.6

# Rec.709 color & full technical/editorial review:
films\.venv\Scripts\python.exe "$S\review.py" films\01-launch\out\floating-lyrics-launch-1080p60.mp4 --color-only
films\.venv\Scripts\python.exe "$S\review.py" films\01-launch\out\floating-lyrics-launch-1080p60.mp4 --fps 60 --size 1920x1080 --seconds 24.8 --max-peak -1.2 --web --launch --edit films\01-launch\edit.json --cues films\01-launch\work\matches.json --auto --html --out films\01-launch\out\review
```
