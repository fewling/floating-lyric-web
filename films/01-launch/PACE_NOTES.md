# Pace & Editorial Review Notes (`01-launch`)

## Rough Cut (`tempo.py --tail 1.6`)
- `median changed area: 0.4%`, `under 1%`: `63.2%`, `at least 8%`: `12.0%`
- Flagged quiet passages:
  - `0.4–3.1s` (f24–186, mean `0.5%`): long static hold after overlay docked before first app switch.
  - `6.6–8.0s` (f396–480, mean `0.1%`): quiet gap between timing nudge lock and version pill text swap.
  - `10.0–11.4s` (f600–684, mean `0.3%`): Korean line sat still between pronunciation unfold and AI translation toggle.
- Strongest passage: `13.7–15.1s` (f822–906, mean `19.4%`) — stage bloom transition.

## Tightening Applied for Final Master
1. **Opening (`0.4–3.1s`)**: Added subtle draggable repositioning of the Floating Lyrics card (`1.05–1.55s`) right after docking and pulled the `Music Player → Journal` app switch forward to `2.35s` (f141) and `Journal → Discover` to `3.75s` (f225).
2. **Sync & Switcher (`6.1–8.7s`)**: Added an authentic floating **Lyric Switcher dropdown** (`Live Mix · 1:12` → `Studio Version · 1:08`) anchored cleanly below the `Version: Studio` pill (zero lyric occlusion), committing at f431 and advancing the lyric line live.
3. **Offline Pronunciation (`9.0–11.4s`)**: Added a live Korean lyric advance at `10.55s` (f633) while Offline Pronunciation is active, proving real-time local romanization before AI Translation + Free BYOK unfolds at `11.45s` (f687).

## Final Master (`floating-lyrics-launch-1080p60.mp4`)
- `tempo.py --tail 1.6`: `median changed area: 0.6%`, `under 1%`: `56.6%`, `at least 8%`: `12.4%`. Opening `0.0–6.1s` has zero quiet runs; `6.1–8.7s` improved `0.5% → 1.2%`; `9.0–11.4s` improved `0.6% → 0.9%`. Remaining gentle passages (`16.0–17.4s`, `20.0–21.4s`, mean `0.3%`) are deliberate Fullscreen Lyric Stage Karaoke reading sweeps where a calm dark backdrop keeps focus on the 60fps word highlight. Strongest passage: `13.7–15.1s` (`19.5%`).
- `review.py --web --launch --auto`: **0 errors**, **0 review questions**, `1920x1080 @ 60.0fps`, `1560 frames`, `26.00s`, exact limited-range Rec.709 (`1/1/1/0` in both container `colr` and first AVC SPS), 48 kHz stereo AAC (`offset_ms: 0.0`, **`-14.5 LUFS`**, **`-2.0 dBTP`**).
- `study.py`: final brand lockup optical center offset `[0.0%, -0.76%]`, zero broad scale reversals.
