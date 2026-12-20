# Floating Lyrics — Master Launch Film V5 (`01-launch`)

**Format:** 1920×1080 (16:9 landscape), 60 progressive fps, Rec.709 H.264 MP4 + 48 kHz stereo AAC  
**Duration:** 27.00 seconds (1,620 frames)  
**Music:** *Pool* by KV (CC BY 4.0) — exact 129.0 BPM (`1 beat = 0.4651s`, `1 bar = 1.8605s`), two seamless harmonic downbeat splices (`f558` → `b12` `0.882` match so the Beat 32 `+8 dB` Chorus Drop slams dead-on `f1116 = 18.60s`; `f1340` → `b284` `0.894` match so the natural closing hit `b288` lands dead-on `f1451 = 24.18s`), decaying cleanly to digital silence before the stationary `1.60s` end hold  
**Foley:** 100% original 48 kHz stereo procedural studio sound design (`films/shared/foley.py`)  
**Language:** English UI & editorial copy (100% legible on mute) + authentic Japanese (`夜風が窓を叩く`) and Korean (`밤하늘 아래 불빛이 번져`) AI translation examples  

---

## V5 Product Truth & Creative Upgrades

1. **NEW Act 2 (`7.80s–12.20s`) — Free-Form Window Resize + Real Window Configs Tab Showcase (Audited Directly from `flutter-floating-lyric`):**
   - **Act 2A (`7.80s–9.65s`, `"Resize freely."`)**: Authentic round-ended corner resize grip (`OverlayGeometryHandle` / `_ResizeCornerPainter`) with glowing emerald `fx.spill` stretches the floating window live from a compact 1-line strip (`304×102 dp`) → tall 4-line card (`356×288 dp`) → sleek wide bar (`376×134 dp`) with live adaptive text reflow + `1-tap layout reset`.
   - **Act 2B (`9.65s–12.20s`, `"Style every detail."`)**: Live dark-glass Window Configs Tab cycling through **ALL 3 real non-Special categories** audited from `lib/apps/main/pages/home/_widgets/_window_config_tab.dart`, visually transforming the floating overlay on the Android phone in real time:
     1. **Styling**: `Show window border`, `Use App Color` / `Custom Background & Text Color`, `Window Opacity` (0–100%), `Font Family`, `Maximum Lyric Font Size` (4–72sp), `Text Outline Width & Color`, `Text Alignment` (`Left`, `Center`, `Right`, `Alternating`), and `Reset Overlay Layout`.
     2. **Element Visibilities**: `Show Milliseconds`, `Show Progress Bar`, `Hide "No Lyrics Found"`, `Hide Blank Lines`, `Animated Line Transition`, and `Timing Tolerance` (`-10s` to `+10s`).
     3. **Translation Settings**: `Show Translation`, `Preferred Language`, `Translation Display Mode` (`Stacked` / `Side-by-side`), and `Built-in AI Translator` (`5/day Free · Pro Unlimited · Instant shared cache`).
   - Strictly excludes `Special Settings` (`Ignore Touch` / `Touch Through`) and all dropped concepts.
2. **100% Product Accuracy Sync in Act 4 (`14.90s–18.45s`):**
   - Completely removed dropped **Offline Pronunciation**, romaji/romaja lines, and **BYOK / OpenAI / Gemini / Claude** claims.
   - Showcases **Built-in AI Translation** (`JA → EN` vertical emerald glass-prism scan across `夜風が窓を叩く` → `A night breeze taps the glass`, then `fx.Transfer` glyph particle morph into `KO → EN` `밤하늘 아래 불빛이 번져` → `Beneath the night sky, city lights bloom`) + **`Built-in AI Translation · Shared Instant Cache · Free Daily · Pro Unlimited`**.

---

## Beat-by-Beat Timed Script

