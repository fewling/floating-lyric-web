# Floating Lyrics — Master Launch Film V3 Script (`01-launch`)

- **Format**: 1920×1080 (16:9), 60 fps progressive, Rec.709 H.264 MP4 + 48 kHz stereo AAC
- **Duration**: 25.00 seconds (1,500 frames)
- **Score**: *Pool* by KV (129.0 BPM, CC BY 4.0) — unbroken studio build (`0.00s–14.88s`) into the Beat 32 +8 dB Chorus Drop, 0.977 harmonic-phase `music_cut` at f1228 into the natural Beat 48 closing hit (`22.33s`) + clean decay
- **Sound Design**: Original procedural studio foley (`films/shared/foley.py`)

---

## Three Core Product Truths Delivered in Act 1 (`0.00s–9.30s`)

1. **Works with ALL Android music players**: Instant frame-0 hook **`Any music player.`** snapping **Spotify**, **YouTube Music**, **Apple Music**, **SoundCloud**, **Tidal**, and **Local FLAC / MP3** on 129 BPM half-beats, reinforced later by a live `Spotify → YouTube Music` badge flip mid-scroll.
2. **Clearly on an Android PHONE**: Photoreal obsidian-titanium Android handset (`424×906 px`, ~84% canvas height, brushed metallic rail, physical side buttons, `9:41 · 5G` status bar, punch-hole camera, Android bottom gesture nav bar) framed asymmetrically in dark studio lighting with crisp negative-space copy on the right (zero PowerPoint headers!).
3. **Minimal disruption over whatever you're doing**: Ultra-slim (~98px tall, ~11% screen height) translucent dark-glass Floating Lyrics strip floating effortlessly over live **Chat typing**, smoothly gliding out of the way via a delicate touch-ripple when **Maps**' green turn-by-turn banner appears, and staying crisp over a **bright scrolling Article**.

---

## Beat-by-Beat Storyboard

| Time (s) | Frames | Beat (129 BPM) | Visual Action & Cinetic v3 Mechanism | Studio Audio / Foley |
| --- | --- | --- | --- | --- |
| `0.00–2.62` | `0–157` | Beats 0–5.6 | **Beat 1 · "Any Music Player." Hook**: Deep obsidian `#090D0C`. Giant `128px` **`Any music player.`** while 6 recognizable player pills (`Spotify`, `YouTube Music`, `Apple Music`, `SoundCloud`, `Tidal`, `Local FLAC / MP3`) snap on 129 BPM half-beats. At f126 (`2.10s`), **`fx.split`** rips open cleanly onto the sculptural obsidian-titanium Android phone. | Crisp `taptic_click` rhythmic player snaps (f14, f42, f70) + `air_whoosh` on `fx.split` (f140). |
| `2.62–9.18` | `157–551` | Beats 5.6–19.7 | **Beat 2 · Sculptural Obsidian Android Phone · Minimal Disruption**: Asymmetric studio layout (phone at `x=35%`, negative-space copy at `x=54–92%`). **App 1 (`2.62–4.88s`)**: live dark Chat scrolling + typing (`"On your phone. Over any app."`). **App 2 (`4.88–7.22s`)**: Android gesture-bar swipe into dark Maps (`200 m · Turn right on Harbor Blvd`); delicate translucent touch-ripple glides slim lyric strip neatly below the green turn banner (`"Never in your way."`). **App 3 (`7.22–9.18s`)**: Android gesture swipe into scrolling bright editorial Article while source badge flips live `Spotify → YouTube Music` (`"Keep scrolling. Stay in sync."`). | Stereo-left `air_whoosh` on Android gesture swipes (f302, f442), `taptic_click` on Maps nudge dock (f366) & live YouTube Music flip (f478). |
| `9.18–11.88` | `551–713` | Beats 19.7–25.5 | **Beat 3 · Bright Studio 2.2× Macro Sync & Auto-Clean**: **`fx.bands`** horizontal slice onto warm architectural paper `#FAFAF8` with silky Gaussian shadow. `Midnight Drive (Official MV) [4K]` cleans live via **`kinetic.SharedText`** into `Midnight Drive` (`Auto-cleaned`), `+0.2s` locks on Beat 22.5 (f628) with rounded **`fx.spill`**, and `Studio Version ✓` commits at f670. | `band_slice` (f561), `taptic_click` (f602), `sync_lock` (f628), `taptic_click` (f670). |
| `11.88–14.42` | `713–865` | Beats 25.5–31 | **Beat 4 · Foreign Lyrics · `fx.Transfer` Pronunciation & Free BYOK**: **`fx.coarse_cut`** enters deep nocturnal slate. `82px` Korean Hangul **`밤하늘 아래 불빛이 번져`** releases real ink particles via **`fx.Transfer`** into emerald **`bam-ha-neul a-rae bul-bi-chi beon-jyeo`** and italic **`Beneath the night sky, city lights bloom`**, while 3 frosted glass pills **`fx.rack`** into focus (`0ms Offline Pronunciation` · `AI Translation` · `Free BYOK · OpenAI / Gemini / Claude`). | `band_slice` (f720), warm major-9th `ink_shimmer` (f754, f798). |
| `14.42–15.05` | `865–903` | Beats 31–32.5 | **Beat 5 · Cellular `fx.Front.from_mask` + `fx.spill` Stage Eruption**: Emerald bar charges and erupts edge-to-edge in micro-cellular linear light straight onto **Beat 32's +8 dB Chorus Drop (`14.88s`, f893)**. | Deep sub-bass + glass `stage_bloom` peaking at f893. |
| `14.88–22.20` | `893–1332` | Beats 32–47.7 | **Beat 6 · Fullscreen Karaoke Stage**: Zero top caption. Full-bleed nocturnal light mesh + cinema grain, animated `KaraokeInterludeDots`, `88px` bold center lyrics, true optical DOF Gaussian blur on adjacent lines, and 60fps word-by-word sweep with `fx.spill` anamorphic halation. | Full chorus of *Pool* seamless across f1228 `music_cut`. |
| `22.20–25.00` | `1332–1500` | Beat 48+ | **Beat 7 · Sculptural Brand Finale**: **`fx.bands` vertical parting** on Beat 48 final hit (f1340) reveals luminous studio paper. Sculptural `168px` official app icon with silky two-layer Gaussian shadow + gentle specular sweep, tight-tracked `84px` **`Floating Lyrics`**, **`Any player. Any app. Never in your way.`**, and **`Android · Google Play · floating-lyrics.web.app`**, holding **1.60s completely stationary** (`f1404–f1500`). | `band_slice` (f1340) + warm `finale_resolve` chord (f1344) decaying naturally with *Pool*. |
