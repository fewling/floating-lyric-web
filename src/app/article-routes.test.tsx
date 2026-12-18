import { expect, test } from "vitest";
import { render, screen } from "@testing-library/react";
import SetupPage from "./setup/page";

test("setup explains both Android permissions and offers the import guide", () => {
  render(<SetupPage />);
  expect(
    screen.getByRole("heading", { level: 1, name: "Your first lyrics window." }),
  ).toBeInTheDocument();
  expect(screen.getByText(/notification access.*music app/i)).toBeInTheDocument();
  expect(screen.getByText(/display over other apps.*lyrics window/i)).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Import your LRC files" })).toHaveAttribute(
    "href",
    "/lrc",
  );
});

test("LRC readers can download an original timed example and find matching guidance", async () => {
  const { default: LrcPage } = await import("./lrc/page");
  render(<LrcPage />);
  expect(screen.getByRole("link", { name: "Download the original LRC example" })).toHaveAttribute(
    "download",
  );
  expect(screen.getByRole("link", { name: "Download the original LRC example" })).toHaveAttribute(
    "href",
    "/samples/Small Hours - Floating Lyrics.lrc",
  );
  expect(screen.getByText(/exact recording/)).toBeInTheDocument();
});

test("privacy readers can reach the policy linked from the actual Play listing", async () => {
  const { default: PrivacyPage } = await import("./privacy/page");
  render(<PrivacyPage />);
  expect(screen.getByRole("link", { name: "Read the app privacy policy" })).toHaveAttribute(
    "href",
    "https://www.freeprivacypolicy.com/live/07b620af-c36c-429e-85ab-f2e666a94135",
  );
  const updatedTime = screen.getByText("December 19, 2026");
  expect(updatedTime.tagName).toBe("TIME");
  expect(updatedTime).toHaveAttribute("datetime", "2026-12-19");
});

test("privacy page discloses translation cache, BYOK, offline pronunciation, and Pro billing", async () => {
  const { default: PrivacyPage } = await import("./privacy/page");
  render(<PrivacyPage />);

  expect(screen.getByText(/LRCLIB.*cached on our servers for up to 90 days/i)).toBeInTheDocument();
  expect(
    screen.getByText(/cryptographic hash of the lyric text.*no user ID attached/i),
  ).toBeInTheDocument();
  expect(screen.getByText(/locally imported/i)).toBeInTheDocument();
  expect(screen.getByText(/user-edited lyrics/i)).toBeInTheDocument();
  expect(screen.getByText(/never written to our application logs/i)).toBeInTheDocument();

  expect(screen.getByText(/Android Keystore/i)).toBeInTheDocument();
  expect(
    screen.getByText(/directly from your device to your chosen AI provider/i),
  ).toBeInTheDocument();

  expect(
    screen.getByText(
      /Korean Romanization, Mandarin Pinyin and Japanese Kana Romaji.*100% locally on your device with no network transmission/i,
    ),
  ).toBeInTheDocument();

  expect(screen.getByText(/Google Play Billing and managed via RevenueCat/i)).toBeInTheDocument();
  expect(screen.getByText("entitlements/{uid}")).toBeInTheDocument();
  expect(screen.getByText(/Public Release Mirror builds/i)).toBeInTheDocument();
  expect(
    screen.getByText(/never collects or stores your payment card or billing credentials/i),
  ).toBeInTheDocument();
});

test("account holders can email deletion requests to the current public support address", async () => {
  const { default: SupportPage } = await import("./support/page");
  render(<SupportPage />);
  expect(screen.getByRole("link", { name: "Email an account deletion request" })).toHaveAttribute(
    "href",
    "mailto:floatinglyricsapp@gmail.com?subject=Floating%20Lyrics%20account%20deletion",
  );
  expect(
    screen.getByText(/from the email address associated with that account/),
  ).toBeInTheDocument();
  expect(
    screen.getByText(/Manage or cancel Floating Lyric Pro in Google Play Subscriptions/i),
  ).toBeInTheDocument();
});
