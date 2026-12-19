# Floating Lyrics — Master Launch Film Script (`01-launch`)

- **Format**: 1920×1080 (16:9), 60 fps progressive, Rec.709 H.264 MP4 + 48 kHz stereo AAC
- **Duration**: 26.00 seconds (1,560 frames)
- **Score**: *So Good* by LiQWYD (110.0 BPM, CC BY 3.0) — 44 beats (`0.00s–24.00s`) + 2.00s natural chord decay (`24.00s–26.00s`)
- **Sound Design**: Kenney *Interface Sounds* (CC0 1.0) tactile UI contacts + stereo-tracked sweeps aligned to exact action frames

---

## One-Sentence Premise (Silent Test)

Floating Lyrics keeps synchronized lyrics floating over any Android app—letting you nudge timing, read foreign songs with offline pronunciation and AI translation (or your own API key), and expand into a fullscreen word-by-word Karaoke Stage.

## On-Screen Words Alone (Rehearsal Read)

1. `0.25s – 2.30s` — **Synced lyrics. Over any app.**
2. `2.38s – 5.02s` — **Stay in the song. Keep your flow.**
3. `5.12s – 8.68s` — **Nudge timing. Switch versions fast.**
4. `8.95s – 11.40s` — **Read every word. Offline pronunciation.**
5. `11.48s – 13.72s` — **AI translation. Or bring your own key.**
6. `15.48s – 19.45s` — **Fullscreen Lyric Stage. Word-by-word karaoke.**
7. `24.00s – 26.00s` — **Floating Lyrics** / *Your lyrics. Over your apps.* / *Android · Google Play*

---

## Beat-by-Beat Storyboard

| Time (s) | Frames | Music Beat | Visual Action & Product Proof | Audio / Foley Cue |
| --- | --- | --- | --- | --- |
| `0.00–2.35` | `0–141` | Bars 1–2 (Beat 40) | **Hook in Action**: Android phone playing original track *"Small Hours"* in a clean music player. At `0.16s` (f10), the real **Floating Lyrics** dark translucent overlay glides over the screen with app icon + live synced line `The city settles into blue`, repositions smoothly (`1.05–1.55s`) proving draggable floating behavior, and advances to `A little light comes drifting through` at `1.55s` (f93). | Music enters on groove; soft `drop_003` as overlay docks (f14), subtle `tick_001` on lyric advance (f93). |
| `2.35–5.05` | `141–303` | Bars 2–3 (Beat 44) | **Stay Over Any App**: Inside the phone, the user switches apps seamlessly (`Music Player` → `Reading Journal` at f141 → `Discover Feed` at f225) while the Floating Lyrics overlay stays anchored and readable on top, advancing to `We take the long way home tonight`. | Stereo-panned `scroll_003` on app transitions (f141, f225). |
| `5.05–8.73` | `303–524` | Bars 3–4 (Beat 49) | **Timing Nudge & Lyric Switcher**: Smooth focus push onto the Floating Lyrics overlay. Playhead shows `-0.4s lag`; the authentic timing control (`+0.4s`) taps at f362, snapping the mint highlight into exact sync with an emerald contact spill (`fx.spill`). At f403, the Lyric Switcher dropdown opens cleanly below the card (`Live Mix · 1:12` → `Studio Version · 1:08`) and commits at f431, advancing cleanly to `The pages turn, the music stays`. | Crisp `click_002` + `confirmation_002` on sync lock (f362), `tick_001` dropdown open (f403), `switch_004` on version commit (f431). |
| `8.73–11.45` | `524–687` | Bars 5–6 (Beat 56) | **Offline Pronunciation**: Directional band wipe (`fx.bands`) transitions to Korean original song *"밤의 창가 (Night Window)" — Sora Min*. At `9.70s` (f582), `Pronunciation · Offline` activates—instantly revealing inline Revised Romanization with zero server wait, then advancing live at `10.55s` (f633) to `밤하늘 아래 불빛이 번져` (`bam-ha-neul a-rae bul-bi-chi beon-jyeo`). | `maximize_006` on scene wipe (f526), `glass_001` chime on offline pronunciation toggle (f582), `tick_001` on live line advance (f633). |
| `11.45–14.18` | `687–851` | Bars 6–7 (Beat 61) | **AI Translation & Free BYOK**: At `11.45s` (f687), `AI Translate` activates with a clean `Free BYOK · OpenAI / Gemini / Claude` pill—unfolding `Beneath the night sky, city lights bloom` directly beneath the pronunciation. At `12.55s` (f753), the next Korean line (`조용한 바람이 창을 두드려`) arrives already paired with both pronunciation and English translation. | `pluck_001` on translation toggle (f687), subtle `tick_001` on next translated line (f753). |
| `14.18–15.27` | `851–916` | **1-Bar Breath** (Beats 64–67) | **Handoff to Stage**: Music drops into a crisp 1-bar rest. The Floating Lyrics window centers optically, returns to *"Small Hours"*, taps `Lyric Stage`, and blooms outward across the entire 1920×1080 canvas via a luminous emerald advancing matte (`fx.Front`). | Music ducks/breathes naturally; `click_004` on Stage button (f866), `maximize_008` bloom swell leading into f916. |
| `15.27–23.45` | `916–1407` | **Chorus Drop** (Beats 68→76 / 224→231) | **Fullscreen Lyric Stage & Pro Karaoke Mode**: Full-bleed nocturnal emerald/obsidian ambient stage (`/stage`) with `Karaoke · PRO` active. Four original *"Small Hours"* lines glide upward as each word sweeps left-to-right at 60fps from dim white to blazing white with an emerald leading glow: `The city settles into blue` → `A little light comes drifting through` → `We take the long way home tonight` → `And keep the quiet in our sight`. | Full chorus hits cleanly at f916; subtle `glass_004` shimmer at f918; music carries momentum seamlessly across f1178 (`music_cut` Beat 76→224). |
| `23.45–26.00` | `1407–1560` | **Final Chord & Decay** (Beat 232+) | **Clean Brand Lockup**: Dark stage contracts smoothly into the real **Floating Lyrics** app icon (`public/app-icon.png`) on warm paper `#FAFAF8`. Optical-centered lockup (`Floating Lyrics` + `Your lyrics. Over your apps.` + `Android · Google Play`) lands on Beat 44 (`24.00s`, f1440), fully settled by `24.40s` (f1464), and holds **1.60s completely stationary** while the final musical chord decays cleanly to silence. | `confirmation_002` gentle lock chime at f1440; natural music chord decay `24.00s–26.00s`. |

---

## Original Content & Privacy Verification

- **Songs used**: *"Small Hours"* (original lyrics written for `floating-lyric-web`) and *"밤의 창가 (Night Window)"* by *Sora Min* (original fictional Korean lyrics written for this film). Zero copyrighted lyrics or third-party recordings.
- **Privacy**: Zero real user emails, API keys, account credentials, or personal photos appear anywhere in frame.