| Act / Beat | Time (Frames) | Visual & Motion Architecture | On-Screen Copy | Cinetic `fx.py` / Sound Sync |
|---|---|---|---|---|
| **1A · Any Music Player** | `0.00s – 1.90s` (`f0–113`) | Obsidian studio hook: 128px headline + 6 Android player pills (`Spotify`, `YouTube Music`, `Apple Music`, `SoundCloud`, `Tidal`, `Local FLAC / MP3`) snapping on 129 BPM half-beats. | **Any music player.** / *Reads live Android playback · Zero setup per player* | `taptic_click` snaps (`f11`, `f36`, `f60`) |
| **1B · Over Any App (Phone)** | `1.90s – 7.80s` (`f114–467`) | `fx.split` reveals sculptural obsidian-titanium Android phone (`9:41 · 5G`): live Chat typing → gesture swipe to Maps with touch-ripple banner dodge → gesture swipe to bright Article scroll + `Spotify → YouTube Music` flip. | **On your phone. Over any app.** → **Never in your way.** → **Keep scrolling. Stay in sync.** | `fx.split` (`f114`), gesture `air_whoosh` (`f268`, `f384`), `fx.spill` dock & YT flip |
| **2A · Free-Form Resize** | `7.80s – 9.65s` (`f468–578`) | Glowing round-ended corner resize grip (`_ResizeCornerPainter`) stretches the floating overlay live (`304×102` → `356×288` 4-line card → `376×134` wide bar) with live adaptive reflow + `1-tap layout reset`. | **Resize freely.** / *Drag any corner — lyrics wrap & reflow live.* | `fx.spill` corner grip + `air_whoosh` (`f490`) + `taptic_click` (`f558`) |
| **2B · Window Configs Tab** | `9.65s – 12.20s` (`f579–731`) | Phone slides smoothly left while the sleek 3-section dark-glass **Window Configs** panel cycles `Styling` → `Element Visibilities` → `Translation Settings` (all non-Special controls), morphing the phone's overlay live (border, colors, opacity, outline, alternating alignment, milliseconds, progress bar, stacked/side-by-side translation). | **Style every detail.** / *Window Configs · Real-time overlay preview* | `band_slice` (`f580`), `taptic_click` (`f600`, `f636`, `f684`), `fx.spill` tab highlights |
| **3 · One-Tap Sync** | `12.20s – 14.90s` (`f732–893`) | `fx.bands` slices into bright studio paper (`#FAFAF8`). Live 129 BPM waveform shows `-0.4s early` misalignment → tactile tap hits `+0.4s` (`f822`) snapping dead onto `LYRIC · ON BEAT` (`On beat ✓`) + `Studio Version ✓` (`f844`). | **Off-beat lyrics?** → **Locked in one tap.** | `fx.bands` + `band_slice` (`f741`), `sync_lock` + `fx.spill` (`f822`), `taptic_click` (`f844`) |
| **4 · Built-in AI Translation** | `14.90s – 18.45s` (`f894–1106`) | `fx.coarse_cut` enters nocturnal slate. Vertical emerald glass-prism scan beam (`fx.spill`) sweeps bold Japanese **`夜風が窓を叩く`** revealing `A night breeze taps the glass` live (`JA → EN`), then `fx.Transfer` morphs into Korean **`밤하늘 아래 불빛이 번져`** + `Beneath the night sky, city lights bloom` (`KO → EN`). | **Sing every language.** / `Built-in AI Translation · Shared Instant Cache · Free Daily · Pro Unlimited` | `fx.coarse_cut` (`f900`), `prism_sweep` (`f946`), `fx.Transfer` + `ink_shimmer` (`f1022`), `fx.rack` |
| **5 · 3-Angle Karaoke Climax** | `18.45s – 24.13s` (`f1107–1443`) | Cellular `fx.Front` + `fx.spill` erupts on Beat 40/`b32` Chorus Drop (`f1116`). `Standard line sync` → `Word-by-word Karaoke` Aha! snap (`f1172`, zero persistent `Word-synced`/`AI synced` stage pills) → 2-line dynamic indigo/violet/amber macro sweep with `1.05×` word lift → cinema pull-back (`f1340`) to horizontal **Landscape Standby Android Phone** on reflective desk. | **Fullscreen Karaoke Stage.** / *Every word. Right on the beat.* | `fx.Front.from_mask` + `stage_bloom` (`f1116`), `sync_lock` (`f1172`), `air_whoosh` (`f1342`) |
| **6 · Sculptural End Mark** | `24.13s – 27.00s` (`f1444–1620`) | Vertical `fx.bands` parting dead-on Beat 52/`b288` closing hit (`f1451`) reveals warm studio paper, sculptural `168px` official icon + specular sweep, `84px` **`Floating Lyrics`**, tagline, and Android/Play Store pill settling into a `1.60s` completely stationary optical-centered hold. | **Floating Lyrics** / *Any player. Any app. Never in your way.* / *Android · Google Play · floating-lyrics.web.app* | `fx.bands` (`axis='y'`) + `band_slice` (`f1451`) + `finale_resolve` (`f1455`) |
