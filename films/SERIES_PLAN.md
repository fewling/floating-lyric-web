# Floating Lyrics — Promo Film Series Plan (`02`–`05`)

All films in the series share the locked visual design system in `films/shared/` (warm paper `#FAFAF8`, deep ink `#1D1D1F`, emerald `#087C59`, dark glass overlay `#1C2825` with `#B9EDCE` active lyric band, nocturnal `/stage` canvas, verified sans-serif `Segoe UI` + `Malgun Gothic`, and the official `public/app-icon.png` mark) and ship as **1920×1080 @ 60fps progressive Rec.709 H.264 MP4 + 48 kHz stereo AAC**, English on-screen copy readable on mute.

To prevent cookie-cutter demos, each film uses a **distinct opening mechanism, distinct midpoint transformation, and a distinct cleared music track** from the Cinetic Studio catalog (never reusing *So Good* from `01-launch`).

---

## Series Overview Matrix

| Film | Target Length | Core Promise (Silent Read) | Distinct Opening (0–2s) | Midpoint Transformation | Distinct Music Direction (`catalog.json`) |
| --- | --- | --- | --- | --- | --- |
| **`01-launch`** *(Shipped)* | 26.0s | Complete Android companion: overlay, sync, language, and karaoke stage. | Phone already playing; overlay docks in over active player. | Overlay card blooms on 1-bar breath into full-bleed Karaoke Stage (`fx.Front`). | *So Good* — LiQWYD (CC BY 3.0, 110 BPM) |
| **`02-overlay-sync`** | 20.0s | Instant clean lyric matching over any player, tuned to your exact recording. | **Interrupted dirty metadata**: raw player title `Midnight Drive (Official Video) [4K Remaster]` strips noise tokens in-place (`kinetic.SharedText`) into `Midnight Drive` and snaps live lyrics immediately. | **Split-rail comparison (`fx.split`)**: two timing rails (`-0.6s drift` vs `0.0s locked`) converge on a single playhead beat, followed by a rapid 3-card Lyric Switcher carousel + App Filter toggle (`Spotify ✓`, `YouTube Music ✓`, `Podcasts ✕`). | *Origami* — Scott Buckley (CC BY 4.0, playful jazz-electronic groove) |
| **`03-translation-byok`** | 20.0s | Understand any foreign song instantly—offline pronunciation plus AI translation or your own key free. | **Three scripts in one baseline**: rapid alternating stack (`Korean Hangul`, `Japanese Kana`, `Mandarin Hanzi`) resolves on frame 40 as instant `0ms Offline` romanization/pinyin unfolds underneath with zero spinner. | **Direct-route architecture diagram → real UI (`fx.bands`)**: a clean encrypted `Android Keystore` capsule (`Free BYOK · OpenAI / Gemini / Claude`) slides directly into the live overlay translation drawer, switching side-by-side vs stacked modes while showing unmodified catalog cache vs private local `.lrc` protection. | *Eunoia* — Nihilore (CC BY 4.0, plucked melodic synth pulse) |
| **`04-lyric-stage-karaoke`** | 20.0s | Turn your phone into a nocturnal 60fps word-by-word Karaoke & Standby Lyric Stage. | **Open inside dark `/stage` from frame 0**: dim ambient album glow wakes on the first beat as `KaraokeInterludeDots` count down into a blazing 60fps word-by-word sweep. | **Dual-tier timing handoff (`fx.coarse_cut` + `fx.spill`)**: show a `.elrc` local file (instant 0ms Tier 0) and an `AI Timed` cache-hit track seamlessly hot-swapping from line-level to word-level sweep, then rotating cleanly into horizontal **Standby / Desk Mode** (`landscape` ambient lyrics). | *Designed* — KV (CC BY 4.0, 125 BPM bright melodic house) |
| **`05-local-lrc-oem`** | 18.0s | Bring your own `.lrc` library and keep background sync rock-solid on every Android phone. | **File-to-stage imprint (`motion.imprint`)**: raw `[00:04.00] The city settles into blue` text stamps directly out of a `.lrc` / `.elrc` file picker into the searchable Local Lyrics Library. | **Traffic-light recovery sweep (`fx.Front`)**: the authentic *"Why did lyrics stop?"* 5-check Health Troubleshooter flips two amber OEM flags (`Notification Listener`, `Xiaomi / Samsung Battery Survival`) to green in two 1-tap beats—no background disconnects, Play-safe deep links only. | *Clockwork* — Soularflair (CC BY 4.0, crisp mechanical chilled electronica) |

---

## Shared Production Guardrails for `02`–`05`

1. **Shared Foundation (`films/shared/`)**: Import `tokens`, `typography`, `surfaces`, and `transitions` directly so brand ink, icon geometry, and end-lockup optical centering remain identical across all 5 videos.
2. **Series Audio Exclusion**: Run `sound.py suggest music --used films/01-launch/CREDITS.md` (and prior films' `CREDITS.md`) before booking any track for films `02`–`05`. Keep all downloads under `films/<id>/audio/downloads/` (gitignored).
3. **Mandatory Verification Gate per Film**: Every film ships with `SCRIPT.md`, `edit.json` (0 review questions on `review.py --plan`), `CREDITS.md`, `tempo.py` pace report, full `review.py --web --launch --auto --html` check, `contact-sheet.png`, and 5 visually inspected 1080p hero stills.
4. **Honest Claims & Original Content**: Continue using 100% original non-copyrighted lyric examples, Play-policy-accurate disclosures (no external payment links, read-only battery status checks, accurate Free vs Pro vs BYOK distinctions), and zero personal credentials or accounts in frame.
