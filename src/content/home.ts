export const home = {
  seoTitle: "Floating Lyrics for Android — Synced Lyrics Over Other Apps",
  seoDescription:
    "Keep synchronized lyrics over your Android apps with Material 3 Expressive controls, word-by-word .elrc sweep, fullscreen Lyric Stage, and local Lyrics Hub.",
  eyebrow: "Floating Lyrics for Android",
  title: ["Your lyrics.", "Over your apps."],
  intro:
    "Material 3 Expressive floating lyrics with 5 curated themes, default .elrc word-by-word sweep, GPU fluid Lyric Stage, Sing-Along Romanization, and Smart Lyrics Hub.",
  watchFilms: "Watch the 6-film tour",
  download: "Get the app",
  scene: {
    label: "Illustration of an Android phone; the live demo lyrics float over this website",
    contextLabel: "Choose an illustrative app context",
    contexts: ["Reading", "Browsing", "Listening"],
    appLabels: ["Journal", "Discover", "Your music"],
    context: [
      { eyebrow: "Today", title: "Room to breathe.", text: "A slower morning." },
      { eyebrow: "Saved", title: "Follow your curiosity.", text: "Places to go. Things to make." },
      { eyebrow: "Music player", title: "Small Hours", text: "Floating Lyrics prototype" },
    ],
  },
  showcase: {
    eyebrow: "Redesigned for Android",
    title: "Three focused tabs. Everything within thumb reach.",
    intro:
      "Built with Material 3 Expressive tonal surfaces and ergonomic controls so you can start, tune, or expand your lyrics without leaving the song.",
    cards: [
      {
        badge: "Play tab, Themes & Widget",
        title: "Live Overlay Preview & thumb-zone CTA",
        body: "Open straight to the Play tab with zero onboarding walls—grant Display over other apps and Notification access on demand from a 2-row permission sheet when you toggle the overlay on. See active lyrics live, tune Opacity, Timing, and Size inline, switch between 5 curated M3E overlay themes (Frosted Glass, High-Contrast Cinema, Minimal Neon, Dynamic App Tint, Paper Light) right from the floating overlay or Play tab, save and share custom presets with 1-tap Undo, and jump in from the Material You rounded Now Playing widget, Android Quick Settings tile, or long-press launcher shortcuts.",
        meta: "Direct-to-Play · Quick-Theme Switcher · Quick Settings tile · Launcher shortcuts · Predictive Back",
      },
      {
        badge: "Lyrics Hub",
        title: "Smart library, instant sort & batch actions",
        body: "Filter, search, and instantly sort local lyrics (recent, title, artist, or format), long-press for multi-select batch export or delete, scan embedded music folders, time plain lyrics offline with the Tap-to-Sync Studio, or edit in the monospace .elrc editor with automatic UTF-8/Shift-JIS/GBK/EUC-KR repair and ZIP backup/restore.",
        meta: "Instant Sort · Multi-select batch · Offline Tap-to-Sync · Monospace .elrc · ZIP backup",
      },
      {
        badge: "Lyric Stage",
        title: "GPU fluid fullscreen stage & desk clock",
        body: "Expand into the nocturnal Lyric Stage with an album-art GPU fluid shader backdrop, 60fps word-by-word .elrc sweep, a landscape desk standby clock, and Share Lyric Quote Cards (export 1–4 lines plus optional translation as styled PNG cards). Dismissing Lyric Stage automatically restores your floating overlay and returns you to your previous app.",
        meta: "Album-art GPU fluid shader · Landscape standby clock · Share Lyric Quote Cards",
      },
      {
        badge: "Word-by-Word .elrc Sweep",
        title: "Default .elrc sweep & Tap-to-Sync",
        body: "Word-by-word .elrc sweep highlighting works out of the box on local and imported Enhanced LRC (.elrc) files—both in the floating overlay and fullscreen Lyric Stage. Import .elrc files from storage, clipboard, or share sheet, fine-tune inline word timestamps in the monospace editor, or time plain lyrics offline with Tap-to-Sync Studio.",
        meta: "Default .elrc word sweep · Monospace .elrc editor · Offline Tap-to-Sync · Free local import",
      },
      {
        badge: "AI Translation & Romanization",
        title: "Bilingual lines & Sing-Along Romanization",
        body: "Read Stacked or Side-by-Side AI translations and Sing-Along Romanization (Romaji, Romaja, or Pinyin) under foreign lyrics with a verified account. Unmodified public catalog lyrics use an anonymized 90-day shared cache for speed, while local and edited files are never cached.",
        meta: "Stacked or Side-by-Side · Romaji · Romaja · Pinyin",
      },
      {
        badge: "Play Tab & OEM Health",
        title: "5-check OEM Health Troubleshooter",
        body: "Keep music detection alive on Samsung, Xiaomi, and other Android phones with the built-in “Why did lyrics stop?” diagnostic—surfaced right on the Play tab with a live issue badge as well as in Settings—with Play-safe deep links to battery and autostart settings.",
        meta: "Live Play-tab issue badge · Notification, overlay & battery checks",
      },
    ],
  },
  library: {
    eyebrow: "Timed & word-level lyrics",
    title: "Bring your own words.",
    text: "Import .elrc, .lrc, or plain .txt files in the unified Lyrics Hub—from storage, clipboard paste, or the Android share sheet—with default word-by-word .elrc sweep and lossless export.",
    link: "LRC & .elrc guide",
    filename: "Small Hours.elrc",
    footer: "Small Hours · word-level .elrc & .lrc timestamps",
    lines: [
      {
        stamp: "[00:02.00]",
        text: " The city settles into blue",
        highlight: false,
      },
      {
        stamp: "[00:06.00]",
        text: " <00:06.00>A <00:06.30>little <00:06.85>light <00:07.45>comes <00:08.10>drifting <00:08.95>through",
        highlight: true,
      },
      {
        stamp: "[00:10.00]",
        text: " We take the long way home tonight",
        highlight: false,
      },
    ],
    label:
      "Timed lyric example matching the Small Hours demo showing standard .lrc lines and inline word-level .elrc timestamps",
  },
  guides: [
    {
      href: "/setup/",
      title: "Set up on Android",
      detail:
        "Direct-to-Play 2-row permission sheet, Overlay Appearance & Themes, Material You widget & OEM health",
    },
    {
      href: "/lrc/",
      title: "LRC & .elrc guide",
      detail: "Unified Lyrics Hub, folder scan, monospace .elrc editor, Tap-to-Sync & ZIP backup",
    },
    {
      href: "/support/",
      title: "Get help",
      detail: "Setup & import help, downloads & account deletion",
    },
  ],
  faqTitle: "Before you install",
  faqs: [
    {
      q: "Does the app play music?",
      a: "Your music player supplies the audio on Android. This website plays its own demo track and promotional films.",
    },
    {
      q: "Will it work with my player?",
      a: "Open straight to the Play tab and grant Display over other apps and Notification access on demand from the 2-row permission sheet when you toggle the overlay on. It works with music apps that share track metadata and playback position through Android notification access. You can also filter out podcasts and audiobooks in Media App Filter. Compatibility varies by player, track, and device.",
    },
    {
      q: "Missing lyrics, wrong timing, or background stops?",
      a: "Use lyrics timed for the same recording, or adjust timing offset in one tap inside the app or from the Play tab’s inline tuning deck. If background detection pauses on Samsung, Xiaomi, or another Android phone, open the built-in 5-check OEM Health Troubleshooter (“Why did lyrics stop?”) surfaced right on the Play tab with a live issue badge as well as in Settings. The setup and LRC guides cover matching, .elrc word-by-word sweep, and troubleshooting.",
    },
    {
      q: "Is lyric translation and romanization available?",
      a: "Where supported, built-in AI translation uses a verified account and supports Stacked or Side-by-Side overlay layouts alongside Sing-Along Romanization (Romaji, Romaja, or Pinyin under foreign lyrics). Unmodified public catalog translations may use an anonymized shared cache for up to 90 days; local and edited lyrics are never cached. It translates lyrics, not the app interface. Check the privacy page for details.",
    },
    {
      q: "How does word-by-word .elrc sweep work?",
      a: "Enhanced LRC (.elrc) files with inline word timestamps enable smooth word-by-word sweep highlighting by default in both the floating overlay and fullscreen Lyric Stage. Import your own local .elrc files for free in the Lyrics Hub—from device storage, clipboard paste, or the Android share sheet—or edit word timestamps directly in the built-in monospace .elrc editor. Check the LRC guide for format examples.",
    },
  ],
  helpLink: "Support & account deletion",
  final: {
    title: "Take it to Android.",
    scan: "Scan for Google Play",
    scanText: "Android app",
    qrAlt: "QR code for the Floating Lyrics Google Play listing",
    direct: "Open Google Play",
  },
};
