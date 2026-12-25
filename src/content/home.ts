export const home = {
  seoTitle: "Floating Lyrics for Android — Synced Lyrics Over Other Apps",
  seoDescription:
    "Keep synchronized lyrics over your Android apps with Material 3 Expressive controls, word-by-word .elrc karaoke sweep, fullscreen Lyric Stage, and local Lyrics Hub.",
  eyebrow: "Floating Lyrics for Android",
  title: ["Your lyrics.", "Over your apps."],
  intro:
    "Redesigned in Material 3 Expressive with a clean Play, Lyrics, and Settings layout, default .elrc word-by-word karaoke sweep, fullscreen Lyric Stage, and pay-per-use Studio Audio Sync.",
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
        badge: "Play tab & Widget",
        title: "Live Overlay Preview & thumb-zone CTA",
        body: "See your real playback and active lyrics live on the Play tab, toggle the floating overlay right from the bottom thumb zone, or jump in from the Android Now Playing home-screen widget.",
        meta: "Always matches your active music player",
      },
      {
        badge: "Lyrics Hub",
        title: "Unified library & instant import",
        body: "Browse local tracks and import .elrc, .lrc, or .txt files from device storage, clipboard paste, or the Android share sheet—complete with automatic UTF-8, Shift-JIS, GBK, and EUC-KR encoding repair and lossless export.",
        meta: ".elrc · .lrc · .txt · Paste · Share",
      },
      {
        badge: "Lyric Stage",
        title: "Fullscreen stage with seamless return",
        body: "Expand into the dedicated nocturnal Lyric Stage for portrait or landscape standby singing. Dismissing Lyric Stage automatically restores your floating overlay and returns you to your previous app.",
        meta: "60fps word-by-word sweep in portrait & landscape",
      },
      {
        badge: "Karaoke Sweep & Credits",
        title: "Default .elrc sweep & Studio Audio Sync",
        body: "Word-by-word karaoke sweep highlighting works out of the box on .elrc files. Align your own local audio with Karaoke Studio Audio Sync using 2 complimentary starter credits or one-time pay-per-use packs—never a recurring subscription.",
        meta: "2 free starter credits · $1.99/10 · $4.99/30 · $12.99/100",
      },
      {
        badge: "Built-in AI Translation",
        title: "Bilingual lines that respect private files",
        body: "Read Stacked or Side-by-Side translations with a verified account. Unmodified public catalog lyrics use an anonymized 90-day shared cache for speed, while local and edited files are never cached.",
        meta: "Stacked or Side-by-Side overlay layout",
      },
      {
        badge: "Settings & Reliability",
        title: "5-check OEM Health Troubleshooter",
        body: "Keep music detection alive on Samsung, Xiaomi, and other Android phones with the built-in “Why did lyrics stop?” diagnostic and Play-safe deep links to battery and autostart settings.",
        meta: "Notification, overlay & battery checks in one place",
      },
    ],
  },
  library: {
    eyebrow: "Timed & word-level lyrics",
    title: "Bring your own words.",
    text: "Import .elrc, .lrc, or plain .txt files in the unified Lyrics Hub—from storage, clipboard paste, or the Android share sheet—with default word-by-word karaoke sweep and lossless export.",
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
      detail: "3-tab guide, permissions, Now Playing widget & OEM health",
    },
    {
      href: "/lrc/",
      title: "LRC & .elrc guide",
      detail: "Unified Lyrics Hub, word-level sweep, lossless export & Studio Sync",
    },
    {
      href: "/support/",
      title: "Get help",
      detail: "Support, Karaoke Credits & account deletion",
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
      a: "It works with music apps that share track metadata and playback position through Android notification access. You can also filter out podcasts and audiobooks in Media App Filter. Compatibility varies by player, track, and device.",
    },
    {
      q: "Missing lyrics, wrong timing, or background stops?",
      a: "Use lyrics timed for the same recording, or adjust timing offset in one tap inside the app. If background detection pauses on Samsung, Xiaomi, or another Android phone, run the built-in 5-check OEM Health Troubleshooter (“Why did lyrics stop?”) in Settings. The setup and LRC guides cover matching, .elrc word-level sweep, and troubleshooting.",
    },
    {
      q: "Is lyric translation available?",
      a: "Where supported, built-in AI translation uses a verified account and supports Stacked or Side-by-Side overlay layouts. Unmodified public catalog translations may use an anonymized shared cache for up to 90 days; local and edited lyrics are never cached. It translates lyrics, not the app interface. Check the privacy page for details.",
    },
    {
      q: "How do word-level karaoke sweep and Karaoke Credits work?",
      a: "Enhanced LRC (.elrc) files enable smooth word-level karaoke sweep highlighting by default in both the floating overlay and fullscreen Lyric Stage. Karaoke Studio Audio Sync generates word-level timestamps strictly from local audio files you supply from your own device—uploaded audio is deleted after processing—using optional pay-per-use consumable Karaoke Credits via Google Play Billing (2 complimentary starter credits on verified email sign-in, no recurring subscription). Check the LRC guide and privacy page for details.",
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
