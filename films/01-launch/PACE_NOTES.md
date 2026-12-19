# Pace & Visual Audit Notes — V2 Cinema Rebuild (`01-launch`)

## V1 → V2 Architectural Transformation
- **Eliminated**: boxed beige slide containers, pinned top PowerPoint captions, and flat cartoon phone wireframes.
- **Upgraded**: 7 distinct full-bleed cinema beats alternating deep obsidian (`#090D0C`), multi-depth shutter-blurred parallax, radiant warm architectural studio paper (`#FAFAF8`), deep nocturnal slate (`#0D1513`), full-bleed optical-DOF Concert Karaoke Stage, and sculptural paper finale — driven directly by Cinetic v3 `fx.split`, `fx.stamp`, `fx.bands`, `fx.coarse_cut`, `fx.Transfer`, `fx.Front.from_mask`, `fx.spill`, `fx.rack`, and `kinetic.SharedText`.
- **Visual Director Self-Audit Fixes Applied Before Final Render**:
  1. Replaced stepped vector shadows on bright studio paper with true OpenCV Gaussian-blurred two-layer photographic shadows (`draw_soft_shadow`) in Beat 3 macro & Beat 7 sculptural 168px icon.
  2. Removed artificial rectangular green spill outline around the Beat 1 `fx.split` seam.
  3. Upgraded `emerald_contact_spill` to true rounded-rect Skia rim masks matching pill geometry.
  4. Refined Beat 5 cellular `fx.Front.from_mask` to micro-cells (`cell=7, width=0.036`) while fading peripheral Beat 4 chrome out cleanly before eruption.
  5. Widened Beat 6 Karaoke syllable `fx.spill` crop (`rx=280, ry=190`) and tuned warm-mint anamorphic halation (`gain=0.34`) so zero crop edge is ever visible.

## Final V2 Verification Metrics (`floating-lyrics-launch-1080p60.mp4`)
- **`tempo.py --tail 1.6`**:
  - `median changed area`: **`2.0%`** (3.3× higher visual momentum than V1's `0.6%`)
  - `under 1%`: `24.6%` (improved from `56.6%`); `at least 8%`: `28.0%` (improved from `12.4%`)
  - Strongest passage: `5.3–6.7s` (f318–402, `29.7%` — multi-depth parallax slicing via `fx.bands` into bright studio macro)
  - Quietest reading hold: `12.6–14.0s` (f756–840, `0.0%` — intentional 1.4s reading window on completed Korean Hangul + Offline Pronunciation + AI Translation + Free BYOK pills right before Beat 5 erupts)
- **`review.py --web --launch --auto --html`**:
  - **0 errors**, **0 irregular timestamps**, **0 doubled frames**, **0 review questions**
  - `1920×1080`, `60.0 fps` progressive, `1,500 frames` (`25.00s`), H.264 `yuv420p` SAR `1:1`
  - Limited-range Rec.709 (`1/1/1/0`) verified in both container `colr` box and first AVC SPS
  - 48 kHz stereo AAC (`offset_ms: 0.0`), **`-14.4 LUFS` integrated**, **`-1.2 dBTP` true peak** (*Pool* by KV CC BY 4.0 @ 129 BPM + original procedural studio foley)
- **`study.py`**:
  - Final sculptural brand lockup optical center offset: **`[0.0%, -1.01%]`**, `0` broad scale reversals, `1.60s` completely stationary closing hold (`f1404–f1500`).
