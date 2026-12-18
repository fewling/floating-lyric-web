export interface ArticleLink {
  label: string;
  href: string;
  download?: boolean;
}
export type ArticleText = string | (string | { emphasis: string } | { code: string })[];

export interface Article {
  eyebrow: string;
  title: string;
  intro: string;
  description: string;
  lastUpdated?: {
    iso: string;
    label: string;
  };
  notice?: string;
  sections: {
    id: string;
    title: string;
    paragraphs?: ArticleText[];
    steps?: ArticleText[];
    items?: ArticleText[];
    code?: string;
    links?: ArticleLink[];
  }[];
}

const supportEmail = "floatinglyricsapp@gmail.com";

export const setupArticle: Article = {
  eyebrow: "Getting started",
  title: "Your first lyrics window.",
  intro: "Keep listening in your music app. Floating Lyrics brings the lyrics alongside it.",
  description:
    "Set up Floating Lyrics on Android, understand notification and overlay permissions, and troubleshoot missing or out-of-sync lyrics.",
  sections: [
    {
      id: "permissions",
      title: "Permissions",
      paragraphs: [
        "Notification access lets Floating Lyrics detect your music app and follow its playback information. It is a separate Android setting from permission to send notifications.",
        "Display over other apps allows the lyrics window to appear while another app is on screen. Android may use a different name for this permission on your phone.",
      ],
      steps: [
        [
          "Open Floating Lyrics and choose ",
          { emphasis: "Grant Access" },
          " for notification access. Select Floating Lyrics in Android settings and enable ",
          { emphasis: "Allow notification access" },
          ".",
        ],
        [
          "Return to Floating Lyrics. Choose ",
          { emphasis: "Grant Access" },
          " for the overlay permission, then enable ",
          { emphasis: "Allow display over other apps" },
          " for Floating Lyrics.",
        ],
        [
          "Return to the app and choose ",
          { emphasis: "Done" },
          " once both permissions are enabled.",
        ],
      ],
    },
    {
      id: "playback",
      title: "Show the lyrics window",
      paragraphs: [
        "Start playback in your music app, then return to Floating Lyrics. Check that the detected song title and artist match what is playing. Floating Lyrics is a companion to your music app; playback stays in that app.",
        [
          "Open ",
          { emphasis: "Window Configs" },
          " and choose ",
          { emphasis: "Show" },
          ", then switch to another app to keep the lyrics window alongside it. Labels can differ in your installed version.",
        ],
        "Synchronized lyrics use timestamps to follow playback position. The highlighted line represents the current lyric line, rather than a word-by-word karaoke effect. A matching timed lyric file is needed for the song and recording.",
        "The Play listing describes online lyric lookup as experimental. A song may have no available lyrics, or a result may belong to a different recording. Import an LRC file when you have your own timed lyrics.",
      ],
      links: [{ label: "Import your LRC files", href: "/lrc" }],
    },
    {
      id: "troubleshooting",
      title: "Troubleshooting",
      items: [
        [
          { emphasis: "No music detected:" },
          " confirm playback is active and your music app exposes playback information through Android. Recheck notification access. If your installed version offers ",
          { emphasis: "Not detecting active music player?" },
          ", use it to re-enable notification access.",
        ],
        [
          { emphasis: "No lyrics window:" },
          " recheck display-over-other-apps permission. Open ",
          { emphasis: "Window Configs" },
          " and choose ",
          { emphasis: "Show" },
          ", then switch to another app.",
        ],
        [
          { emphasis: "Wrong or missing lyrics:" },
          " check the detected title and artist, then try a matching LRC file. Lyric availability and player compatibility vary; every track and music app is not guaranteed to work.",
        ],
        [
          { emphasis: "Lyrics ahead or behind:" },
          " check that the file matches the exact recording, including live versions, remasters and introductory silence. Timestamps for a different recording will not align reliably.",
        ],
        [
          { emphasis: "Stops in the background:" },
          " review your phone’s battery and background-app restrictions. Manufacturer customizations can interrupt music detection even after permissions are granted. Settings differ by phone.",
        ],
      ],
      links: [{ label: "Get help with your setup", href: "/support" }],
    },
    {
      id: "appearance",
      title: "Appearance",
      paragraphs: [
        [
          "Open ",
          { emphasis: "Window Configs" },
          " in versions that offer it to adjust lyric colour and background transparency. Choose a readable contrast against the apps you use, then check the window while music is playing.",
        ],
      ],
      links: [{ label: "Back to Floating Lyrics", href: "/" }],
    },
  ],
};

