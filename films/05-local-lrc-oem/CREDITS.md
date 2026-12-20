# Credits & Licenses — `05-local-lrc-oem` (*Local `.lrc` Library & OEM Health Troubleshooter*)

All audio assets in `05-local-lrc-oem` are bespoke **ElevenLabs Music v2.5** and **ElevenLabs Sound Effects v3** studio generations cached strictly inside gitignored audio folders.

---

## 1. Bespoke Music Track (ElevenLabs Music v2.5)

- **Generator**: ElevenLabs Music v2.5 (`eleven_music_v2_5`) via authenticated `elevenlabs` MCP
- **Flow ID**: `1EwuaEJff4YOw5swGLFg`
- **Generation ID**: `DkQXRjpUWgPwEKqb1u0s`
- **Local File (gitignored)**: `films/05-local-lrc-oem/audio/downloads/05-local-lrc-oem-120bpm.mp3`
- **Prompt**: *"Crisp precision modern chilled electronica and tight mechanical tech-house track at 120 BPM, strictly instrumental with no vocals. Clean tactile percussive synth groove and tight bass pulse kicking in immediately from beat one, lifting smoothly into a bright confident melodic resolution at 11.5 seconds, ending on a crisp final resolving chord with a clean 1.8 second studio decay."*
- **Settings**: `duration_seconds=23.0`, `lyrics_type="instrumental"`, `instrumental=true` (audited by ear: 100% strictly instrumental, zero vocals)
- **Measured Tempo**: **120.0 BPM** (`b0 = 0.0054s`, `rhythm.py`), clean 1-bar beat-locked extension (`f0` → `0.0054s`; `f360` → `4.0054s`) landing the track's resolving crash dead-on `f1080` (`18.00s`) across the `2.00s` stationary music-only End Mark hold
- **Credits Used**: **172.5 credits**

---

## 2. Shared Bespoke Sound Effects Pack (`films/shared/audio/elevenlabs-sfx/`)

Reuses the shared 8-clip **ElevenLabs Sound Effects v3** commercial pack documented in `films/01-launch/CREDITS.md` (flow `Xh3wmQIWwJc4BpojyLdA`, `40.7` credits total across the entire series — `0` additional SFX credits spent for Film `05`).
- **Clips used in `05-local-lrc-oem`**: `el-tap-soft.mp3`, `el-sync-lock.mp3`, `el-whoosh-fast.mp3`, `el-whoosh-short.mp3`, `el-drop-impact.mp3`, `el-shutter-snap.mp3` (`13` restrained cues; `0` SFX during the entire closing End Mark).

---

## 3. Fonts, Brand Marks & Original Copy

- **Typography**: System-installed `Segoe UI` and `Yu Gothic` (`YuGothB.ttc`), shaped via HarfBuzz (`uharfbuzz`) and rendered via Skia (`skia-python`).
- **Brand Mark**: Official Floating Lyrics app icon from `public/app-icon.png`.
- **Copy**: 100% original non-copyrighted lyric examples. Play-safe OEM guidance only, zero `PRO` claims, zero personal accounts.
