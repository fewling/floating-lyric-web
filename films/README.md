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
│   ├── foley.py          # Procedural 48 kHz stereo studio foley synthesizer (zero third-party SFX)
│   ├── surfaces.py       # Modular overlay & Android surface primitives
│   └── transitions.py    # Cinetic fx.py transitions & rounded linear-light contact spill
└── 01-launch/            # Master Launch Film V5 (27.0s, 1920x1080 @ 60fps)
    ├── SCRIPT.md         # Beat-by-beat V5 storyboard & creative rationale
    ├── edit.json         # Timed edit & script manifest verified by review.py --plan (0 questions)
    ├── CREDITS.md        # Music, foley, font, and original-content attributions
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

## Audio Downloads (Kept Out of Git)

Third-party audio is excluded by `films/.gitignore`. Before rebuilding `01-launch`, place the cleared Creative Commons recording documented in `films/01-launch/CREDITS.md` at:

- `films/01-launch/audio/downloads/kv-pool.mp3` — *Pool* by KV (CC BY 4.0)

All studio foley WAVs (`air_whoosh`, `band_slice`, `taptic_click`, `sync_lock`, `prism_sweep`, `ink_shimmer`, `stage_bloom`, `finale_resolve`) are synthesized automatically by `films/shared/foley.py` during build.

## One-Command Rebuild (`01-launch` V5)

```powershell
# 1. Fast visual check of the 8 hero keyframe stills (1080p PNGs):
films\.venv\Scripts\python.exe films\01-launch\build.py --stills-only

# 2. Full 1920x1080 @ 60fps Rec.709 master render + score/SFX mix + contact sheet + 8 hero stills:
films\.venv\Scripts\python.exe films\01-launch\build.py --revision v5
```

Outputs written to `films/01-launch/out/`:
- `floating-lyrics-launch-1080p60.mp4`
- `contact-sheet.png`
- `stills/01-any-player.png`, `02-phone-minimal-disruption.png`, `03-resize-and-window-configs.png`, `04-one-tap-sync.png`, `05-jp-prism-translation.png`, `06-kr-ai-translation.png`, `07-karaoke-landscape-stage.png`, `08-end-mark.png`

## Verification Commands (Cinetic Studio Gate)

```powershell
$S = "C:\Users\Felix\.orca\bots\floating-lyrics\skills\cinetic-studio\scripts"

# Timed script plan validation (zero questions):
films\.venv\Scripts\python.exe "$S\review.py" --plan films\01-launch\edit.json --seconds 27.0 --fps 60

# Pace / weak-seconds review:
films\.venv\Scripts\python.exe "$S\tempo.py" films\01-launch\out\floating-lyrics-launch-1080p60.mp4 --out films\01-launch\out\pace.json --tail 1.6

# Rec.709 color & full technical/editorial review:
films\.venv\Scripts\python.exe "$S\review.py" films\01-launch\out\floating-lyrics-launch-1080p60.mp4 --color-only
films\.venv\Scripts\python.exe "$S\review.py" films\01-launch\out\floating-lyrics-launch-1080p60.mp4 --fps 60 --size 1920x1080 --seconds 27.0 --max-peak -1 --web --launch --edit films\01-launch\edit.json --cues films\01-launch\work\matches.json --auto --html --out films\01-launch\out\review
```