const lrcExample = `[ti:Small Hours]
[ar:Floating Lyrics]
[00:00.000]The city settles into blue
[00:04.000]A little light comes drifting through
[00:08.000]We take the long way home tonight
[00:12.000]And keep the quiet in our sight`;

export const lrcArticle: Article = {
  eyebrow: "LRC guide",
  title: "Your lyrics. Right on time.",
  intro: "Bring your own synchronized lyric files to Floating Lyrics.",
  description:
    "Learn how to prepare and import timed LRC files into Floating Lyrics, match song metadata, and troubleshoot lyric timing.",
  sections: [
    {
      id: "format",
      title: "LRC format",
      paragraphs: [
        "An LRC file is a text file that pairs lyric lines with timestamps. A timestamp such as [00:04.000] means four seconds into the recording. Floating Lyrics uses these times alongside your music app’s playback position to choose the current line.",
        "Keep the .lrc extension and use title and artist tags to describe the song. You can also name the file Title - Artist.lrc or Artist - Title.lrc. Match the spelling and artist information reported by your music app.",
      ],
    },
    {
      id: "example",
      title: "LRC example",
      paragraphs: [
        "This short example contains original lyrics written for this website. You may copy, edit and reuse them. It is a format example; no audio recording is included, so it will not automatically match a song in your music library.",
      ],
      code: lrcExample,
      links: [
        {
          label: "Download the original LRC example",
          href: "/samples/Small Hours - Floating Lyrics.lrc",
          download: true,
        },
      ],
    },
    {
      id: "import",
      title: "Import LRC files",
      steps: [
        "Save your .lrc file somewhere you can find on your Android phone, such as Downloads.",
        [
          "Open Floating Lyrics and choose ",
          { emphasis: "Import Lyrics" },
          ". Review the title and artist shown in the import guidance while your song is playing.",
        ],
        [
          "Choose ",
          { emphasis: "Import" },
          ", then select your .lrc file in the Android file picker. Wait for importing to finish.",
        ],
        "Play the matching song in your music app. Check the detected title and artist, then check that the lyrics window follows playback.",
      ],
      links: [{ label: "Check Android permissions", href: "/setup" }],
    },
    {
      id: "matching",
      title: "Match lyrics to a recording",
      paragraphs: [
        "Use timestamps made for the exact recording you are playing. A live performance, radio edit or remaster can have a different opening or arrangement, even when the title and artist are the same.",
        "If the file does not import, check that it is a plain-text .lrc file with valid timestamps and actual lyric lines. Renaming a PDF or a web page to .lrc does not convert it.",
        "If the file imports but does not appear for a song, compare its title and artist tags or filename with the detected playback information. If every line is early or late, review the timestamps against that recording. Importing cannot create timing information for untimed text.",
      ],
      links: [
        { label: "Ask for import help", href: "/support" },
        { label: "Explore Floating Lyrics", href: "/" },
      ],
    },
  ],
};

