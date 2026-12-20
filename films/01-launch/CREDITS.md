# Credits & Licenses — `01-launch` Master Launch Film (V8)

`01-launch` V8 pairs **bespoke ElevenLabs Music v2.5 commercial BGM tracks** and a **bespoke 8-clip ElevenLabs Sound Effects v3 studio SFX pack** (all cached strictly inside gitignored `films/01-launch/audio/downloads/`), while retaining the verified **Mixkit Free License** commercial fallback (`--preset v7-mixkit --sfx-pack mixkit`). Zero unverified assets, zero raw field-mic recordings, zero synthetic sine chimes.

---

## 1. ElevenLabs Music v2.5 Commercial BGM Options (V8 Audition Pack)

- **Generator**: ElevenLabs Music v2.5 (`eleven_music_v2_5`) via authenticated `elevenlabs` MCP
- **Flow ID**: `0HFG5LlRs8PC9BpybxE7`
- **Settings**: `duration_seconds=29.0`, `lyrics_type="instrumental"`, `instrumental=true` (100% strictly instrumental, zero spoken words or sung lyrics)
- **Credits Used**: **652.5 credits** total (`217.5` credits per track)
- **Cache Location** (gitignored): `films/01-launch/audio/downloads/elevenlabs-options/`

| Preset | Local File | Generation ID | Measured BPM (`rhythm.py`) | Bar 9 Drop | Film Duration | Usage in V8 (`build.py`) |
| --- | --- | --- | --- | --- | --- | --- |
| `option-a` *(default)* | `option-a-apple-pop-124bpm.mp3` | `nj7K705zTAbmCOX9QXhr` | **124.0 BPM** (`b0 = 0.0061s`) | `15.49s` (`f929`) | `28.20s` (`1,692f`) | Unbroken master (`0.00s → 28.20s`), Bar 14 End Mark slam (`25.17s`), 2.00s stationary music-only resolving chord hold |
| `option-b` | `option-b-uk-garage-128bpm.mp3` | `lPWlUkJRz0nb5GrnCAZs` | **128.0 BPM** (`b0 = 0.0073s`) | `15.01s` (`f900`) | `27.40s` (`1,644f`) | Unbroken master (`0.00s → 27.40s`), Bar 14 End Mark slam (`24.38s`), Bar 15 final chord hit (`26.26s`) under 1.98s music-only hold |
| `option-c` | `option-c-future-bass-126bpm.mp3` | `bHLRJbK1eygVRKupgGNW` | **126.05 BPM** (`b0 = 0.0158s`) | `15.25s` (`f915`) | `28.80s` (`1,728f`) | Unbroken master (`0.00s → 28.80s`), Bar 14.5 End Mark slam (`25.72s`), 2.05s music-only hold over full `28.04–28.80s` chord resolve |

---

## 2. Bespoke ElevenLabs Sound Effects v3 Pack (8 Studio Clips · 23 Restrained Cues)

- **Generator**: ElevenLabs Sound Effects v3 (`eleven_text_to_sound_v3`) via authenticated `elevenlabs` MCP
- **Flow ID**: `Xh3wmQIWwJc4BpojyLdA`
- **Credits Used**: **40.7 credits** total across all 8 studio SFX prompts (4 takes generated per prompt; cleanest dry studio take audited & selected for each)
- **Combined ElevenLabs Credits (BGM + SFX)**: **693.2 credits** (`652.5` Music v2.5 + `40.7` SFX v3)
- **Cache Location** (gitignored): `films/01-launch/audio/downloads/elevenlabs-sfx/`
- **Mixing Discipline (`pro_audio.py`)**: Every UI click/detent trimmed to `≤ 140 ms` (`-30 dB` decay `23–50 ms`); sweeps `≤ 310 ms`; `prism_beam_lr` stereo-panned smoothly L→R; restrained `0.80–0.84 events/sec` density; gentle `83–100 ms` musical breath dips before One-Tap Sync & Bar 9 Drop; **100% music-only End Mark** (zero SFX after Bar 13 bezel lock).

