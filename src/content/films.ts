export interface PromoFilm {
  id: string;
  indexLabel: string;
  shortTitle: string;
  title: string;
  tagline: string;
  summary: string;
  duration: string;
  videoSrc: string;
  posterSrc: string;
  posterAlt: string;
  highlights: readonly string[];
  guideHref: string;
  guideLabel: string;
}

export const promoFilms: readonly PromoFilm[] = [
  {
    id: "01-launch",
    indexLabel: "01",
    shortTitle: "Launch Film",
    title: "Floating Lyrics — Launch Film",
    tagline: "Any music player. Over any app.",
    summary:
      "See the full Android experience: floating dark-glass lyrics over chat and maps, free-form resize with Overlay Appearance & curated themes, one-tap timing sync, built-in AI translation and Sing-Along Romanization, and fullscreen GPU fluid Lyric Stage.",
    duration: "0:27",
    videoSrc: "/films/01-launch.mp4",
    posterSrc: "/films/01-launch-poster.webp",
    posterAlt:
      "Android phone showing a floating dark-glass lyrics strip docked over a messaging app",
    highlights: ["Any Android player", "Free-form resize", "Word-by-word Lyric Stage"],
    guideHref: "/setup/",
    guideLabel: "Read the Android setup guide",
  },
  {
    id: "02-overlay-sync",
    indexLabel: "02",
    shortTitle: "Overlay & Sync",
    title: "Floating Overlay & Instant Sync",
    tagline: "Clean matching, one-tap timing nudge, and Media App Filter.",
    summary:
      "Strips noisy track tags automatically, glides clear of navigation banners, locks off-beat lyrics in one tap, switches between recordings, and keeps podcasts or audiobooks out of your overlay.",
    duration: "0:23",
    videoSrc: "/films/02-overlay-sync.mp4",
    posterSrc: "/films/02-overlay-sync-poster.webp",
    posterAlt:
      "Waveform beat-grid showing one-tap timing offset adjustment locking lyrics back on beat",
    highlights: ["Clean metadata match", "Quick Lyric Switcher", "Media App Filter"],
    guideHref: "/setup/#troubleshooting",
    guideLabel: "Fix timing and player matching",
  },
  {
    id: "03-ai-translation",
    indexLabel: "03",
    shortTitle: "AI Translation",
    title: "Built-in AI Translation",
    tagline: "Understand every language right inside the overlay.",
    summary:
      "Translate Japanese, Korean, Chinese, and more with Stacked or Side-by-Side overlay layouts plus Sing-Along Romanization (Romaji, Romaja, or Pinyin). Unmodified public catalog lyrics use an anonymized 90-day shared cache while local and edited files stay private.",
    duration: "0:22",
    videoSrc: "/films/03-ai-translation.mp4",
    posterSrc: "/films/03-ai-translation-poster.webp",
    posterAlt:
      "Android phone displaying live bilingual lyrics in Stacked and Side-by-Side translation modes",
    highlights: ["Stacked or Side-by-Side", "Sing-Along Romanization", "Local files stay private"],
    guideHref: "/privacy/#translation-cache",
    guideLabel: "Read translation cache privacy",
  },
  {
    id: "04-lyric-stage-karaoke",
    indexLabel: "04",
    shortTitle: "Lyric Stage",
    title: "Lyric Stage & .elrc Word-by-Word Sweep",
    tagline: "Nocturnal fullscreen stage with seamless return to overlay.",
    summary:
      "Turn your phone into a 60fps fullscreen Lyric Stage with an album-art GPU fluid shader backdrop, landscape desk standby clock, and default word-by-word .elrc sweep highlighting on your local and imported Enhanced LRC files.",
    duration: "0:21",
    videoSrc: "/films/04-lyric-stage-karaoke.mp4",
    posterSrc: "/films/04-lyric-stage-karaoke-poster.webp",
    posterAlt:
      "Nocturnal fullscreen Lyric Stage highlighting .elrc lyrics word by word in luminous emerald",
    highlights: [
      "GPU fluid shader backdrop",
      "Landscape standby clock",
      "Default .elrc word sweep",
    ],
    guideHref: "/lrc/#word-level",
    guideLabel: "Explore .elrc word-by-word sweep",
  },
  {
    id: "05-local-lrc-oem",
    indexLabel: "05",
    shortTitle: "Lyrics Hub & OEM",
    title: "Local Lyrics Hub & OEM Health",
    tagline: "Bring your own files and keep background sync rock-solid.",
    summary:
      "Scan embedded music folders or import .elrc, .lrc, and .txt files with automatic UTF-8, Shift-JIS, GBK, and EUC-KR repair, edit in the monospace .elrc editor, back up via ZIP, and keep background sync rock-solid with the 5-check OEM Health Troubleshooter on Play & Settings.",
    duration: "0:20",
    videoSrc: "/films/05-local-lrc-oem.mp4",
    posterSrc: "/films/05-local-lrc-oem-poster.webp",
    posterAlt:
      "Five-check Android OEM Health Troubleshooter screen showing all background sync checks ready",
    highlights: ["Embedded folder scan", "Monospace .elrc & ZIP", "Play & Settings OEM health"],
    guideHref: "/setup/#oem-health",
    guideLabel: "See OEM background checklist",
  },
  {
    id: "06-window-customization",
    indexLabel: "06",
    shortTitle: "Themes & Style",
    title: "Curated Overlay Themes & Overlay Appearance",
    tagline: "Pick a curated look, save custom presets, and tune every detail live.",
    summary:
      "Switch instantly between 5 curated M3E presets (Frosted Glass, High-Contrast Cinema, Minimal Neon, Dynamic App Tint, Paper Light), save or share custom preset codes with 1-tap Undo, drag any corner grip, and adjust Opacity, Timing, and Size right from Play or Overlay Appearance.",
    duration: "0:21",
    videoSrc: "/films/06-window-customization.mp4",
    posterSrc: "/films/06-window-customization-poster.webp",
    posterAlt:
      "Overlay Appearance controls adjusting curated themes, border, opacity, typography, and layout on Android",
    highlights: ["5 curated M3E themes", "Share-code presets & Undo", "Inline live tuning"],
    guideHref: "/setup/#appearance",
    guideLabel: "Explore Overlay Appearance & Themes",
  },
] as const;
