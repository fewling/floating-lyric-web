# Floating Lyrics — Cinetic Studio v3 Promo Films (`films/` · Complete 6-Film Suite)

Clean, rebuildable motion-graphics workspace producing all 6 **1080p60 Rec.709** promotional films for **Floating Lyrics** (Android), built on **Cinetic Studio v3** (`stage.py`, `fx.py`, `lettering.py`, `kinetic.py`, `tempo.py`, `review.py`, `study.py`) with **unique ElevenLabs Music v2.5 tracks per film** and a **shared bespoke 8-clip ElevenLabs Sound Effects v3 studio pack**.

## Workspace Structure

```text
films/
├── .gitignore                 # Keeps .venv/, rendered MP4s/WAVs, caches, and generated/third-party audio out of git
├── README.md                  # Rebuild and verification instructions for all 6 films
├── SERIES_PLAN.md             # Complete 6-film series matrix & product-accuracy rules
├── shared/                    # Reusable Floating Lyrics design system across all 6 films
│   ├── tokens.py              # Brand palette, Windows CJK/Latin fonts, paths, 1920x1080@60fps spec
│   ├── typography.py          # HarfBuzz + Skia shaped display type, shared-baseline headlines & 60fps Karaoke sweep
│   ├── cinema.py              # Sculptural portrait & landscape Android hardware, free-form resize, Window Configs UI, prism beam, ink transfers, dynamic concert stage
│   ├── pro_audio.py           # Commercial studio audio engine (ElevenLabs Music v2.5 + shared SFX v3 pack, Mixkit fallback, sound-design.md compliant)
│   ├── foley.py               # Legacy procedural foley synthesizer
│   ├── surfaces.py            # Modular overlay & Android surface primitives
│   ├── transitions.py         # Cinetic fx.py transitions, 2.5D perspective swing, RGB chromatic edge-split, whip-blur & converging shutter slams
│   └── audio/elevenlabs-sfx/  # (gitignored) Shared 8-clip bespoke ElevenLabs SFX v3 studio library
├── 01-launch/                 # Master Launch Film V8 Final (27.40s, Option B UK Garage 128.0 BPM)
├── 02-overlay-sync/           # Film 02: Floating Overlay & Instant Sync (22.90s, 126.05 BPM)
├── 03-ai-translation/         # Film 03: Built-in AI Translation (21.70s, 121.95 BPM)
├── 04-lyric-stage-karaoke/    # Film 04: Fullscreen Lyric Stage & Karaoke Mode (21.30s, 125.0 BPM)
├── 05-local-lrc-oem/          # Film 05: Local .lrc Library & OEM Health Troubleshooter (20.00s, 120.0 BPM)
└── 06-window-customization/   # Film 06: Free-Form Resize & Real Window Configs (21.30s, 124.0 BPM)
```

## Prerequisites

- **Python 3.10+** (verified on Python 3.10.6)
- **FFmpeg + ffprobe** on `PATH` (with `libx264`, `aac`, `ebur128`, `loudnorm`)
- **Cinetic Studio v3 scripts** at `C:\Users\Felix\.orca\bots\floating-lyrics\skills\cinetic-studio\scripts` (or override via `CINETIC_SCRIPTS_DIR`)
- **Windows system sans fonts**: `Segoe UI`, `Yu Gothic` (`YuGothB.ttc`), `Malgun Gothic` (`malgunbd.ttf`), and `Microsoft JhengHei` (`msjhbd.ttc`)

## Environment Setup

```powershell
python -m venv films\.venv
films\.venv\Scripts\python.exe -m pip install --upgrade pip
films\.venv\Scripts\python.exe -m pip install numpy scipy skia-python uharfbuzz opencv-python-headless
```

## One-Command Rebuild (All 6 Films)

```powershell
# 01-launch (Locked Master: Option B UK Garage 128.0 BPM, 27.40s):
films\.venv\Scripts\python.exe films\01-launch\build.py --preset option-b --sfx-pack elevenlabs --copy-default

# 02-overlay-sync (Floating Overlay & Instant Sync, 126.05 BPM, 22.90s):
films\.venv\Scripts\python.exe films\02-overlay-sync\build.py

# 03-ai-translation (Built-in AI Translation, 121.95 BPM, 21.70s):
films\.venv\Scripts\python.exe films\03-ai-translation\build.py

# 04-lyric-stage-karaoke (Fullscreen Lyric Stage & Karaoke Mode, 125.0 BPM, 21.30s):
films\.venv\Scripts\python.exe films\04-lyric-stage-karaoke\build.py

# 05-local-lrc-oem (Local .lrc Library & OEM Health Troubleshooter, 120.0 BPM, 20.00s):
films\.venv\Scripts\python.exe films\05-local-lrc-oem\build.py

# 06-window-customization (Free-Form Resize & Real Window Configs, 124.0 BPM, 21.30s):
films\.venv\Scripts\python.exe films\06-window-customization\build.py
```

## Verification Commands (Cinetic Studio Gate)

```powershell
$S = "C:\Users\Felix\.orca\bots\floating-lyrics\skills\cinetic-studio\scripts"

films\.venv\Scripts\python.exe "$S\review.py" films\01-launch\out\floating-lyrics-launch-1080p60.mp4 --fps 60 --size 1920x1080 --seconds 27.40 --max-peak -1.2 --web --launch --edit films\01-launch\edit.json --cues films\01-launch\work\matches.json --auto --html --out films\01-launch\out\review
films\.venv\Scripts\python.exe "$S\review.py" films\02-overlay-sync\out\floating-lyrics-overlay-sync-1080p60.mp4 --fps 60 --size 1920x1080 --seconds 22.90 --max-peak -1.2 --web --launch --edit films\02-overlay-sync\edit.json --cues films\02-overlay-sync\work\matches.json --auto --html --out films\02-overlay-sync\out\review
films\.venv\Scripts\python.exe "$S\review.py" films\03-ai-translation\out\floating-lyrics-ai-translation-1080p60.mp4 --fps 60 --size 1920x1080 --seconds 21.70 --max-peak -1.2 --web --launch --edit films\03-ai-translation\edit.json --cues films\03-ai-translation\work\matches.json --auto --html --out films\03-ai-translation\out\review
films\.venv\Scripts\python.exe "$S\review.py" films\04-lyric-stage-karaoke\out\floating-lyrics-karaoke-stage-1080p60.mp4 --fps 60 --size 1920x1080 --seconds 21.30 --max-peak -1.2 --web --launch --edit films\04-lyric-stage-karaoke\edit.json --cues films\04-lyric-stage-karaoke\work\matches.json --auto --html --out films\04-lyric-stage-karaoke\out\review
films\.venv\Scripts\python.exe "$S\review.py" films\05-local-lrc-oem\out\floating-lyrics-local-lrc-oem-1080p60.mp4 --fps 60 --size 1920x1080 --seconds 20.00 --max-peak -1.2 --web --launch --edit films\05-local-lrc-oem\edit.json --cues films\05-local-lrc-oem\work\matches.json --auto --html --out films\05-local-lrc-oem\out\review
films\.venv\Scripts\python.exe "$S\review.py" films\06-window-customization\out\floating-lyrics-window-customization-1080p60.mp4 --fps 60 --size 1920x1080 --seconds 21.30 --max-peak -1.2 --web --launch --edit films\06-window-customization\edit.json --cues films\06-window-customization\work\matches.json --auto --html --out films\06-window-customization\out\review
```
