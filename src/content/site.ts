export const SITE = {
  name: "Floating Lyrics",
  navigationLabel: "Navigation menu",
  mobileNavigationLabel: "Mobile",
  downloadLabel: "Get the app",
  footerNote: "An Android companion. Your music app plays the audio.",
  description:
    "An Android companion that keeps synchronized lyrics visible while you use another app.",
  socialAlt:
    "Floating Lyrics for Android — Your lyrics. Over your apps. Word-by-word .elrc karaoke sweep, fullscreen Lyric Stage, and AI translation.",

  url: "https://floating-lyrics.web.app",
  play: "https://play.google.com/store/apps/details?id=com.floating.lyrics",
  support: "floatinglyricsapp@gmail.com",
  nav: [
    { label: "Overview", href: "/" },
    { label: "Setup", href: "/setup/" },
    { label: "LRC guide", href: "/lrc/" },
  ],
  footer: [
    { label: "Setup guide", href: "/setup/" },
    { label: "LRC import", href: "/lrc/" },
    { label: "Privacy", href: "/privacy/" },
    { label: "Support & account deletion", href: "/support/" },
  ],
} as const;
