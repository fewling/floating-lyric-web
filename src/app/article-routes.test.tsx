import { expect, test } from "vitest";
import { render, screen } from "@testing-library/react";
import SetupPage from "./setup/page";

const RETIRED_PRO_AND_FEATURE_PATTERN =
  /Floating Lyric Pro|entitlements\/\{uid\}|free trial|monthly or yearly|Google Play Subscriptions|active Google Play subscription|rather than a word-by-word karaoke effect|BYOK|API key|Android Keystore|offline pronunciation|Visual Script|yt-dlp|camera.*auto-hide|game.*auto-hide|Window Configs|\$\d+\.\d{2}|A[–-]B Loop|Chorus Loop/i;

function expectNoRetiredDisclosures(container: HTMLElement) {
  expect(container.textContent).not.toMatch(RETIRED_PRO_AND_FEATURE_PATTERN);
}

test("setup explains both Android permissions, .elrc sweep, and offers the import guide", () => {
  const { container } = render(<SetupPage />);
  expect(
    screen.getByRole("heading", { level: 1, name: "Your first lyrics window." }),
  ).toBeInTheDocument();
  expect(screen.getByText(/notification access.*music app/i)).toBeInTheDocument();
  expect(screen.getByText(/display over other apps.*lyrics window/i)).toBeInTheDocument();
  expect(
    screen.getByText(/Enhanced LRC \(\.elrc\) files.*word-level karaoke sweep highlighting/i),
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
  expect(screen.getByText(/Try Live Preview/i)).toBeInTheDocument();
  expect(
    screen.getByRole("heading", { level: 2, name: "OEM Health Troubleshooter" }),
  ).toBeInTheDocument();
  const updatedTime = screen.getByText("December 26, 2026");
  expect(updatedTime.tagName).toBe("TIME");
  expect(updatedTime).toHaveAttribute("datetime", "2026-12-26");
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
  expect(screen.getByText(/word-level karaoke sweep highlighting/i)).toBeInTheDocument();
  expect(
    screen.getByText(/Android share sheet, or pasted directly from your clipboard/i),
  ).toBeInTheDocument();
  expect(screen.getByText(/embedded music-folder lyrics/i)).toBeInTheDocument();
  expect(screen.getByText(/instant sorting/i)).toBeInTheDocument();
  expect(screen.getByText(/multi-select batch export and delete/i)).toBeInTheDocument();
  expect(screen.getByText(/monospace \.elrc editor/i)).toBeInTheDocument();
  expect(screen.getByText(/ZIP backup\/restore/i)).toBeInTheDocument();
  expect(screen.getAllByText(/lossless export/i).length).toBeGreaterThanOrEqual(1);
  expect(screen.getByText(/Shift-JIS/i)).toBeInTheDocument();
  expect(screen.getByText(/timing offset adjustment/i)).toBeInTheDocument();
  expect(screen.getByText(/<00:00\.000>The/i)).toBeInTheDocument();
  const updatedTime = screen.getByText("December 26, 2026");
  expect(updatedTime.tagName).toBe("TIME");
  expect(updatedTime).toHaveAttribute("datetime", "2026-12-26");
  expectNoRetiredDisclosures(container);
});

test("privacy readers can reach the policy linked from the actual Play listing", async () => {
  const { default: PrivacyPage } = await import("./privacy/page");
  const { container } = render(<PrivacyPage />);
  expect(screen.getByRole("link", { name: "Read the app privacy policy" })).toHaveAttribute(
    "href",
    "https://www.freeprivacypolicy.com/live/07b620af-c36c-429e-85ab-f2e666a94135",
  );
  const updatedTime = screen.getByText("December 23, 2026");
  expect(updatedTime.tagName).toBe("TIME");
  expect(updatedTime).toHaveAttribute("datetime", "2026-12-23");
  expectNoRetiredDisclosures(container);
});

test("privacy page discloses translation cache, Karaoke Credits, ephemeral audio alignment, and deletion without retired claims", async () => {
  const { default: PrivacyPage } = await import("./privacy/page");
  const { container } = render(<PrivacyPage />);

  expect(screen.getByText(/LRCLIB.*cached on our servers for up to 90 days/i)).toBeInTheDocument();
  expect(
    screen.getByText(/cryptographic hash of the lyric text.*no user ID attached/i),
  ).toBeInTheDocument();
  expect(screen.getByText(/stored in the shared translation cache/i)).toBeInTheDocument();
  expect(screen.getAllByText(/locally imported/i)).toHaveLength(2);
  expect(screen.getAllByText(/user-edited lyrics/i)).toHaveLength(2);
  expect(screen.getByText(/never written to our application logs/i)).toBeInTheDocument();

  expect(
    screen.getByRole("heading", { level: 2, name: "Pay-per-use Karaoke Credits." }),
  ).toBeInTheDocument();
  expect(screen.getByText(/complimentary starter credits/i)).toBeInTheDocument();
  expect(screen.getByText(/Google Play Billing and managed via RevenueCat/i)).toBeInTheDocument();
  expect(screen.getAllByText("karaokeCredits/{uid}")).toHaveLength(2);
  expect(screen.getByText(/Public Release Mirror builds/i)).toBeInTheDocument();
  expect(
    screen.getByText(/never collects or stores your payment card or billing credentials/i),
  ).toBeInTheDocument();

  expect(
    screen.getByText(
      /operates strictly on audio files supplied directly by you from your own device/i,
    ),
  ).toBeInTheDocument();
  expect(screen.getByText(/does not download or scrape audio/i)).toBeInTheDocument();
  expect(screen.getByText(/deleted after processing or expiration/i)).toBeInTheDocument();
  expect(
    screen.getByText(
      /only anonymized timing metadata may be cached.*never lyric text and never user audio/i,
    ),
  ).toBeInTheDocument();

  expect(
    screen.getByText(/one-time purchases rather than recurring subscriptions/i),
  ).toBeInTheDocument();
  expectNoRetiredDisclosures(container);
});

test("support page covers Karaoke Credits billing and account deletion without retired Pro subscription wording", async () => {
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
    screen.getByRole("heading", { level: 2, name: "Karaoke Credits & billing." }),
  ).toBeInTheDocument();
  expect(screen.getAllByText("karaokeCredits/{uid}")).toHaveLength(2);
  expect(
    screen.getByText(
      /one-time purchases rather than recurring subscriptions, with Google Play handling billing and refunds/i,
    ),
  ).toBeInTheDocument();
  const updatedTime = screen.getByText("December 23, 2026");
  expect(updatedTime.tagName).toBe("TIME");
  expect(updatedTime).toHaveAttribute("datetime", "2026-12-23");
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
