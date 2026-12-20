# Credits & Licenses — `01-launch` Master Launch Film (V7)

All third-party audio assets in `01-launch` V7 are **100% verified Mixkit commercial free-license assets** (Stock Music Free License & SFX Free License — human-made commercial recordings, commercial use permitted, no attribution required, zero unverified or "无法反查" assets, zero raw BigSoundBank/Freesound field recordings, zero synthetic sine chimes). All downloads are cached strictly inside gitignored `films/01-launch/audio/downloads/mixkit/`.

---

## 1. Commercial Music Track (Default BGM)

| Track | Source | BPM | URL | License | Usage in V7 |
| --- | --- | --- | --- | --- | --- |
| **Sophisticated** | Mixkit Stock Music (#58) | 130.0 BPM (`b0 = 0.3507s`) | https://assets.mixkit.co/music/58/58.mp3 | [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree) (Commercial, no attribution required) | Single seamless splice: `f0` (`0.00s`) starts dead-on `b008` (`4.043s`, `-10.1 dB` glossy commercial EDM groove); `f997` (`16.62s`, Bar 9) drops into `b200` (`92.6584s`, `+6.5 dB` climax drop) running unbroken through Bar 10 peak (`-4.9 dB`), Bar 11 shrink match-cut, and Bar 12 (`b212 = 98.197s`) natural resolving chord tail over the music-only End Mark. |

> **Optional Custom Music Swap (`--music <path>`):** `films/01-launch/build.py` supports `--music path/to/track.wav` (e.g., a mastered Suno Pro track) with automatic energetic-downbeat entry and smooth 1.5s closing tail fade.

---

## 2. Commercial Studio Sound Effects (14 Verified Mixkit SFX · 21 Restrained Cues)

All 14 SFX clips are verified **Mixkit SFX Free License** commercial sound-design assets ([Mixkit License](https://mixkit.co/license/#sfxFree)), trimmed and measured sample-accurately in `films/shared/pro_audio.py` to strictly obey Cinetic's `sound-design.md` studio mixing rules (dry UI transients `≤ 180 ms` decay at `-30 dB`, sweeps `≤ 340 ms`, restrained `0.85 events/sec` density, **100% music-only final `2.65s` End Mark**).

| Local File | Mixkit ID & Title | Source URL | Role in V7 (`build.py`) |
| --- | --- | --- | --- |
| `mx-2585-switch-tap.mp3` | #2585 — *Modern technology select / Switch tap* | https://assets.mixkit.co/active_storage/sfx/2585/2585-preview.mp3 | Ultra-dry UI tap (`f10` Spotify pill, `f262` Maps lyric dock, `f568` Element Visibilities) |
| `mx-2582-switch-click-quick.mp3` | #2582 — *Light switch quick click* | https://assets.mixkit.co/active_storage/sfx/2582/2582-preview.mp3 | Snappy UI detent (`f30` Apple Music pill, `f440` corner resize grip, `f616` Translation Settings) |
| `mx-1109-ui-select-click.mp3` | #1109 — *UI select click* | https://assets.mixkit.co/active_storage/sfx/1109/1109-preview.mp3 | Crisp UI confirmation (`f50` Tidal & Local pills lock) |
| `mx-2356-ui-popup-dry.mp3` | #2356 — *Dry UI popup* | https://assets.mixkit.co/active_storage/sfx/2356/2356-preview.mp3 | Dry status flip (`f352` YouTube Music flip, `f758` `Studio Version ✓`) |
| `mx-1133-shutter-click.mp3` | #1133 — *Camera shutter click* | https://assets.mixkit.co/active_storage/sfx/1133/1133-preview.mp3 | Tight mechanical camera snap (`f208` Maps 1.16× macro punch-in, `f906` JP→KR `fx.Transfer` burst) |
| `mx-1430-shutter-hard-click.mp3` | #1430 — *Camera shutter hard click* | https://assets.mixkit.co/active_storage/sfx/1430/1430-preview.mp3 | Crisp hard shutter accent (`f516` Styling card ejection, `f1038` 1.16× Word-by-word Karaoke Aha!) |
| `mx-2608-air-zoom-vacuum.mp3` | #2608 — *Air zoom vacuum* | https://assets.mixkit.co/active_storage/sfx/2608/2608-preview.mp3 | Sleek vacuum arrival (`f111` Bar 1 `fx.split` + 2.5D Android phone swing) |
| `mx-3115-fast-transitions-swoosh.mp3` | #3115 — *Fast transitions swoosh* | https://assets.mixkit.co/active_storage/sfx/3115/3115-preview.mp3 | High-velocity sweep (`f321` staggered `fx.bands` shifting phone Left→Right) |
| `mx-166-fast-small-sweep.mp3` | #166 — *Fast small sweep transition* | https://assets.mixkit.co/active_storage/sfx/166/166-preview.mp3 | Elastic sweep (`f417` pull back into Free-Form Resize) |
| `mx-175-sweep-short.mp3` | #175 — *Short sweep transition* | https://assets.mixkit.co/active_storage/sfx/175/175-preview.mp3 | Stereo L→R panned laser beam (`f834` Playhead-to-Prism wipe Bright→Obsidian JP) |
| `mx-1490-fast-whoosh-transition.mp3` | #1490 — *Fast whoosh transition* | https://assets.mixkit.co/active_storage/sfx/1490/1490-preview.mp3 | Clean dolly-out sweep (`f1224` Bar 11 seamless shrink-into-bezel Landscape Standby phone) — final SFX cue in film |
| `mx-2303-futuristic-bass-hit.mp3` | #2303 — *Futuristic bass hit* | https://assets.mixkit.co/active_storage/sfx/2303/2303-preview.mp3 | Tight commercial match-cut hit (`f665` Bar 6 vertical whip polarity slam into One-Tap Sync) |
| `mx-2299-short-bass-hit.mp3` | #2299 — *Short bass hit* | https://assets.mixkit.co/active_storage/sfx/2299/2299-preview.mp3 | Tight low-end lock (`f734` `+0.4s` expanding emerald shockwave beat snap) |
| `mx-1143-cinematic-whoosh-impact.mp3` | #1143 — *Cinematic whoosh deep impact* | https://assets.mixkit.co/active_storage/sfx/1143/1143-preview.mp3 | Trimmed tight strictly for the single hero drop (`f997` Bar 9 Karaoke Stage cellular eruption) |

---

## 3. Fonts, Brand Marks & Original Copy

- **Typography**: System-installed `Segoe UI` (`segoeui.ttf`, `seguisb.ttf`, `segoeuib.ttf`, `segoeuii.ttf`), `Yu Gothic` (`YuGothM.ttc`, `YuGothB.ttc`), and `Malgun Gothic` (`malgun.ttf`, `malgunbd.ttf`), shaped via HarfBuzz (`uharfbuzz`) and rendered via Skia (`skia-python`).
- **Brand Mark**: Official Floating Lyrics app icon sourced directly from `public/app-icon.png` in this repository.
- **Song Titles & Lyrics**: 100% original, non-copyrighted copy authored specifically for this launch film (*"Small Hours"*, Japanese *"夜風が窓を叩く" / "A night breeze taps the glass"*, Korean *"밤하늘 아래 불빛이 번져" / "Beneath the night sky, city lights bloom"*). Zero third-party copyrighted lyrics, zero personal accounts, zero API keys.
