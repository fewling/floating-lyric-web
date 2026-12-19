# Credits & Licensing — Floating Lyrics Launch Film (`01-launch`)

All third-party audio sources below were selected from the Cinetic Studio catalog, verified for Creative Commons terms, and kept out of git (`films/.gitignore` excludes `**/audio/downloads/`).

## Music

- **Title**: *So Good*
- **Artist**: LiQWYD
- **Source**: https://www.free-stock-music.com/liqwyd-so-good.html
- **License**: Creative Commons Attribution 3.0 Unported (CC BY 3.0) — https://creativecommons.org/licenses/by/3.0/
- **Required Attribution**:
  > So Good by LiQWYD | https://www.liqwydmusic.com
  > Royalty Free Music by https://www.free-stock-music.com
  > Creative Commons / Attribution 3.0 Unported License (CC BY 3.0)
- **Edits Made**: Two-segment beat-aligned excerpt (110.0 BPM: source beats 40–76 from `21.826s` cut seamlessly at frame 1178 to source beats 224–232+ from `122.190s` to preserve the original closing chord and natural decay), gently ducked for UI contacts, and loudness-normalized to ~−14.5 LUFS integrated / < −1.5 dBTP.

## Sound Effects (Foley / UI Contacts)

- **Collection**: *Interface Sounds* (100 recordings; used `drop_003.ogg`, `tick_001.ogg`, `scroll_003.ogg`, `click_002.ogg`, `click_004.ogg`, `confirmation_002.ogg`, `switch_004.ogg`, `maximize_006.ogg`, `maximize_008.ogg`, `glass_001.ogg`, `glass_004.ogg`, `pluck_001.ogg`)
- **Creator**: Kenney (kenney.nl)
- **Source**: https://kenney.nl/assets/interface-sounds (mirror: https://opengameart.org/content/interface-sounds)
- **License**: CC0 1.0 Universal (Public Domain Dedication) — https://creativecommons.org/publicdomain/zero/1.0/
- **Edits Made**: Trimmed, level-matched, subtly pitch/speed adjusted where noted in `build.py`, and stereo-panned to track on-screen UI positions.

## Fonts

- **Segoe UI** (`segoeui.ttf`, `seguisb.ttf`, `segoeuib.ttf`, `segoeuii.ttf`) — Windows system sans-serif typeface (verified sans via `lettering.py --specimen`).
- **Malgun Gothic** (`malgun.ttf`, `malgunbd.ttf`) — Windows system Korean sans-serif typeface (verified sans via `lettering.py --specimen`) used exclusively for the original Korean lyric demonstration lines.

## Brand Assets & Example Content

- **App Icon**: Official Floating Lyrics app mark from `public/app-icon.png` (© Felix Wong / Floating Lyrics).
- **UI Reconstruction**: Measured vector reconstruction of the Floating Lyrics Android overlay, timing/switcher controls, offline pronunciation + AI translation (Free BYOK) view, and Fullscreen Lyric Stage (`/stage`) with Pro Karaoke Mode, grounded in `floating-lyric-web` and `flutter-floating-lyric` source code.
- **Example Songs & Lyrics**:
  - *"Small Hours"* — original non-copyrighted demo lyrics from `floating-lyric-web/public/demo/small-hours.lrc`.
  - *"밤의 창가 (Night Window)"* by *Sora Min* — original fictional Korean lyrics authored specifically for this film.
