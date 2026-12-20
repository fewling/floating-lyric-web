# Credits & Licenses — `01-launch` Master Launch Film (V8 Final · Option B Locked)

`01-launch` V8 Final locks **Option B — Sleek Modern UK Garage / Future Pop (128.0 BPM)** from **ElevenLabs Music v2.5** paired with the **shared bespoke 8-clip ElevenLabs Sound Effects v3 studio pack** (`films/shared/audio/elevenlabs-sfx/`), while retaining `--preset option-a | option-c | v7-mixkit` and `--sfx-pack mixkit` fallback support. All generated/third-party audio is strictly gitignored.

---

## 1. Locked Master Music Track (ElevenLabs Music v2.5)

- **Generator**: ElevenLabs Music v2.5 (`eleven_music_v2_5`) via authenticated `elevenlabs` MCP
- **Flow ID**: `0HFG5LlRs8PC9BpybxE7`
- **Settings**: `duration_seconds=29.0`, `lyrics_type="instrumental"`, `instrumental=true` (100% strictly instrumental, zero vocals)
- **Audition Batch Credits**: **652.5 credits** total across all 3 audition tracks (`217.5` credits / track)

| Preset | Local File (gitignored) | Generation ID | Measured BPM (`rhythm.py`) | Bar 9 Drop | Film Duration | Status |
| --- | --- | --- | --- | --- | --- | --- |
| **`option-b`** | `audio/downloads/elevenlabs-options/option-b-uk-garage-128bpm.mp3` | `lPWlUkJRz0nb5GrnCAZs` | **128.0 BPM** (`b0 = 0.0073s`) | `15.00s` (`f900`) | `27.40s` (`1,644f`) | **Locked Master Default** |
| `option-a` | `audio/downloads/elevenlabs-options/option-a-apple-pop-124bpm.mp3` | `nj7K705zTAbmCOX9QXhr` | `124.0 BPM` (`b0 = 0.0061s`) | `15.48s` (`f929`) | `28.20s` (`1,692f`) | Audition option |
| `option-c` | `audio/downloads/elevenlabs-options/option-c-future-bass-126bpm.mp3` | `bHLRJbK1eygVRKupgGNW` | `126.05 BPM` (`b0 = 0.0158s`) | `15.25s` (`f915`) | `28.80s` (`1,728f`) | Audition option |

---

## 2. Shared Bespoke ElevenLabs Sound Effects v3 Pack (`films/shared/audio/elevenlabs-sfx/`)

- **Generator**: ElevenLabs Sound Effects v3 (`eleven_text_to_sound_v3`) via authenticated `elevenlabs` MCP
- **Flow ID**: `Xh3wmQIWwJc4BpojyLdA`
- **Credits Used**: **40.7 credits** total (8 studio prompts × 4 takes audited; cleanest dry studio take promoted for each clip)
- **Shared Series Usage**: Reused across Films `01`–`06` via `films/shared/pro_audio.py` (`prepare_elevenlabs_sfx`)

| File | Generation ID | Mastered Dur / `leadMs` / `-30 dB` Decay | Role in `01-launch` (`23` cues = `0.84/s`) |
| --- | --- | --- | --- |
| `el-tap-soft.mp3` | `3jcenorJqSr51fBdgBd6` | `98.5 ms` / `2.5 ms` / `23.2 ms` | Ultra-dry haptic tap (player pills, Maps dock, YT Music flip, corner grip, Window Configs tabs, Studio Version lock) |
| `el-sync-lock.mp3` | `IXfDzxaSds1BmHheoYIS` | `140.0 ms` / `16.0 ms` / `37.5 ms` | Precision mechanical-glass detent click on `+0.4s` On-Beat Sync shockwave |
| `el-whoosh-fast.mp3` | `S221KUSfdCbmsxgDtKJA` | `310.0 ms` / `115.0 ms` / `151.4 ms` | Matte commercial air-zoom sweep (2.5D phone swing, Left→Right slam, Window Configs ejection, One-Tap Sync whip) |
| `el-whoosh-short.mp3` | `KnjIHBbnTRJEhNZFOirR` | `187.9 ms` / `92.9 ms` / `63.9 ms` | Tight micro-swipe air flick (Maps punch-in, Free-Form Resize pull, Bar 13 Landscape dolly-out) |
| `el-prism-beam.mp3` | `mloGWZXdu7iJBsIMh9F6` | `560.0 ms` / `175.0 ms` / `349.3 ms` | Glassy optical scanner sweep, stereo-panned **L→R** in `pro_audio.py` for Playhead-to-Prism JP AI Translation wipe |
| `el-ink-burst.mp3` | `2CaumZvsCgLdU8yLF0PB` | `290.0 ms` / `115.0 ms` / `146.6 ms` | Crisp satin granular scatter on chromatic `fx.Transfer` JP→KR glyph morph |
| `el-drop-impact.mp3` | `iWHTZZrm7Hu3lgaMcZHX` | `459.6 ms` / `41.6 ms` / `329.2 ms` | Tight sub-bass impact + clean airy release strictly on Bar 9 Karaoke Stage eruption |
| `el-shutter-snap.mp3` | `rjeqt5s9RDbGTMoGicyf` | `104.8 ms` / `0.8 ms` / `49.5 ms` | Precision micro-shutter lock snap on Word-by-word Karaoke Aha! punch & Bar 13 titanium bezel lock *(final SFX cue)* |

---

## 3. Legacy Fallback — Verified Mixkit Commercial Free-License Pack

Available via `--preset v7-mixkit --sfx-pack mixkit` (auto-cached in gitignored `audio/downloads/mixkit/`):
- **BGM**: *Sophisticated* (Mixkit Stock Music #58, `130.0 BPM`, [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree))
- **SFX**: 14 verified Mixkit SFX Free License clips ([Mixkit SFX Free License](https://mixkit.co/license/#sfxFree))

---

## 4. Fonts, Brand Marks & Original Copy

- **Typography**: System-installed `Segoe UI`, `Yu Gothic`, `Malgun Gothic`, and `Microsoft JhengHei`, shaped via HarfBuzz (`uharfbuzz`) and rendered via Skia (`skia-python`).
- **Brand Mark**: Official Floating Lyrics app icon from `public/app-icon.png`.
- **Copy**: 100% original non-copyrighted lyric examples (*"Small Hours"*, *"夜風が窓を叩く"*, *"밤하늘 아래 불빛이 번져"*). Zero `PRO` subscription claims, zero dropped features, zero personal accounts or keys.
