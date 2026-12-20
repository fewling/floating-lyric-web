# Credits & Licensing — Floating Lyrics Launch Film V5 (`01-launch`)

All third-party audio sources below were selected from the Cinetic Studio catalog, verified for Creative Commons terms, and kept out of git (`films/.gitignore` excludes `**/audio/downloads/`).

## Music

- **Title**: *Pool*
- **Artist**: KV
- **Source**: https://www.free-stock-music.com/kv-pool.html
- **License**: Creative Commons Attribution 4.0 International (CC BY 4.0) — https://creativecommons.org/licenses/by/4.0/
- **Required Attribution**:
  > Pool by KV | https://www.youtube.com/c/KVmusicprod
  > Royalty Free Music by https://www.free-stock-music.com
  > Creative Commons / Attribution 4.0 International (CC BY 4.0)
- **Edits Made**: Three-segment beat-aligned excerpt (129.0 BPM: `b0` at `0.0536s` → downbeat 8-beat phrase match at frame 558 (`9.30s`) to `b12` at `5.635s` (`0.882` spectral match) so the Beat 32 `+8 dB` Chorus Drop slams dead-on frame 1116 (`18.60s`), then downbeat bar-10 → bar-71 splice at frame 1340 (`22.33s`) to `b284` at `132.147s` (`0.894` spectral match) so the natural closing hit `b288` lands dead-on frame 1451 (`24.18s`) and decays cleanly to digital silence before the stationary `1.60s` end hold), gently ducked for studio foley hits, and two-pass loudness-normalized to −14.5 LUFS integrated / < −1.5 dBTP.

## Sound Effects (Studio Foley)

- **Source**: 100% original procedural studio foley synthesized deterministically by `films/shared/foley.py` (48 kHz stereo PCM: `air_whoosh.wav`, `band_slice.wav`, `taptic_click.wav`, `sync_lock.wav`, `prism_sweep.wav`, `ink_shimmer.wav`, `stage_bloom.wav`, `finale_resolve.wav`).
- **License**: Original project work — zero third-party sound recordings or external clearance required.

## Fonts

- **Segoe UI** (`segoeui.ttf`, `seguisb.ttf`, `segoeuib.ttf`, `segoeuii.ttf`) — Windows system sans-serif typeface (verified sans via `lettering.py --specimen`).
- **Yu Gothic** (`YuGothM.ttc`, `YuGothB.ttc`) — Windows system Japanese sans-serif typeface used for the original Japanese glass-prism lyric scan (`夜風が窓を叩く`).
- **Malgun Gothic** (`malgun.ttf`, `malgunbd.ttf`) — Windows system Korean sans-serif typeface (verified sans via `lettering.py --specimen`) used for the original Korean `fx.Transfer` lyric morph (`밤하늘 아래 불빛이 번져`).

## Brand Assets & Original Example Content

- **App Icon**: Official Floating Lyrics app mark from `public/app-icon.png` (© Felix Wong / Floating Lyrics).
- **UI & Visual System**: Measured full-bleed vector reconstruction grounded in `floating-lyric-web` and `flutter-floating-lyric` (`master` — including `_window_config_tab.dart`, `overlay_layout_settings.dart`, `overlay_geometry_handle.dart`, plus PRs `#387`, `#391`, `#394`), composited with Cinetic Studio v3 (`fx.py`, `kinetic.py`, `lettering.py`, `stage.py`).
- **Original Non-Copyrighted Example Songs & Lyrics**:
  - *"Small Hours"* — original demo lyrics from `floating-lyric-web/public/demo/small-hours.lrc`.
  - *"夜風が窓を叩く"* (*"A night breeze taps the glass"*) — original fictional Japanese lyric line authored specifically for this film.
  - *"밤하늘 아래 불빛이 번져"* (*"Beneath the night sky, city lights bloom"*) — original fictional Korean lyric line authored specifically for this film.
