import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import Home from "./page";
import { LyricsDemoProvider } from "@/components/LyricsDemo";

// Actual playback and gestures are tested against browser media engines in check-demo.mjs.
describe("Product experience", () => {
  it("keeps the Play route, distinguishes the browser demo from Android, and reflects direct-to-Play & .elrc sweep without unreleased Karaoke Credits or retired Pro copy", () => {
    const { container } = render(<Home />);
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("Your lyrics.");
    for (const link of screen.getAllByRole("link", { name: /Get the app/ })) {
      expect(link).toHaveAttribute(
        "href",
        "https://play.google.com/store/apps/details?id=com.floating.lyrics",
      );
    }
    expect(screen.getByText("Website demo audio")).toBeInTheDocument();
    expect(screen.getByText("Uses your music player")).toBeInTheDocument();
    expect(screen.getByText("Android illustration")).toBeInTheDocument();
    expect(
      screen
        .getByRole("link", { name: /Set up on Android/ })
        .getAttribute("href")
        ?.replace(/\/$/, ""),
    ).toBe("/setup");
    expect(
      screen.getByText(
        /built-in AI translation uses a verified account.*anonymized shared cache for up to 90 days/i,
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        /Enhanced LRC \(\.elrc\) files with inline word timestamps enable smooth word-by-word sweep highlighting by default/i,
      ),
    ).toBeInTheDocument();
    expect(
      screen.getAllByText(/open straight to the Play tab.*2-row permission sheet/i).length,
    ).toBeGreaterThanOrEqual(1);
    expect(container.textContent).not.toMatch(
      /Floating Lyric Pro|entitlements\/\{uid\}|free trial|monthly or yearly|Google Play Subscriptions|BYOK|API key|offline pronunciation|Visual Script|yt-dlp|\$\d+\.\d{2}|A[–-]B Loop|Chorus Loop|Karaoke Credits|Studio Audio Sync|starter credits|credit pack|pay-per-use|3-step\s+(guided\s+)?onboarding/i,
    );
    expect(screen.getByText(/Live Overlay Preview & thumb-zone CTA/i)).toBeInTheDocument();
    expect(screen.getByText(/Material You rounded Now Playing widget/i)).toBeInTheDocument();
    expect(screen.getByText(/Frosted Glass/i)).toBeInTheDocument();
    expect(screen.getByText(/Default \.elrc word sweep/i)).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: /Bilingual lines & Sing-Along Romanization/i }),
    ).toBeInTheDocument();
    expect(screen.getByText(/GPU fluid shader backdrop/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Share Lyric Quote Cards/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/Quick Settings tile/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/Launcher shortcuts/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/multi-select batch/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/Instant Sort/i).length).toBeGreaterThanOrEqual(1);
    expect(
      screen.getByRole("heading", { level: 3, name: /5-check OEM Health Troubleshooter/i }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: /See every part of the app in motion/i }),
    ).toBeInTheDocument();
  });
  it("shows the lyric window by default without autoplay", () => {
    render(
      <LyricsDemoProvider>
        <Home />
      </LyricsDemoProvider>,
    );
    fireEvent.click(screen.getByRole("button", { name: "Browsing" }));
    expect(screen.getByText("Follow your curiosity.")).toBeInTheDocument();
    const audio = document.querySelector("audio");
    expect(audio).toHaveAttribute("preload", "none");
    expect(audio).not.toHaveAttribute("autoplay");
    expect(screen.getByRole("region", { name: "Floating lyrics demo" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Play demo music" })).toBeInTheDocument();
  });
});