export const privacyArticle: Article = {
  eyebrow: "Privacy",
  title: "Know what you’re sharing.",
  intro:
    "Permissions, AI translation and offline pronunciation, Floating Lyric Pro subscriptions, and how to get in touch.",
  description:
    "Read how Floating Lyrics handles Android permissions, shared AI translation caching, BYOK API keys, offline pronunciation, Floating Lyric Pro subscriptions, and account deletion.",
  lastUpdated: {
    iso: "2026-12-19",
    label: "December 19, 2026",
  },
  sections: [
    {
      id: "app-policy",
      title: "The app’s published policy.",
      paragraphs: [
        "Floating Lyrics is an Android app by Felix Wong. Its Google Play listing links to the privacy policy below, and this page provides up-to-date disclosures covering Android permissions, AI translation caching, custom API keys, offline pronunciation and Floating Lyric Pro subscriptions.",
        "Permissions alone do not describe every data practice. Features that use online services, subscriptions or an account involve information beyond what is stored on your phone. Contact support if you need clarification about a particular feature.",
      ],
      links: [
        {
          label: "Read the app privacy policy",
          href: "https://www.freeprivacypolicy.com/live/07b620af-c36c-429e-85ab-f2e666a94135",
        },
      ],
    },
    {
      id: "permissions",
      title: "Two permissions with specific jobs.",
      paragraphs: [
        "Notification access allows the app to detect music playback information. Display-over-other-apps permission allows a lyrics window to remain visible over another app. Android controls both permissions, and you can review or revoke them in your phone’s settings.",
        "Revoking access can prevent music detection or stop the lyrics window from appearing. The setup guide explains why each permission is requested.",
      ],
      links: [{ label: "Understand setup permissions", href: "/setup" }],
    },
    {
      id: "translation-cache",
      title: "AI translation and shared cache.",
      paragraphs: [
        "When you translate unmodified lyrics from public online lyric catalogs (such as LRCLIB) using our AI translation service, the anonymized translation may be cached on our servers for up to 90 days to improve speed and reliability.",
      ],
      items: [
        [
          { emphasis: "Anonymized cache keys:" },
          " cached entries are keyed by a cryptographic hash of the lyric text, target language and translation model, with no user ID attached.",
        ],
        [
          { emphasis: "Public catalog lyrics only:" },
          " locally imported ",
          { code: ".lrc" },
          " files and user-edited lyrics are ",
          { emphasis: "never" },
          " stored in the shared translation cache.",
        ],
        [
          { emphasis: "No lyric logging:" },
          " lyric content is never written to our application logs.",
        ],
      ],
    },
    {
      id: "byok",
      title: "Bring your own API key.",
      paragraphs: [
        [
          "When you use a custom or Bring Your Own API Key (BYOK) AI provider, your API keys are stored strictly on-device in ",
          { emphasis: "Android Keystore" },
          " and are never sent to Floating Lyrics servers.",
        ],
        "Translation requests made with a custom or BYOK provider go directly from your device to your chosen AI provider without passing through Floating Lyrics servers. That provider’s own privacy policy and terms apply to those requests.",
      ],
    },
    {
      id: "offline-pronunciation",
      title: "Offline pronunciation.",
      paragraphs: [
        "Built-in offline pronunciation — including Korean Romanization, Mandarin Pinyin and Japanese Kana Romaji — runs 100% locally on your device with no network transmission.",
      ],
    },
    {
      id: "subscriptions",
      title: "Floating Lyric Pro subscriptions.",
      paragraphs: [
        [
          { emphasis: "Floating Lyric Pro" },
          " subscriptions (monthly or yearly, with an optional free trial where offered) are processed via Google Play Billing and managed via RevenueCat.",
        ],
      ],
      items: [
        [
          { emphasis: "Synced entitlements:" },
          " your subscription status is linked to your verified Firebase account ID (",
          { code: "entitlements/{uid}" },
          ") so Pro status stays synced across your devices and Public Release Mirror builds.",
        ],
        [
          { emphasis: "No payment details collected:" },
          " Floating Lyrics never collects or stores your payment card or billing credentials. Google Play handles payment processing, renewals and cancellations.",
        ],
      ],
      links: [{ label: "Public Release Mirror & downloads", href: "/support#downloads" }],
    },
    {
      id: "website",
      title: "When you visit this website.",
      paragraphs: [
        "This website adds no analytics trackers, advertising scripts or account system. Following a Google Play, GitHub or privacy-policy link takes you to that provider’s service, where its own policies apply. Website hosting can process connection information needed to serve pages.",
        "Sending a support email shares your email address and the information you choose to include. Share only the details needed to explain your question.",
      ],
    },
    {
      id: "requests",
      title: "Questions and deletion requests.",
      paragraphs: [
        "For privacy questions, email floatinglyricsapp@gmail.com. If you use a Floating Lyrics account, the support page explains how to request account deletion. Do not include your password in an email.",
        "Deleting your account removes your account and linked entitlement record. Active Floating Lyric Pro subscriptions must be managed or canceled separately in Google Play.",
      ],
      links: [
        { label: "Account deletion and support", href: "/support#account-deletion" },
        {
          label: "Email a privacy question",
          href: `mailto:${supportEmail}?subject=Floating%20Lyrics%20privacy%20question`,
        },
      ],
    },
  ],
};

