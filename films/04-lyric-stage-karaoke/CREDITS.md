# Credits & Licenses — `04-lyric-stage-karaoke` (*Fullscreen Lyric Stage & Karaoke Mode*)

All audio assets in `04-lyric-stage-karaoke` are bespoke **ElevenLabs Music v2.5** and **ElevenLabs Sound Effects v3** studio generations cached strictly inside gitignored audio folders.

---

## 1. Bespoke Music Track (ElevenLabs Music v2.5)

- **Generator**: ElevenLabs Music v2.5 (`eleven_music_v2_5`) via authenticated `elevenlabs` MCP
- **Flow ID**: `b7XGIt4D2eyRL7vvHKKz`
- **Generation ID**: `luXGI0mDh1kkOcsI8PMu`
- **Local File (gitignored)**: `films/04-lyric-stage-karaoke/audio/downloads/04-karaoke-stage-125bpm.mp3`
- **Prompt**: *"Euphoric modern melodic house and glossy concert pop-electronic track at 125 BPM, strictly instrumental with no vocals. Warm atmospheric pulse and crisp drums waking immediately from beat one, building smoothly into a massive soaring euphoric chorus drop at 12 seconds with lush stereo synth chords and punchy clean percussion, finishing with a warm clean 2 second resolving chord decay."*
- **Settings**: `duration_seconds=23.0`, `lyrics_type="instrumental"`, `instrumental=true` (audited by ear: 100% strictly instrumental, zero vocals)
- **Measured Tempo**: **125.0 BPM** (`b0 = 0.0089s`, `rhythm.py`), single seamless bar-locked splice (`f0` → `0.0089s` Bars 1–6; `f691` Bar 7 → `23.0489s` soaring chorus running unbroken through the silky resolving chord decay `19.23–21.30s`)
- **Credits Used**: **172.5 credits**

---

## 2. Shared Bespoke Sound Effects Pack (`films/shared/audio/elevenlabs-sfx/`)

Reuses the shared 8-clip **ElevenLabs Sound Effects v3** commercial pack documented in `films/01-launch/CREDITS.md` (flow `Xh3wmQIWwJc4BpojyLdA`, `40.7` credits total across the entire series — `0` additional SFX credits spent for Film `04`).
- **Clips used in `04-lyric-stage-karaoke`**: `el-tap-soft.mp3`, `el-sync-lock.mp3`, `el-whoosh-fast.mp3`, `el-whoosh-short.mp3`, `el-drop-impact.mp3`, `el-shutter-snap.mp3` (`14` restrained cues; `0` SFX during the entire closing End Mark).

---

## 3. Fonts, Brand Marks & Original Copy

- **Typography**: System-installed `Segoe UI`, shaped via HarfBuzz (`uharfbuzz`) and rendered via Skia (`skia-python`).
- **Brand Mark**: Official Floating Lyrics app icon from `public/app-icon.png`.
- **Copy**: 100% original non-copyrighted lyric examples (*"Small Hours"*). Zero `PRO` subscription claims, zero `yt-dlp`/scraping claims, zero persistent `Word-synced`/`AI synced` stage pills.
