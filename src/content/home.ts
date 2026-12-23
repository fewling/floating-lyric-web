export const home = {
  seoTitle: "Floating Lyrics for Android — Synced Lyrics Over Other Apps",
  seoDescription:
    "Keep synchronized lyrics over your Android apps. Try the website demo, then get Floating Lyrics on Google Play.",
  eyebrow: "Floating Lyrics for Android",
  title: ["Your lyrics.", "Over your apps."],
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
  library: {
    eyebrow: "Timed lyrics",
    title: "Bring your own words.",
    text: "Import .lrc or word-level .elrc lyrics timed for your recording.",
    link: "LRC & .elrc guide",
    filename: "Small Hours.lrc",
    footer: "Small Hours · matching demo timestamps",
    lines: [
      "[00:02.00] The city settles into blue",
      "[00:06.00] A little light comes drifting through",
      "[00:10.00] We take the long way home tonight",
    ],
    label: "Timed lyric example matching the Small Hours demo: a timestamp beside each line",
  },
  guides: [
    {
      href: "/setup/",
      title: "Set up on Android",
      detail: "Permissions, players & lyric matching",
    },
    { href: "/support/", title: "Get help", detail: "Support & account requests" },
  ],
  faqTitle: "Before you install",
  faqs: [
    {
      q: "Does the app play music?",
      a: "Your music player supplies the audio on Android. This website plays its own demo track.",
    },
    {
      q: "Will it work with my player?",
      a: "It depends on the track information and playback position your player shares. Compatibility varies by player, track and device.",
    },
    {
      q: "Missing lyrics or wrong timing?",
      a: "Use lyrics for the same recording. Live versions and remixes can have different timings; you can also adjust timing offset in the app. The setup and LRC guides cover matching, .elrc word-level sweep, and troubleshooting.",
    },
    {
      q: "Is lyric translation available?",
      a: "Where supported, built-in AI translation uses a verified account. Unmodified public catalog translations may use an anonymized shared cache for up to 90 days; local and edited lyrics are never cached. It translates lyrics, not the app interface. Check the privacy page for details.",
    },
    {
      q: "How do word-level karaoke sweep and Karaoke Credits work?",
      a: "Enhanced LRC (.elrc) files enable smooth word-level karaoke sweep highlighting by default. Karaoke Studio Audio Sync generates word-level timestamps strictly from local audio files you supply from your own device—uploaded audio is deleted after processing—using optional pay-per-use consumable Karaoke Credits via Google Play Billing (no recurring subscription). Check the LRC guide and privacy page for details.",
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
