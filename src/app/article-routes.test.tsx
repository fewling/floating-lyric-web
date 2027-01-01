import { expect, test } from "vitest";
import { render, screen } from "@testing-library/react";
import SetupPage from "./setup/page";

const RETIRED_PRO_AND_FEATURE_PATTERN =
  /Floating Lyric Pro|entitlements\/\{uid\}|free trial|monthly or yearly|Google Play Subscriptions|active Google Play subscription|rather than a word-by-word karaoke effect|BYOK|API key|Android Keystore|offline pronunciation|Visual Script|yt-dlp|camera.*auto-hide|game.*auto-hide|Window Configs|\$\d+\.\d{2}|A[–-]B Loop|Chorus Loop|Karaoke Credits|Karaoke Studio|Studio Audio Sync|starter credits|credit packs?|pay-per-use|karaokeCredits\/\{uid\}|RevenueCat|3-step\s+(guided\s+)?onboarding|Permission Rescue|Try Live Preview/i;

function expectNoRetiredDisclosures(container: HTMLElement) {
  expect(container.textContent).not.toMatch(RETIRED_PRO_AND_FEATURE_PATTERN);
}

test("setup explains direct-to-Play 2-row permissions, .elrc sweep, and offers the import guide", () => {
  const { container } = render(<SetupPage />);
  expect(
    screen.getByRole("heading", { level: 1, name: "Your first lyrics window." }),
  ).toBeInTheDocument();
  expect(
    screen.getByRole("heading", { level: 2, name: "Direct-to-Play Setup & On-Demand Permissions" }),
  ).toBeInTheDocument();
  expect(
    screen.getByText(/launches straight to the Play tab.*2-row.*permission sheet/i),
  ).toBeInTheDocument();
  expect(screen.getByText(/notification access.*music app/i)).toBeInTheDocument();
  expect(screen.getByText(/display over other apps.*lyrics window/i)).toBeInTheDocument();
  expect(
    screen.getByText(/Enhanced LRC \(\.elrc\) files enable word-by-word sweep highlighting/i),
  ).toBeInTheDocument();
  expect(
    screen
      .getByRole("link", { name: "Import your LRC files" })
      .getAttribute("href")
      ?.replace(/\/$/, ""),
  ).toBe("/lrc");
  expect(screen.getByText(/Live Overlay Preview/i)).toBeInTheDocument();
  expect(screen.getAllByText(/Now Playing widget/i).length).toBeGreaterThanOrEqual(1);
  expect(screen.getByText(/automatically restores your floating overlay/i)).toBeInTheDocument();
  expect(screen.getByText(/Frosted Glass/i)).toBeInTheDocument();
  expect(
    screen.getByRole("heading", { level: 2, name: "OEM Health Troubleshooter" }),
  ).toBeInTheDocument();
  const updatedTime = screen.getByText("January 1, 2027");
  expect(updatedTime.tagName).toBe("TIME");
  expect(updatedTime).toHaveAttribute("datetime", "2027-01-01");
  expectNoRetiredDisclosures(container);
});

test("LRC guide covers standard .lrc, Enhanced LRC (.elrc) sweep, import/export, and timing offset", async () => {
  const { default: LrcPage } = await import("./lrc/page");
  const { container } = render(<LrcPage />);
  expect(screen.getByRole("link", { name: "Download the original LRC example" })).toHaveAttribute(
    "download",
  );
  expect(screen.getByRole("link", { name: "Download the original LRC example" })).toHaveAttribute(
    "href",
    "/samples/Small Hours - Floating Lyrics.lrc",
  );
  expect(screen.getByText(/exact recording/i)).toBeInTheDocument();
  expect(screen.getByText(/word-by-word \.elrc sweep highlighting/i)).toBeInTheDocument();
  expect(
    screen.getByText(/Android share sheet, or pasted directly from your clipboard/i),
  ).toBeInTheDocument();
  expect(screen.getByText(/embedded music-folder lyrics/i)).toBeInTheDocument();
  expect(screen.getByText(/instant sorting/i)).toBeInTheDocument();
  expect(screen.getByText(/multi-select batch export and delete/i)).toBeInTheDocument();
  expect(screen.getAllByText(/monospace \.elrc editor/i).length).toBeGreaterThanOrEqual(1);
  expect(screen.getByText(/ZIP backup\/restore/i)).toBeInTheDocument();
  expect(screen.getAllByText(/lossless export/i).length).toBeGreaterThanOrEqual(1);
  expect(screen.getByText(/Shift-JIS/i)).toBeInTheDocument();
  expect(screen.getByText(/timing offset adjustment/i)).toBeInTheDocument();
  expect(screen.getByText(/<00:00\.000>The/i)).toBeInTheDocument();
  const updatedTime = screen.getByText("January 1, 2027");
  expect(updatedTime.tagName).toBe("TIME");
  expect(updatedTime).toHaveAttribute("datetime", "2027-01-01");
  expectNoRetiredDisclosures(container);
});

