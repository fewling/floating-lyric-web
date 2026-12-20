# Credits & Licenses — `06-window-customization` (*Free-Form Resize & Real Window Configs*)

All audio assets in `06-window-customization` are bespoke **ElevenLabs Music v2.5** and **ElevenLabs Sound Effects v3** studio generations cached strictly inside gitignored audio folders.

---

## 1. Bespoke Music Track (ElevenLabs Music v2.5)

- **Generator**: ElevenLabs Music v2.5 (`eleven_music_v2_5`) via authenticated `elevenlabs` MCP
- **Flow ID**: `5hXNEazUmpRaIiBUGMN7`
- **Generation ID**: `DLk3ftrGLtW16o8i1zXY`
- **Local File (gitignored)**: `films/06-window-customization/audio/downloads/06-window-customization-124bpm.mp3`
- **Prompt**: *"Sleek modern studio pop-electronic and bouncy upbeat electronic track at 124 BPM, strictly instrumental with no vocals. Crisp finger snaps, warm glossy Rhodes and synth chords, and a tight bouncy kick groove starting right from beat one, lifting smoothly into a bright energetic chorus around 11 seconds, ending cleanly on a decisive resolving chord hit with a silky 1.8 second tail."*
- **Settings**: `duration_seconds=23.0`, `lyrics_type="instrumental"`, `instrumental=true` (audited by ear: 100% strictly instrumental, zero vocals)
- **Measured Tempo**: **124.0 BPM** (`b0 = 0.0095s`, `rhythm.py`), single seamless bar-locked splice (`f0` → `0.0095s` Bars 1–6; `f697` Bar 7 → `25.171s` bright chorus running unbroken through the warm resolving Rhodes chord decay `18.38–21.30s`)
- **Credits Used**: **172.5 credits**

---

## 2. Shared Bespoke Sound Effects Pack (`films/shared/audio/elevenlabs-sfx/`)

Reuses the shared 8-clip **ElevenLabs Sound Effects v3** commercial pack documented in `films/01-launch/CREDITS.md` (flow `Xh3wmQIWwJc4BpojyLdA`, `40.7` credits total across the entire series — `0` additional SFX credits spent for Film `06`).
- **Clips used in `06-window-customization`**: `el-tap-soft.mp3`, `el-sync-lock.mp3`, `el-whoosh-fast.mp3`, `el-whoosh-short.mp3`, `el-shutter-snap.mp3` (`13` restrained cues; `0` SFX during the entire closing End Mark).

---

## 3. Fonts, Brand Marks & Original Copy

- **Typography**: System-installed `Segoe UI`, `Yu Gothic` (`YuGothB.ttc`), `Malgun Gothic` (`malgunbd.ttf`), and `Microsoft JhengHei` (`msjhbd.ttc`), shaped via HarfBuzz (`uharfbuzz`) and rendered via Skia (`skia-python`).
- **Brand Mark**: Official Floating Lyrics app icon from `public/app-icon.png`.
- **Copy**: 100% original non-copyrighted lyric examples. Zero `Special Settings`, zero `PRO` claims, zero `BYOK`, zero `Offline Pronunciation`.
