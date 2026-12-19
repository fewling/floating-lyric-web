# Credits & Licensing — Floating Lyrics Launch Film V2 (`01-launch`)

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
- **Edits Made**: Two-segment beat-aligned excerpt (129.0 BPM: source beats 0–44 from `0.0536s` cut seamlessly at frame 1228 to source beat 284 at `132.147s` with 0.977 spectral phase match to preserve the original closing beat at `134.007s` and natural decay), gently ducked for studio foley hits, and two-pass loudness-normalized to −14.5 LUFS integrated / < −1.5 dBTP.

## Sound Effects (Studio Foley)

- **Source**: 100% original procedural studio foley synthesized deterministically by `films/shared/foley.py` (48 kHz stereo PCM: `air_whoosh.wav`, `band_slice.wav`, `taptic_click.wav`, `sync_lock.wav`, `ink_shimmer.wav`, `stage_bloom.wav`, `finale_resolve.wav`).
- **License**: Original project work — zero third-party sound recordings or external clearance required.

## Fonts

- **Segoe UI** (`segoeui.ttf`, `seguisb.ttf`, `segoeuib.ttf`, `segoeuii.ttf`) — Windows system sans-serif typeface (verified sans via `lettering.py --specimen`).
- **Malgun Gothic** (`malgun.ttf`, `malgunbd.ttf`) — Windows system Korean sans-serif typeface (verified sans via `lettering.py --specimen`) used for the original Korean lyric ink-transfer demonstration.

## Brand Assets & Original Example Content

- **App Icon**: Official Floating Lyrics app mark from `public/app-icon.png` (© Felix Wong / Floating Lyrics).
- **UI & Visual System**: Measured full-bleed vector reconstruction grounded in `floating-lyric-web` and `flutter-floating-lyric` (`master` + PRs `#387`, `#391`, `#394`), composited with Cinetic Studio v3 (`fx.py`, `kinetic.py`, `lettering.py`, `stage.py`).
- **Original Non-Copyrighted Example Songs & Lyrics**:
  - *"Small Hours"* — original demo lyrics from `floating-lyric-web/public/demo/small-hours.lrc`.
  - *"Midnight Drive"* by *Hana & The Drift* — original fictional track title for dirty-title cleaning & streaming surface.
  - *"밤의 창가 (Night Window)"* by *Sora Min* — original fictional Korean lyrics authored specifically for this film.
