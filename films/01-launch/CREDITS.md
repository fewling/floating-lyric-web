# Credits & Licensing — Floating Lyrics Launch Film V6 (`01-launch`)

All third-party music and studio-recorded CC0 sound effects below are sourced directly from Cinetic Studio's verified `catalog.json`, cleared for Creative Commons / CC0 use, and kept out of git (`films/.gitignore` excludes `**/audio/downloads/`).

## Music

- **Title**: *Resonance*
- **Artist**: Scott Buckley
- **Source**: https://www.scottbuckley.com.au/library/resonance/
- **License**: Creative Commons Attribution 4.0 International (CC BY 4.0) — https://creativecommons.org/licenses/by/4.0/
- **Required Attribution**:
  > 'Resonance' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au
- **Edits Made**: Three-segment beat-locked cut on exact 100.0 BPM (`1 beat = 0.600s`, `1 bar = 2.400s`): starts dead-on the punchy dark-electronic groove downbeat (`12.095s`) at frame 0, slams into the +7.0 dB climax drop (`220.470s`) at frame 1080 (`18.00s`), and lands on the crest-8.66 final resolving impact (`258.890s`) at frame 1368 (`22.80s`) decaying cleanly to digital silence before the stationary end hold; carved with 3 short commercial breath/mute-drops before major slams (`f714–720`, `f860–866`, `f1072–1080`), sidechain-ducked under hero foley hits, and two-pass loudness-normalized to −14.2 LUFS integrated / < −1.2 dBTP.

## Real Studio-Recorded Sound Effects (CC0 — BigSoundBank & Freesound)

Processed and transient-aligned by `films/shared/pro_audio.py` (48 kHz stereo PCM, stereo motion panning, physical 62→31 Hz cinema sub-punch layered under slate impacts):

- **Short air pass (`whoosh-7-s1800`)** — Joseph Sardin / BigSoundBank — CC0 — https://bigsoundbank.com/whoosh-7-s1800.html
- **Air pass (`whoosh-8-s1801`, reversed for pre-cut suction risers)** — Joseph Sardin / BigSoundBank — CC0 — https://bigsoundbank.com/whoosh-8-s1801.html
- **Train brakes and motor (`metro-stopping-and-leaving-s3043`, reversed & band-passed for 1.2s hydraulic sub-riser)** — Joseph Sardin / BigSoundBank — CC0 — https://bigsoundbank.com/metro-stopping-and-leaving-s3043.html
- **Apple Magic Mouse single click (`apple-magic-mouse-single-click-s1742`)** — Joseph Sardin / BigSoundBank — CC0 — https://bigsoundbank.com/apple-magic-mouse-single-click-s1742.html
- **Pen click (`pen-click-s0613`)** — Joseph Sardin / BigSoundBank — CC0 — https://bigsoundbank.com/pen-click-s0613.html
- **Mechanical winder (`winder-7-s2668`, corner resize ratchet texture)** — Joseph Sardin / BigSoundBank — CC0 — https://bigsoundbank.com/winder-7-s2668.html
- **Torn paper (`torn-paper-8-s3245`, `fx.split` seam crack)** — Joseph Sardin & Axeline T. / BigSoundBank — CC0 — https://bigsoundbank.com/torn-paper-8-s3245.html
- **Analog camera shutter (`515652`)** — Kinoton / Freesound — CC0 — https://freesound.org/people/Kinoton/sounds/515652/
- **Stopwatch ticking II (`674234`, `"Off-beat lyrics?"` tension ticks)** — Kevin.Gamble.Audio / Freesound — CC0 — https://freesound.org/people/Kevin.Gamble.Audio/sounds/674234/
- **Metal and glass foley (`185596`, high-passed & panned Left→Right following emerald glass-prism laser)** — qubodup / Freesound — CC0 — https://freesound.org/people/qubodup/sounds/185596/
- **Movie clapper (`91292`, layered with 62→31 Hz sub-punch for cinema slams)** — aaronholmquist / Freesound — CC0 — https://freesound.org/people/aaronholmquist/sounds/91292/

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
