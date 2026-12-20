# Pace & Verification Report — Floating Lyrics Launch Film V6 (`01-launch`)

## Export & Signal Verification (`review.py --web --launch --auto --html`)
- **Output**: `films/01-launch/out/floating-lyrics-launch-1080p60.mp4`
- **Resolution & Rate**: `1920×1080`, `60.0 fps` progressive (`1,536 frames`, exact `25.600s` video and audio duration, `offset_ms: 0.0`)
- **Color Pipeline**: Limited-range Rec.709 verified across container (`1/1/1/0`), first AVC SPS (`1/1/1/0`), and decoded stream (`bt709 / bt709 / bt709 / tv`)
- **Codec & Integrity**: `h264 (yuv420p)`, `0` errors, `0` irregular timestamps, `0` doubled frames, `0` near-solid runs
- **Audio Mix**: Stereo 48 kHz AAC — **`-14.1 LUFS`** integrated (target `-14.5 to -14.0 LUFS`), **`-1.5 dBTP`** true peak (`< -1.2 dBTP`), scored on exact 100.0 BPM (*Resonance* by Scott Buckley, CC BY 4.0) + 12 real studio-miked CC0 recordings (`BigSoundBank` & `Freesound CC0` via `films/shared/pro_audio.py`), 3 commercial breath/mute-drops (`f714–720`, `f860–866`, `f1072–1080`), sidechain ducking, and L→R stereo panning
- **Programmatic Audio Telemetry**:
  - Instant Frame-0 Hook (`0.0–0.5s`): `-18.0 dB`
  - Mute-Drop 1 (`11.90–12.00s`, `-24.8 dB`) → Polarity Slam (`12.00–12.15s`, `-14.1 dB`, `+10.7 dB` punch)
  - Breath Dip 2 (`14.33–14.43s`, `-25.7 dB`) → Playhead-to-Prism L→R Glass Sweep (`14.90–15.40s`, `-24.0 dB`)
  - Beat-Stop 3 + Reversed Metro Hydraulic Riser (`17.87–18.00s`) → Climax Drop (`18.00–18.40s`, `-13.6 dB`)
  - Final Converging Shutter Slam (`22.80–23.20s`, `-18.5 dB`) → Clean Tail Decay (`24.80–25.55s`, `-48.7 dB`)
- **Editorial Coverage (`edit.json`)**: `20.42s` of product, action, or result across `9` named features, **`0` review questions**

## Pace Audit (`tempo.py --tail 1.6`)
- **Median Changed Area**: **`3.6%`** (+56% higher dynamic visual energy than V5's `2.3%`!; `>= 8%` in `21.8%` of comparisons, `< 1%` in `31.1%`)
- **Strongest Visual Passage**: `20.2–21.6s` (`f1212–f1296`, **`mean 26.4%`**) — Beat 5B dynamic indigo/violet/amber concert sweep flowing seamlessly into the physical shrink-into-titanium-bezel Landscape Standby phone match-cut!
- **Top Transition Peaks (`review.py largest_changes`)**: `f720` (Whip-Zoom Polarity Slam), `f330` (Left→Right Phone Shift), `f430` (Elastic Resize Whip-Pull), `f1369` (Converging Shutter Slam), `f1085` (Karaoke Cellular Drop), `f1260` (Shrink-Into-Bezel Match-Cut), `f128` (2.5D Perspective Seam Crack), `f939` (Playhead-to-Prism Laser Wipe completion).

## Motion & Framing Audit (`study.py`)
- **Broad Scale Changes**: `[]`
- **Direction Changes**: `[]`
- **Share of Intervals Tracked**: `0.7137`
- **Final Optical Lockup (`f1440–f1536`, `1.60s` completely stationary hold)**: `offset_percent: [0.0, -1.01]` (`0.0%` horizontal, `-1.01%` vertical — optically dead-centered, zero drift)