| Local File | Generation ID | Mastered Dur / `leadMs` / `-30 dB` Decay | Role in V8 (`build.py`) |
| --- | --- | --- | --- |
| `el-tap-soft.mp3` | `3jcenorJqSr51fBdgBd6` | `98.5 ms` / `2.5 ms` / `23.2 ms` | Ultra-dry haptic tap for player pills, Maps dock, YT Music flip, corner grip, Window Configs tabs & Studio Version lock |
| `el-sync-lock.mp3` | `IXfDzxaSds1BmHheoYIS` | `140.0 ms` / `16.0 ms` / `37.5 ms` | Precision mechanical-glass detent click with subtle low-mid weight on `+0.4s` On-Beat Sync emerald shockwave |
| `el-whoosh-fast.mp3` | `S221KUSfdCbmsxgDtKJA` | `310.0 ms` / `115.0 ms` / `151.4 ms` | Matte commercial air-zoom sweep on 2.5D phone swing, Left→Right polarity slam, Window Configs ejection & One-Tap Sync whip |
| `el-whoosh-short.mp3` | `KnjIHBbnTRJEhNZFOirR` | `187.9 ms` / `92.9 ms` / `63.9 ms` | Tight micro-swipe air flick on Maps macro punch-in, Free-Form Resize pull & Bar 13 Landscape dolly-out |
| `el-prism-beam.mp3` | `mloGWZXdu7iJBsIMh9F6` | `560.0 ms` / `175.0 ms` / `349.3 ms` | Glassy optical laser-scanner sweep, stereo-panned **L→R** in `pro_audio.py` for the Playhead-to-Prism JP AI Translation wipe |
| `el-ink-burst.mp3` | `2CaumZvsCgLdU8yLF0PB` | `290.0 ms` / `115.0 ms` / `146.6 ms` | Crisp satin granular particle scatter on chromatic `fx.Transfer` JP→KR glyph morph |
| `el-drop-impact.mp3` | `iWHTZZrm7Hu3lgaMcZHX` | `459.6 ms` / `41.6 ms` / `329.2 ms` | Tight modern sub-bass impact + clean airy release strictly for the Bar 9 Karaoke Stage cellular eruption |
| `el-shutter-snap.mp3` | `rjeqt5s9RDbGTMoGicyf` | `104.8 ms` / `0.8 ms` / `49.5 ms` | Precision micro-shutter lock snap on Word-by-word Karaoke Aha! punch & Bar 13 titanium bezel lock (final SFX cue) |

---

## 3. Legacy Fallback — Verified Mixkit Commercial Free-License Pack (`--preset v7-mixkit --sfx-pack mixkit`)

Auto-fetched into gitignored `films/01-launch/audio/downloads/mixkit/` when `--preset v7-mixkit` or `--sfx-pack mixkit` is selected:

- **BGM**: *Sophisticated* (Mixkit Stock Music #58, `130.0 BPM`, https://assets.mixkit.co/music/58/58.mp3) — [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree)
- **SFX**: 14 verified Mixkit SFX Free License clips (`#2585`, `#2582`, `#1109`, `#2356`, `#1133`, `#1430`, `#2608`, `#3115`, `#166`, `#175`, `#1490`, `#2303`, `#2299`, `#1143`) — [Mixkit SFX Free License](https://mixkit.co/license/#sfxFree)

---

## 4. Fonts, Brand Marks & Original Copy

- **Typography**: System-installed `Segoe UI` (`segoeui.ttf`, `seguisb.ttf`, `segoeuib.ttf`, `segoeuii.ttf`), `Yu Gothic` (`YuGothM.ttc`, `YuGothB.ttc`), and `Malgun Gothic` (`malgun.ttf`, `malgunbd.ttf`), shaped via HarfBuzz (`uharfbuzz`) and rendered via Skia (`skia-python`).
- **Brand Mark**: Official Floating Lyrics app icon sourced directly from `public/app-icon.png` in this repository.
- **Song Titles & Lyrics**: 100% original, non-copyrighted copy authored specifically for this launch film (*"Small Hours"*, Japanese *"夜風が窓を叩く" / "A night breeze taps the glass"*, Korean *"밤하늘 아래 불빛이 번져" / "Beneath the night sky, city lights bloom"*). Zero third-party copyrighted lyrics, zero personal accounts, zero API keys.
