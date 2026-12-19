# Pace & Verification Report — Floating Lyrics Launch Film V4 (`01-launch`)

## Export & Signal Verification (`review.py --web --launch --auto --html`)
- **Output**: `films/01-launch/out/floating-lyrics-launch-1080p60.mp4`
- **Resolution & Rate**: `1920×1080`, `60.0 fps` progressive (`1,410 frames`, exact `23.500s` video and audio duration, `offset_ms: 0.0`)
- **Color Pipeline**: Limited-range Rec.709 verified across container (`1/1/1/0`), first AVC SPS (`1/1/1/0`), and decoded stream (`bt709 / bt709 / bt709 / tv`)
- **Codec & Integrity**: `h264 (yuv420p)`, `0` errors, `0` irregular timestamps, `0` doubled frames, `0` near-solid runs
- **Audio Mix**: Stereo 48 kHz AAC — **`-14.3 LUFS`** integrated (target `-15 to -14 LUFS`), **`-1.8 dBTP`** true peak (`< -1 dBTP`), scored on exact 129.0 BPM (*Pool* by KV, CC BY 4.0) + 100% original procedural studio foley (`films/shared/foley.py`)
- **Editorial Coverage (`edit.json`)**: `17.8s` of product, action, or result across `7` named features, **`0` review questions**

## Pace Audit (`tempo.py --tail 1.6`)
- **Median Changed Area**: **`2.3%`** (up from `1.9%` in V3; `>= 8%` in `18.4%` of comparisons, `< 1%` in `32.3%`)
- **Strongest Visual Passage**: `17.6–19.0s` (`f1056–f1140`, **`mean 25.1%`**) — Beat 5B dynamic concert palette shift + rapid 60fps word sweep flowing directly into the Beat 5C cinema pull-back onto the horizontal Landscape Standby Android phone!
- **Quietest Intentional Passages**:
  - `0.1–2.1s` (`f6–126`, `mean 0.5%`): clean reading window on `"Any music player."` as the 6 player pills snap rhythmically on 129 BPM half-beats
  - `2.5–5.0s` (`f150–300`, `mean 1.4%`) and `5.3–7.2s` (`f318–432`, `mean 1.0%`): sculptural obsidian Android phone anchored cleanly left-of-center so viewers can clearly watch live Chat typing, the Maps touch-drag nudge, and the slim Floating Lyrics strip without camera shake
- **Zero Dead Air in Beats 3–5**: V4 tightened total runtime by `1.50s` (from `25.0s` → `23.5s`), eliminated static holds in Beat 4 via continuous Japanese glass-prism sweep → Korean `fx.Transfer` morph, and cut the Karaoke Stage from `6.5s` monochrome to a dynamic `5.1s` 3-angle climax.

## Motion & Framing Audit (`study.py`)
- **Broad Scale Changes**: `[]` (no accidental framing jumps)
- **Direction Changes**: `[]`
- **Final Optical Lockup (`f1314–f1410`, `1.60s` completely stationary hold)**: `offset_percent: [0.0, -1.01]` (`0.0%` horizontal, `-1.01%` vertical — optically dead-centered, zero drift, clean natural reverb decay to digital silence)