test("privacy readers can reach the policy linked from the actual Play listing", async () => {
  const { default: PrivacyPage } = await import("./privacy/page");
  const { container } = render(<PrivacyPage />);
  expect(screen.getByRole("link", { name: "Read the app privacy policy" })).toHaveAttribute(
    "href",
    "https://www.freeprivacypolicy.com/live/07b620af-c36c-429e-85ab-f2e666a94135",
  );
  const updatedTime = screen.getByText("January 1, 2027");
  expect(updatedTime.tagName).toBe("TIME");
  expect(updatedTime).toHaveAttribute("datetime", "2027-01-01");
  expectNoRetiredDisclosures(container);
});

test("privacy page discloses translation cache, local lyric storage, and deletion without retired or unreleased claims", async () => {
  const { default: PrivacyPage } = await import("./privacy/page");
  const { container } = render(<PrivacyPage />);

  expect(screen.getByText(/LRCLIB.*cached on our servers for up to 90 days/i)).toBeInTheDocument();
  expect(
    screen.getByText(/cryptographic hash of the lyric text.*no user ID attached/i),
  ).toBeInTheDocument();
  expect(screen.getByText(/stored in the shared translation cache/i)).toBeInTheDocument();
  expect(screen.getAllByText(/locally imported/i).length).toBeGreaterThanOrEqual(2);
  expect(screen.getAllByText(/user-edited lyrics/i).length).toBeGreaterThanOrEqual(2);
  expect(screen.getByText(/never written to our application logs/i)).toBeInTheDocument();

  expect(
    screen.getByRole("heading", { level: 2, name: "Local lyric files stay on your device." }),
  ).toBeInTheDocument();
  expect(screen.getByText(/stored locally on your Android device/i)).toBeInTheDocument();
  expect(
    screen.getByText(/permanently removes your Firebase account and associated online account/i),
  ).toBeInTheDocument();
  expectNoRetiredDisclosures(container);
});

test("support page covers setup/import help, downloads, and account deletion without unreleased Karaoke Credits or retired Pro wording", async () => {
  const { default: SupportPage } = await import("./support/page");
  const { container } = render(<SupportPage />);
  expect(screen.getByRole("link", { name: "Email an account deletion request" })).toHaveAttribute(
    "href",
    "mailto:floatinglyricsapp@gmail.com?subject=Floating%20Lyrics%20account%20deletion",
  );
  expect(
    screen.getByText(/from the email address associated with that account/),
  ).toBeInTheDocument();
  expect(
    screen.getByText(/Uninstalling the app is separate from deleting an account/i),
  ).toBeInTheDocument();
  const updatedTime = screen.getByText("January 1, 2027");
  expect(updatedTime.tagName).toBe("TIME");
  expect(updatedTime).toHaveAttribute("datetime", "2027-01-01");
  expectNoRetiredDisclosures(container);
});

test("all internal guide links declare canonical trailing-slash paths and render as M3E pills", async () => {
  const { setupArticle, lrcArticle, privacyArticle, supportArticle } =
    await import("@/content/articles");
  for (const article of [setupArticle, lrcArticle, privacyArticle, supportArticle]) {
    for (const section of article.sections) {
      for (const link of section.links ?? []) {
        if (link.href.startsWith("/") && !link.download) {
          const [pathname] = link.href.split("#");
          expect(pathname.endsWith("/")).toBe(true);
        }
      }
    }
  }

  const { container } = render(<SetupPage />);
  const pills = container.querySelectorAll(".article-links a.article-link-pill");
  expect(pills.length).toBeGreaterThanOrEqual(3);
});
