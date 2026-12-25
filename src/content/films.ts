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
      "See the full Android experience: floating dark-glass lyrics over chat and maps, free-form resize and Window Configs, one-tap timing sync, built-in AI translation, and fullscreen Lyric Stage.",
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
      "Translate Japanese, Korean, Chinese, and more with Stacked or Side-by-Side overlay layouts. Unmodified public catalog lyrics use an anonymized 90-day shared cache while local and edited files stay private.",
    duration: "0:22",
    videoSrc: "/films/03-ai-translation.mp4",
    posterSrc: "/films/03-ai-translation-poster.webp",
    posterAlt:
      "Android phone displaying live bilingual lyrics in Stacked and Side-by-Side translation modes",
    highlights: ["Stacked or Side-by-Side", "90-day public cache", "Local files stay private"],
    guideHref: "/privacy/#translation-cache",
    guideLabel: "Read translation cache privacy",
  },
  {
    id: "04-lyric-stage-karaoke",
    indexLabel: "04",
    shortTitle: "Lyric Stage",
    title: "Lyric Stage & Word-by-Word Karaoke",
    tagline: "Nocturnal fullscreen stage with seamless return to overlay.",
    summary:
      "Turn your phone into a 60fps word-by-word Karaoke Stage in portrait or landscape standby. Powered by default .elrc files or pay-per-use Karaoke Studio Audio Sync credits on your own local audio—no subscription.",
    duration: "0:21",
    videoSrc: "/films/04-lyric-stage-karaoke.mp4",
    posterSrc: "/films/04-lyric-stage-karaoke-poster.webp",
    posterAlt:
      "Nocturnal fullscreen Lyric Stage highlighting lyrics word by word in luminous emerald",
    highlights: ["Default .elrc word sweep", "Landscape standby", "Pay-per-use credits"],
    guideHref: "/lrc/#word-level",
    guideLabel: "Explore .elrc & Studio Audio Sync",
  },
  {
    id: "05-local-lrc-oem",
    indexLabel: "05",
    shortTitle: "Lyrics Hub & OEM",
    title: "Local Lyrics Hub & OEM Health",
    tagline: "Bring your own files and keep background sync rock-solid.",
    summary:
      "Import .elrc, .lrc, or .txt files with automatic UTF-8, Shift-JIS, GBK, and EUC-KR encoding repair, then use the built-in 5-check OEM Health Troubleshooter to prevent aggressive battery kills.",
    duration: "0:20",
    videoSrc: "/films/05-local-lrc-oem.mp4",
    posterSrc: "/films/05-local-lrc-oem-poster.webp",
    posterAlt:
      "Five-check Android OEM Health Troubleshooter screen showing all background sync checks ready",
    highlights: ["Auto-encoding repair", "Lossless .elrc export", "5-check OEM health"],
    guideHref: "/setup/#oem-health",
    guideLabel: "See OEM background checklist",
  },
  {
    id: "06-window-customization",
    indexLabel: "06",
    shortTitle: "Customization",
    title: "Free-Form Resize & Window Configs",
    tagline: "Shape and style your floating window down to every detail.",
    summary:
      "Drag any corner grip from a slim 1-line strip to a full card, then customize Styling, Element Visibilities, and Translation layout inside Window Configs without interrupting playback.",
    duration: "0:21",
    videoSrc: "/films/06-window-customization.mp4",
    posterSrc: "/films/06-window-customization-poster.webp",
    posterAlt:
      "Window Configs Styling controls adjusting border, opacity, typography, and layout on Android",
    highlights: ["Corner-grip resize", "Styling & Visibilities", "Translation layout"],
    guideHref: "/setup/#appearance",
    guideLabel: "Learn about Window Configs",
  },
] as const;
