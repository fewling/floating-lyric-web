# Pace & Verification Report — Floating Lyrics Launch Film V5 (`01-launch`)

## Export & Signal Verification (`review.py --web --launch --auto --html`)
- **Output**: `films/01-launch/out/floating-lyrics-launch-1080p60.mp4`
- **Resolution & Rate**: `1920×1080`, `60.0 fps` progressive (`1,620 frames`, exact `27.000s` video and audio duration, `offset_ms: 0.0`)
- **Color Pipeline**: Limited-range Rec.709 verified across container (`1/1/1/0`), first AVC SPS (`1/1/1/0`), and decoded stream (`bt709 / bt709 / bt709 / tv`)
- **Codec & Integrity**: `h264 (yuv420p)`, `0` errors, `0` irregular timestamps, `0` doubled frames, `0` near-solid runs
- **Audio Mix**: Stereo 48 kHz AAC — **`-14.3 LUFS`** integrated (target `-15 to -14 LUFS`), **`-1.8 dBTP`** true peak (`< -1 dBTP`), scored on exact 129.0 BPM (*Pool* by KV, CC BY 4.0) with harmonic downbeat splices (`f558` → `b12`, `0.882` match; `f1340` → `b284`, `0.894` match) + 100% original procedural studio foley (`films/shared/foley.py`)
- **Editorial Coverage (`edit.json`)**: `21.73s` of product, action, or result across `9` named features, **`0` review questions**

## Pace Audit (`tempo.py --tail 1.6`)
- **Median Changed Area**: **`2.3%`** (`>= 8%` in `17.5%` of comparisons, `< 1%` in `32.9%`)
- **Strongest Visual Passage**: `21.3–22.7s` (`f1278–f1362`, **`mean 21.4%`**) — Beat 5B dynamic indigo/violet/amber concert sweep pulling smoothly back into the horizontal Landscape Standby Android phone!
- **Quietest Intentional Passages**:
  - `0.1–1.9s` (`f6–114`, `mean 0.5%`): clean reading window on `"Any music player."` as the 6 player pills snap rhythmically on 129 BPM half-beats
  - `2.3–4.4s` (`f138–264`, `mean 1.6%`) and `4.7–6.3s` (`f282–378`, `mean 1.3%`): sculptural obsidian Android phone anchored cleanly left-of-center for live Chat typing and Maps touch-drag nudge
  - `22.7–24.1s` (`f1362–1446`, `mean 1.0%`): settled Landscape Standby Android phone on reflective desk sweeping the final line cleanly before the finale parting
- **Act 2 Free-Form Resize & Window Configs Tab (`7.80s–12.20s`)**: Zero dead-air flags — continuous corner-grip stretch + live 3-section Window Configs morph keeps visual energy high while remaining crisp and legible on mute.

## Motion & Framing Audit (`study.py`)
- **Broad Scale Changes**: `[]` (no accidental framing jumps)
- **Direction Changes**: `[]`
- **Share of Intervals Tracked**: `0.71`
- **Final Optical Lockup (`f1524–f1620`, `1.60s` completely stationary hold)**: `offset_percent: [0.0, -1.01]` (`0.0%` horizontal, `-1.01%` vertical — optically dead-centered, zero drift, clean natural reverb decay to digital silence)
