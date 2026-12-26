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
  intro:
    "Three focused tabs — Play, Lyrics, and Settings — keep playback in your music app while Floating Lyrics brings synchronized words alongside it.",
  description:
    "Set up Floating Lyrics on Android with the 3-step guided onboarding, Play tab live tuning and curated Overlay Themes, Material You Now Playing widget, GPU fluid Lyric Stage, and OEM health.",
  lastUpdated: {
    iso: "2026-12-26",
    label: "December 26, 2026",
  },
  sections: [
    {
      id: "permissions",
      title: "3-Step Guided Onboarding & Permissions",
      paragraphs: [
        "Floating Lyrics guides you through setup in under 60 seconds with live emerald readiness checkmarks and an M3E Permission Rescue sheet if either permission is skipped.",
        "Notification access lets Floating Lyrics detect your music app and follow its playback information (separate from permission to post notifications). Display over other apps allows the lyrics window to float while another app is on screen.",
      ],
      steps: [
        [
          { emphasis: "Step 1 — Music access:" },
          " choose ",
          { emphasis: "Grant Access" },
          " for notification access, select Floating Lyrics in Android settings, and enable ",
          { emphasis: "Allow notification access" },
          ". Returning to the app advances automatically once granted.",
        ],
        [
          { emphasis: "Step 2 — Display over other apps:" },
          " choose ",
          { emphasis: "Grant Access" },
          " for the overlay permission, enable ",
          { emphasis: "Allow display over other apps" },
          ", and tap ",
          { emphasis: "Try Live Preview" },
          " to see your floating lyrics immediately.",
        ],
        [
          { emphasis: "Step 3 — Background survival:" },
          " review the live readiness checklist and optional OEM battery survival tips, then tap ",
          { emphasis: "Done" },
          " to land on the Play tab.",
        ],
      ],
    },
    {
      id: "playback",
      title: "Play tab, GPU Fluid Lyric Stage & Material You widget",
      paragraphs: [
        "Start playback in your music app, then return to Floating Lyrics. Floating Lyrics is organized around three Material 3 Expressive tabs—Play, Lyrics, and Settings—with Android 14+ Predictive Back support and an Android 13+ Monochrome themed app icon. Your music player still handles audio playback.",
        [
          "On the ",
          { emphasis: "Play" },
          " tab, the ",
          { emphasis: "Live Overlay Preview" },
          " reflects your real active track and lyrics. Fine-tune ",
          { emphasis: "Opacity" },
          ", ",
          { emphasis: "Timing" },
          ", and ",
          { emphasis: "Size" },
          " right from the inline live tuning deck, tap ",
          { emphasis: "Appearance & Translation" },
          " to customize themes, and use the primary ",
          { emphasis: "Overlay On/Off" },
          " control in the bottom thumb zone to launch or hide the floating window.",
        ],
        [
          "For fullscreen singing or desk standby, open ",
          { emphasis: "Lyric Stage" },
          " featuring an ",
          { emphasis: "album-art GPU fluid shader backdrop" },
          " and a ",
          { emphasis: "landscape desk standby clock" },
          ". Long-press a line in Lyric Stage—or tap Share in any saved track—to export 1–4 lines plus optional translation as a styled PNG ",
          { emphasis: "Lyric Quote Card" },
          " across Album Art or the 5 curated M3E themes. When opened from the floating overlay, dismissing Lyric Stage automatically restores your floating overlay and returns you to your previous app.",
        ],
        [
          "You can also control lyrics from anywhere on Android: add the Material You rounded ",
          { emphasis: "Now Playing widget" },
          " to your home screen, toggle the overlay from the ",
          { emphasis: "Quick Settings tile" },
          " (with 1-tap pinning in Settings on Android 13+), or press and hold the app icon for ",
          { emphasis: "Launcher App Shortcuts" },
          " straight to Toggle Overlay, Lyric Stage, or Lyrics Hub.",
        ],
        "Synchronized lyrics use timestamps to follow playback position. Standard .lrc files highlight the current lyric line, while Enhanced LRC (.elrc) files and Karaoke Studio Audio Sync enable word-level karaoke sweep highlighting by default in both the overlay and Lyric Stage. A matching timed lyric file is needed for the song and recording.",
        "Online lyric lookup can vary by track or return a different recording. Open the unified Lyrics Hub to scan embedded music folders or import your own .elrc, .lrc, or .txt lyrics whenever you want an exact match.",
      ],
      links: [{ label: "Import your LRC files", href: "/lrc/" }],
    },
    {
      id: "oem-health",
      title: "OEM Health Troubleshooter",
      paragraphs: [
        [
          "Manufacturer battery optimizations on Samsung, Xiaomi, Oppo, Vivo, and other Android phones can interrupt background music detection even after permissions are granted. Open the built-in 5-check ",
          { emphasis: "“Why did lyrics stop?”" },
          " OEM Health Troubleshooter—surfaced right on the ",
          { emphasis: "Play" },
          " tab with a live issue badge count as well as in ",
          { emphasis: "Settings" },
          ".",
        ],
      ],
      items: [
        [
          { emphasis: "Notification & overlay permissions:" },
          " verifies both core Android permissions are active and opens the exact system toggle if either was reset.",
        ],
        [
          { emphasis: "Battery & background autostart:" },
          " provides Play-safe system settings deep links so your phone does not silently pause the lyrics listener.",
        ],
        [
          { emphasis: "Media App Filter:" },
          " lets you enable your music apps while excluding podcasts, audiobooks, or video players from triggering the overlay.",
        ],
      ],
    },
    {
      id: "troubleshooting",
      title: "Troubleshooting",
      items: [
        [
          { emphasis: "No music detected:" },
          " confirm playback is active, check ",
          { emphasis: "Media App Filter" },
          " so your music player is enabled, and recheck notification access through the OEM Health Troubleshooter.",
        ],
        [
          { emphasis: "No lyrics window:" },
          " recheck display-over-other-apps permission, tap the bottom thumb-zone ",
          { emphasis: "Overlay On/Off" },
          " button on the Play tab, then switch to another app.",
        ],
        [
          { emphasis: "Wrong or missing lyrics:" },
          " check the detected title and artist, try Quick Lyric Switcher for another version, or import a matching .lrc or .elrc file in the Lyrics Hub. Lyric availability and player compatibility vary.",
        ],
        [
          { emphasis: "Lyrics ahead or behind:" },
          " check that the file matches the exact recording, including live versions, remasters, and introductory silence. If every line is consistently early or late, adjust the timing offset in one tap inside the app; timestamps for a different recording will not align reliably.",
        ],
        [
          { emphasis: "Stops in the background:" },
          " run the 5-check OEM Health Troubleshooter from the Play tab’s live issue badge or Settings to review your phone’s battery and background-app restrictions. Settings differ by phone.",
        ],
      ],
      links: [{ label: "Get help with your setup", href: "/support/" }],
    },
    {
      id: "appearance",
      title: "Overlay Appearance, Curated Themes & Custom Presets",
      paragraphs: [
        [
          "Drag the floating window’s corner resize grip freely from a slim one-line strip to a larger multi-line card, tune ",
          { emphasis: "Opacity, Timing, and Size" },
          " inline on the Play tab, or use ",
          { emphasis: "Reset Overlay Layout" },
          " anytime.",
        ],
        [
          "Open ",
          { emphasis: "Overlay Appearance" },
          " from the Play tab’s ",
          { emphasis: "Appearance & Translation" },
          " row—or use the compact ",
          { emphasis: "Quick-Theme Switcher" },
          " right inside the floating overlay’s appearance controls—to switch between 5 curated M3E presets—",
          { emphasis: "Frosted Glass" },
          ", ",
          { emphasis: "High-Contrast Cinema" },
          ", ",
          { emphasis: "Minimal Neon" },
          ", ",
          { emphasis: "Dynamic App Tint" },
          ", and ",
          { emphasis: "Paper Light" },
          "—or tap ",
          { emphasis: "Save look" },
          " to save custom presets, share or import preset codes, and revert with ",
          { emphasis: "1-tap Undo" },
          ".",
        ],
        [
          "Inside ",
          { emphasis: "Overlay Appearance" },
          ", you can also customize ",
          { emphasis: "Styling" },
          " (border, colors, opacity, font family, max font size, outline, and alignment), ",
          { emphasis: "Element Visibilities" },
          " (milliseconds, progress bar, blank-line hiding, transitions, and tolerance), and ",
          { emphasis: "Translation & Sing-Along Romanization" },
          " (preferred language, Stacked or Side-by-Side layout, and Romaji, Romaja, or Pinyin under foreign lyrics).",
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

const elrcExample = `[ti:Small Hours]
[ar:Floating Lyrics]
[00:00.000]<00:00.000>The <00:00.350>city <00:00.900>settles <00:01.650>into <00:02.250>blue
[00:04.000]<00:04.000>A <00:04.300>little <00:04.850>light <00:05.450>comes <00:06.100>drifting <00:06.950>through`;

export const lrcArticle: Article = {
  eyebrow: "LRC guide",
  title: "Your lyrics. Right on time.",
  intro:
    "Bring standard .lrc, word-level Enhanced LRC (.elrc), or plain .txt files into the unified Lyrics Hub.",
  description:
    "Learn how to scan embedded music folders, prepare, edit in the monospace .elrc editor, import, and ZIP-backup standard .lrc and word-level Enhanced LRC (.elrc) files in the Floating Lyrics Hub, use default word-level karaoke sweep, generate timing with pay-per-use Karaoke Credits, and adjust timing offset.",
  lastUpdated: {
    iso: "2026-12-26",
    label: "December 26, 2026",
  },
  sections: [
    {
      id: "format",
      title: "Standard .lrc and Enhanced LRC (.elrc) formats",
      paragraphs: [
        [
          "A standard ",
          { code: ".lrc" },
          " file pairs each lyric line with a timestamp such as ",
          { code: "[00:04.000]" },
          " (four seconds into the recording). Floating Lyrics follows your music app’s playback position to highlight the current line.",
        ],
        [
          "An Enhanced LRC (",
          { code: ".elrc" },
          ") file adds inline word-level timestamps such as ",
          { code: "<00:04.300>" },
          " inside each line. Floating Lyrics automatically renders smooth ",
          { emphasis: "word-level karaoke sweep highlighting" },
          " (enabled by default) for ",
          { code: ".elrc" },
          " files and tracks aligned with Karaoke Studio Audio Sync.",
        ],
        [
          "Keep the ",
          { code: ".lrc" },
          " or ",
          { code: ".elrc" },
          " extension and include title (",
          { code: "[ti:...]" },
          ") and artist (",
          { code: "[ar:...]" },
          ") tags. You can also name the file ",
          { code: "Title - Artist.lrc" },
          " or ",
          { code: "Artist - Title.elrc" },
          " to match the metadata reported by your music app.",
        ],
      ],
    },
    {
      id: "example",
      title: "Standard LRC example",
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
      id: "word-level",
      title: "Word-level karaoke sweep (.elrc)",
      paragraphs: [
        "When inline word timestamps are present, Floating Lyrics sweeps cleanly across each word in time with the music by default—both in the floating overlay and in fullscreen Lyric Stage—instead of jumping only line by line.",
        "You can import existing Enhanced LRC (.elrc) files for free, or generate word-level timestamps strictly from local audio files you supply from your own device using Karaoke Studio Audio Sync (2 complimentary starter credits on verified email sign-in, plus optional one-time pay-per-use packs—no recurring subscription).",
      ],
      code: elrcExample,
      links: [
        {
          label: "How Karaoke Studio Audio Sync handles local audio",
          href: "/privacy/#audio-alignment",
        },
      ],
    },
    {
      id: "import",
      title: "Unified Lyrics Hub: folder scan, editor & ZIP backup",
      paragraphs: [
        [
          "The unified ",
          { emphasis: "Lyrics" },
          " tab brings browsing, search, format filtering, ",
          { emphasis: "instant sorting" },
          " (recently updated, title, artist, or format), and long-press ",
          { emphasis: "multi-select batch export and delete" },
          " into one place. Scan ",
          { emphasis: "embedded music-folder lyrics" },
          " automatically or import ",
          { code: ".elrc" },
          ", ",
          { code: ".lrc" },
          ", and plain-text ",
          { code: ".txt" },
          " files—whether picked from device storage, sent from another app via the Android share sheet, or pasted directly from your clipboard.",
        ],
        [
          "Automatic encoding detection repairs common ",
          { code: "UTF-8" },
          ", ",
          { code: "Shift-JIS" },
          ", ",
          { code: "GBK" },
          ", and ",
          { code: "EUC-KR" },
          " text issues so CJK and international lyrics import without garbled characters.",
        ],
        [
          "Edit timestamps cleanly in the ",
          { emphasis: "monospace .elrc editor" },
          " with pixel-aligned timestamp columns and an ",
          { emphasis: "unsaved-changes guard" },
          "—or turn untimed plain-text lyrics into synced ",
          { code: ".lrc" },
          " files offline with the ",
          { emphasis: "Tap-to-Sync Studio" },
          " by tapping along with any streaming player. When you back up your collection, ",
          { emphasis: "lossless export" },
          " and ",
          { emphasis: "ZIP backup/restore" },
          " preserve metadata tags, line timing, and word-level timestamps.",
        ],
      ],
      steps: [
        "Save your .elrc, .lrc, or .txt lyric file on your Android phone (such as Downloads), or copy the timed lyrics to your clipboard.",
        [
          "Open the ",
          { emphasis: "Lyrics" },
          " tab and choose ",
          { emphasis: "Import" },
          ", or share the file directly to Floating Lyrics from another app. Review the title, artist, and album while your song is playing.",
        ],
        ["Pick your file—or paste your lyrics directly—and wait for importing to finish."],
        "Play the matching song in your music app. Confirm the detected title and artist, and verify that line or word-level karaoke sweep follows playback.",
      ],
      links: [{ label: "Check Android permissions", href: "/setup/" }],
    },
    {
      id: "matching",
      title: "Match lyrics and adjust timing offset",
      paragraphs: [
        "Use timestamps made for the exact recording you are playing. A live performance, radio edit or remaster can have a different opening or arrangement, even when the title and artist are the same.",
        [
          "If every line or word arrives consistently early or late—for example, because of a slightly longer intro—use the in-app ",
          { emphasis: "timing offset adjustment" },
          " to shift lyrics forward or backward without rewriting the file.",
        ],
        "If a file does not import, check that it is plain text (.lrc, .elrc, or .txt) with valid timestamps and actual lyric lines. Renaming a PDF or web page to .lrc does not convert it.",
        "If the file imports but does not appear for a song, compare its title and artist tags or filename with the detected playback information. For untimed text, you can add timestamps manually or align it against your own local audio file with Karaoke Studio Audio Sync.",
      ],
      links: [
        { label: "Ask for import help", href: "/support/" },
        { label: "Explore Floating Lyrics", href: "/" },
      ],
    },
  ],
};

export const privacyArticle: Article = {
  eyebrow: "Privacy",
  title: "Know what you’re sharing.",
  intro:
    "Permissions, AI translation, pay-per-use Karaoke Credits, ephemeral audio alignment, and how to get in touch.",
  description:
    "Read how Floating Lyrics handles Android permissions, shared AI translation caching, pay-per-use Karaoke Credits, ephemeral audio alignment, and account deletion.",
  lastUpdated: {
    iso: "2026-12-23",
    label: "December 23, 2026",
  },
  sections: [
    {
      id: "app-policy",
      title: "The app’s published policy.",
      paragraphs: [
        "Floating Lyrics is an Android app by Felix Wong. Its Google Play listing links to the privacy policy below, and this page provides up-to-date disclosures covering Android permissions, AI translation caching, pay-per-use Karaoke Credits, and ephemeral audio alignment.",
        "Permissions alone do not describe every data practice. Features that use online services, consumable credit purchases, or an account involve information beyond what is stored on your phone. Contact support if you need clarification about a particular feature.",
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
      links: [{ label: "Understand setup permissions", href: "/setup/" }],
    },
    {
      id: "translation-cache",
      title: "AI translation and shared cache.",
      paragraphs: [
        "When you translate unmodified lyrics from public online lyric catalogs (such as LRCLIB) using our built-in AI translation service with a verified account, the anonymized translation may be cached on our servers for up to 90 days to improve speed and reliability.",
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
          " or ",
          { code: ".elrc" },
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
      id: "karaoke-credits",
      title: "Pay-per-use Karaoke Credits.",
      paragraphs: [
        [
          { emphasis: "Karaoke Studio Audio Sync" },
          " uses optional pay-per-use consumable ",
          { emphasis: "Karaoke Credits" },
          " rather than a recurring subscription. Verified email sign-in may include complimentary starter credits, and additional one-time consumable credit packs are processed via Google Play Billing and managed via RevenueCat.",
        ],
      ],
      items: [
        [
          { emphasis: "Synced credit wallet:" },
          " your credit balance and usage ledger are linked to your verified Firebase account ID (",
          { code: "karaokeCredits/{uid}" },
          ") so unused credits stay synced across your devices and Public Release Mirror builds.",
        ],
        [
          { emphasis: "One-time consumable packs:" },
          " Karaoke Credit packs are one-time purchases with no automatic renewals. Google Play handles payment processing, purchase receipts, and refunds.",
        ],
        [
          { emphasis: "No payment details collected:" },
          " Floating Lyrics never collects or stores your payment card or billing credentials.",
        ],
      ],
      links: [{ label: "Public Release Mirror & downloads", href: "/support/#downloads" }],
    },
    {
      id: "audio-alignment",
      title: "Ephemeral local audio alignment.",
      paragraphs: [
        "Karaoke Studio Audio Sync operates strictly on audio files supplied directly by you from your own device. Floating Lyrics does not download or scrape audio from external services.",
      ],
      items: [
        [
          { emphasis: "Transient audio processing:" },
          " uploaded audio is transmitted securely to Floating Lyrics’ alignment service solely to compute word-level timestamps. Transient audio files and alignment job data are deleted after processing or expiration.",
        ],
        [
          { emphasis: "Anonymized timing cache for public lyrics:" },
          " for unmodified public catalog lyrics where caching applies, only anonymized timing metadata may be cached to speed up repeat requests—never lyric text and never user audio.",
        ],
        [
          { emphasis: "Private files stay private:" },
          " user-supplied audio, locally imported lyric files, and user-edited lyrics are never published or shared with other users.",
        ],
      ],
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
        [
          "Deleting your account removes your Firebase account and linked ",
          { code: "karaokeCredits/{uid}" },
          " credit wallet record, including any remaining balance and usage ledger. Because consumable Karaoke Credit packs are one-time purchases rather than recurring subscriptions, there is nothing to cancel; Google Play handles billing and refund requests.",
        ],
      ],
      links: [
        { label: "Account deletion and support", href: "/support/#account-deletion" },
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
    "Get Floating Lyrics setup, LRC/.elrc import, and Karaoke Credits help, contact support, find alternative downloads, or request account deletion.",
  lastUpdated: {
    iso: "2026-12-23",
    label: "December 23, 2026",
  },
  sections: [
    {
      id: "guides",
      title: "A good place to start.",
      paragraphs: [
        "For a missing lyrics window or music detection problem, begin with Android permissions and playback setup. For your own lyric collection, the LRC guide covers standard .lrc and word-level .elrc formats, importing, lossless export, timing offset adjustment, and matching.",
      ],
      links: [
        { label: "Set up your lyrics window", href: "/setup/" },
        { label: "Import LRC & .elrc files", href: "/lrc/" },
      ],
    },
    {
      id: "contact",
      title: "Tell us what you’re seeing.",
      paragraphs: [
        "Email floatinglyricsapp@gmail.com for help. Include your phone model, Android version, Floating Lyrics version, music app, and a short description of what you expected and what happened.",
        "For a lyric problem, include the song title, artist, recording version and whether you imported an LRC or .elrc file. A screenshot can help; hide personal information before sending it. Never send passwords or sign-in codes.",
      ],
      links: [
        {
          label: "Email Floating Lyrics support",
          href: `mailto:${supportEmail}?subject=Floating%20Lyrics%20support`,
        },
      ],
    },
    {
      id: "karaoke-credits",
      title: "Karaoke Credits & billing.",
      paragraphs: [
        "Karaoke Studio Audio Sync uses optional pay-per-use consumable Karaoke Credits—no recurring subscription. Verified email sign-in may include complimentary starter credits, and one-time consumable credit packs are processed through Google Play Billing (managed via RevenueCat).",
        [
          "Your unused credit balance and usage ledger sync across devices via your verified Firebase account (",
          { code: "karaokeCredits/{uid}" },
          "). Audio alignment operates strictly on audio files you supply from your own device, and transient uploaded audio is deleted after processing. Google Play handles purchase billing and refunds; include your Google Play order ID if you email support about a credit pack.",
        ],
      ],
      links: [
        { label: "Read Karaoke Credits privacy disclosures", href: "/privacy/#karaoke-credits" },
      ],
    },
    {
      id: "account-deletion",
      title: "Request account deletion.",
      paragraphs: [
        "If you created a Floating Lyrics account, email floatinglyricsapp@gmail.com from the email address associated with that account. Use the subject Floating Lyrics account deletion and state that you want your account and associated personal data deleted.",
        "If you can no longer access that email address, explain this in your request so support can help verify account ownership. Do not send a password. Ask support to clarify any data that must be retained and the expected completion time.",
        [
          "Uninstalling the app is separate from deleting an account. Deleting your account permanently removes your Firebase account and linked ",
          { code: "karaokeCredits/{uid}" },
          " credit wallet record (including any unused credits). Consumable Karaoke Credit packs are one-time purchases rather than recurring subscriptions, with Google Play handling billing and refunds. Read the privacy page for full details on data handling and deletion rights.",
        ],
      ],
      links: [
        {
          label: "Email an account deletion request",
          href: `mailto:${supportEmail}?subject=Floating%20Lyrics%20account%20deletion`,
        },
        { label: "Read privacy information", href: "/privacy/" },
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
