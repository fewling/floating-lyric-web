# Script & Storyboard — `02-overlay-sync` (*Floating Overlay & Instant Sync*)

- **Canvas**: `1920×1080` @ `60.0 fps` progressive Rec.709 (`1/1/1/0` limited range), `22.90s` (`1,374` frames)
- **Audio**: Unbroken ElevenLabs Music v2.5 (`02-overlay-sync-126bpm.mp3`, **126.05 BPM**, `b0 = 0.0121s`, breakbeat electro-funk) + shared bespoke 8-clip ElevenLabs SFX v3 pack (`16` restrained cues = `0.70 events/sec`, `0` SFX during final `5.8s` & entire End Mark)
- **Core Promise (Silent Read)**: Instant clean lyric matching over any Android music player, tuned to your exact recording and filtered strictly to music apps.

---

## Beat-by-Beat Edit Plan (`126.05 BPM` · `1 bar = 1.904s = 114.24f`)

| Beat / Bar | Time / Frame | Act & Visual Action | On-Screen Copy | Audio & SFX |
| --- | --- | --- | --- | --- |
| Bar 1 (`b0–6`) | `0.00s` (`f0`) | **Act 1 — Dirty Metadata Strip Hook**: Raw media title `Midnight Drive (Official MV) [4K Remaster]` strips junk tokens in-place on Beat 2 (`f54`) via `kinetic.SharedText` into clean 112px `Midnight Drive` as a live synced floating lyric card snaps in underneath. | `Any player. Clean match.` | Instant 126 BPM breakbeat electro-funk + `el-whoosh-short` strip + `el-sync-lock` |
| Bar 2–3 (`b6–13`) | `2.87s` (`f172`) | **Trans 1 + Act 2A**: `fx.split` + 2.5D perspective swing reveals sculptural Android phone typing live in Chat, then `1.16×` macro punch-in (`f272`) onto Maps as touch-ripple glides lyric strip below the green turn banner. | `On your phone. Over any app.` → `Never in your way.` | `el-whoosh-fast` swing + `el-whoosh-short` Maps punch + `el-tap-soft` dock |
| Bar 4 (`b13–18`) | `6.20s` (`f372`) | **Trans 2 + Act 2B**: Staggered `fx.bands` shifts phone Left → Right on scrolling Article while live player source switches **Spotify → YouTube Music → Local FLAC**. | `Switch players. Stay in sync.` | `el-whoosh-fast` slam + 2 `el-tap-soft` flips |
| Bar 5–7 (`b18–27`) | `8.57s` (`f514`) | **Trans 3 + Act 3**: `83 ms` breath dip + vertical whip slam onto warm studio paper. Scrolling 126 BPM waveform shows `-0.6s early`; Beat 22 (`f629`) `+0.6s` tap fires expanding emerald shockwave locking `LYRIC · ON BEAT ✓` (`Saved per track`). | `Off-beat lyrics? Locked in one tap.` | `el-whoosh-fast` whip + `el-sync-lock` shockwave |
| Bar 7–9 (`b27–33`) | `12.90s` (`f774`) | **Trans 4 + Act 4A**: `83 ms` breath dip + `fx.bands` into kinetic 3-card **Quick Lyric Switcher** snapping `Live Mix` → `Acoustic` → `Studio Master ✓` with live lyric confirmation bar underneath. | `Pick the exact version.` | `el-whoosh-fast` + `el-tap-soft` + `el-shutter-snap` lock |
| Bar 9–11 (`b33–41.8`) | `15.73s` (`f944`) | **Trans 5 + Act 4B**: Elastic `fx.bands` reveals authentic **Media App Filter** (`Spotify ON`, `YouTube Music ON`, `Apple Music ON`, `Podcasts & Audiobooks` flipping live to **`OFF`** at `f1022`). | `Choose which apps trigger lyrics.` | `el-whoosh-short` + `el-tap-soft` + `el-shutter-snap` *(final SFX cue)* |
| Bar 11.5 (`b42`) | `20.00s` (`f1200`) | **Trans 6 + Act 5**: Converging `fx.bands` shutter slam punches out optically centered 168px official Floating Lyrics icon, settling at `20.95s` (`f1257`) for a **`1.95s` completely stationary, 100% music-only hold** over the track's decisive resolving chord decay. | `Floating Lyrics` / `Any player. Any app. Always on beat.` | **100% music-only** resolving chord decay to `22.90s` |
