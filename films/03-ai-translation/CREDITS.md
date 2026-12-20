# Credits & Licenses — `03-ai-translation` (*Built-in AI Translation*)

All audio assets in `03-ai-translation` are bespoke **ElevenLabs Music v2.5** and **ElevenLabs Sound Effects v3** studio generations cached strictly inside gitignored audio folders.

---

## 1. Bespoke Music Track (ElevenLabs Music v2.5)

- **Generator**: ElevenLabs Music v2.5 (`eleven_music_v2_5`) via authenticated `elevenlabs` MCP
- **Flow ID**: `Sk7oEC56E2GG3xfoTevj`
- **Generation ID**: `VyZ9WlWjZQvcFYlMTnSz`
- **Local File (gitignored)**: `films/03-ai-translation/audio/downloads/03-ai-translation-122bpm.mp3`
- **Settings**: `duration_seconds=23.0`, `lyrics_type="instrumental"`, `instrumental=true` (audited by ear: 100% strictly instrumental, zero vocals)
- **Measured Tempo**: **121.95 BPM** (`b0 = 0.0038s`, `rhythm.py`), single seamless bar-locked splice (`f0` → `0.0038s` Bars 1–6; `f709` Bar 7 → `21.652s` shimmering chorus lift running unbroken through the silky `19.91–21.70s` resolving chord decay)
- **Credits Used**: **172.5 credits**

---

## 2. Shared Bespoke Sound Effects Pack (`films/shared/audio/elevenlabs-sfx/`)

Reuses the shared 8-clip **ElevenLabs Sound Effects v3** commercial pack documented in `films/01-launch/CREDITS.md` (flow `Xh3wmQIWwJc4BpojyLdA`, `40.7` credits total across the entire series — `0` additional SFX credits spent for Film `03`).
- **Clips used in `03-ai-translation`**: `el-tap-soft.mp3`, `el-sync-lock.mp3`, `el-whoosh-fast.mp3`, `el-whoosh-short.mp3`, `el-prism-beam.mp3` (stereo-panned **L→R**), `el-ink-burst.mp3`, `el-drop-impact.mp3`, `el-shutter-snap.mp3` (`16` restrained cues; `0` SFX during the entire closing End Mark).

---

## 3. Fonts, Brand Marks & Original Copy

- **Typography**: System-installed `Segoe UI`, `Yu Gothic` (`YuGothB.ttc`), `Malgun Gothic` (`malgunbd.ttf`), and `Microsoft JhengHei` (`msjhbd.ttc`), shaped via HarfBuzz (`uharfbuzz`) and rendered via Skia (`skia-python`).
- **Brand Mark**: Official Floating Lyrics app icon from `public/app-icon.png`.
- **Copy**: 100% original non-copyrighted multilingual lyric examples (*"夜風が窓を叩く" / "A night breeze taps the glass"*, *"밤하늘 아래 불빛이 번져" / "Beneath the night sky, city lights bloom"*, *"星光落進窗邊" / "Starlight spills beside the window"*). Zero `PRO` subscription claims, zero BYOK claims, zero Offline Pronunciation claims, zero personal accounts.