export const supportArticle: Article = {
  eyebrow: "Support",
  title: "Let’s get you listening.",
  intro: "Find a guide, tell us what happened, or request account deletion.",
  description:
    "Get Floating Lyrics setup and LRC import help, contact support, find alternative downloads, or request account deletion.",
  sections: [
    {
      id: "guides",
      title: "A good place to start.",
      paragraphs: [
        "For a missing lyrics window or music detection problem, begin with Android permissions and playback setup. For your own lyric collection, the LRC guide covers file format, importing and matching.",
      ],
      links: [
        { label: "Set up your lyrics window", href: "/setup" },
        { label: "Import LRC files", href: "/lrc" },
      ],
    },
    {
      id: "contact",
      title: "Tell us what you’re seeing.",
      paragraphs: [
        "Email floatinglyricsapp@gmail.com for help. Include your phone model, Android version, Floating Lyrics version, music app, and a short description of what you expected and what happened.",
        "For a lyric problem, include the song title, artist, recording version and whether you imported an LRC file. A screenshot can help; hide personal information before sending it. Never send passwords or sign-in codes.",
      ],
      links: [
        {
          label: "Email Floating Lyrics support",
          href: `mailto:${supportEmail}?subject=Floating%20Lyrics%20support`,
        },
      ],
    },
    {
      id: "account-deletion",
      title: "Request account deletion.",
      paragraphs: [
        "If you created a Floating Lyrics account, email floatinglyricsapp@gmail.com from the email address associated with that account. Use the subject Floating Lyrics account deletion and state that you want your account and associated personal data deleted.",
        "If you can no longer access that email address, explain this in your request so support can help verify account ownership. Do not send a password. Ask support to clarify any data that must be retained and the expected completion time.",
        "Uninstalling the app is separate from deleting an account, and deleting an account does not automatically cancel an active Google Play subscription. Manage or cancel Floating Lyric Pro in Google Play Subscriptions, and read the privacy page for details on data handling, billing and deletion rights.",
      ],
      links: [
        {
          label: "Email an account deletion request",
          href: `mailto:${supportEmail}?subject=Floating%20Lyrics%20account%20deletion`,
        },
        { label: "Read privacy information", href: "/privacy" },
      ],
    },
    {
      id: "downloads",
      title: "Another way to download.",
      paragraphs: [
        "Google Play is the primary installation route. An official GitHub release mirror is available if you need an alternative. Check the release notes and Android installation requirements before choosing an APK. If an APK redirects you to Google Play, install from the Play listing or contact support for help.",
      ],
      links: [
        {
          label: "Get Floating Lyrics on Google Play",
          href: "https://play.google.com/store/apps/details?id=com.floating.lyrics",
        },
        {
          label: "View official GitHub releases",
          href: "https://github.com/fewling/flutter-floating-lyric-releases/releases",
        },
        { label: "Back to Floating Lyrics", href: "/" },
      ],
    },
  ],
};
