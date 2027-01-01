import { fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { PromoShowcase } from "./PromoShowcase";
import { LyricsDemoProvider } from "./LyricsDemo";
import { promoFilms } from "@/content/films";

afterEach(() => {
  vi.restoreAllMocks();
});

describe("PromoShowcase", () => {
  it("renders all 6 films with lazy preload='none', playsInline, poster, and no autoplay", () => {
    render(<PromoShowcase />);
    const video = document.querySelector("video") as HTMLVideoElement;
    expect(video).toBeInTheDocument();
    expect(video).toHaveAttribute("preload", "none");
    expect(video).toHaveAttribute("poster", promoFilms[0].posterSrc);
    expect(video.playsInline).toBe(true);
    expect(video).not.toHaveAttribute("autoplay");

    const reel = screen.getByRole("group", { name: "Choose a product film" });
    for (const film of promoFilms) {
      expect(
        within(reel).getByRole("button", { name: new RegExp(film.shortTitle, "i") }),
      ).toBeInTheDocument();
    }
  });

  it("switches films cleanly without autoplaying and plays only on explicit user click", () => {
    const playSpy = vi.spyOn(HTMLMediaElement.prototype, "play").mockResolvedValue(undefined);
    const pauseSpy = vi.spyOn(HTMLMediaElement.prototype, "pause").mockImplementation(() => {});
    vi.spyOn(HTMLMediaElement.prototype, "load").mockImplementation(() => {});

    render(<PromoShowcase />);
    fireEvent.click(screen.getByRole("button", { name: /Lyric Stage/i }));

    expect(pauseSpy).toHaveBeenCalled();
    expect(playSpy).not.toHaveBeenCalled();
    expect(
      screen.getByRole("heading", { level: 3, name: /Lyric Stage & \.elrc Word-by-Word Sweep/i }),
    ).toBeInTheDocument();
    const switchedVideo = document.querySelector("video") as HTMLVideoElement;
    expect(switchedVideo).toHaveAttribute("poster", "/films/04-lyric-stage-karaoke-poster.webp");

    fireEvent.click(
      screen.getByRole("button", { name: /Play Lyric Stage & \.elrc Word-by-Word Sweep/i }),
    );
    expect(playSpy).toHaveBeenCalledTimes(1);
    expect(switchedVideo).toHaveAttribute("controls");
  });

  it("respects prefers-reduced-motion: reduce by showing the static poster notice", () => {
    const originalMatchMedia = window.matchMedia;
    vi.stubGlobal(
      "matchMedia",
      vi.fn().mockImplementation((query: string) => ({
        matches: query === "(prefers-reduced-motion: reduce)",
        media: query,
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
      })),
    );

    render(<PromoShowcase />);
    expect(
      screen.getByText(/Reduced motion is on — showing static poster until you press Play/i),
    ).toBeInTheDocument();

    vi.stubGlobal("matchMedia", originalMatchMedia);
  });

  it("supports Prev/Next stepping, keyboard arrow navigation, ended replay/next overlay, and minimizes the floating demo on play", () => {
    vi.spyOn(HTMLMediaElement.prototype, "play").mockResolvedValue(undefined);
    vi.spyOn(HTMLMediaElement.prototype, "pause").mockImplementation(() => {});
    vi.spyOn(HTMLMediaElement.prototype, "load").mockImplementation(() => {});

    render(
      <LyricsDemoProvider>
        <PromoShowcase />
      </LyricsDemoProvider>,
    );

    // Step forward with Next button
    fireEvent.click(screen.getByRole("button", { name: /Next film: Overlay & Sync/i }));
    expect(
      screen.getByRole("heading", { level: 3, name: /Floating Overlay & Instant Sync/i }),
    ).toBeInTheDocument();

    // Navigate with ArrowRight on the reel
    const activeReelButton = screen.getByRole("button", { name: /Overlay & Sync/i });
    fireEvent.keyDown(activeReelButton, { key: "ArrowRight" });
    expect(
      screen.getByRole("heading", { level: 3, name: /Built-in AI Translation/i }),
    ).toBeInTheDocument();

    // Playing a film minimizes the floating lyrics demo so it cannot cover the video
    fireEvent.click(screen.getByRole("button", { name: /Play Built-in AI Translation/i }));
    expect(screen.getByRole("button", { name: /Restore lyrics window/i })).toBeInTheDocument();

    // Ending the video presents Replay + Next film controls
    const video = document.querySelector("video") as HTMLVideoElement;
    fireEvent.ended(video);
    expect(
      screen.getByRole("button", { name: /Replay Built-in AI Translation/i }),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Next: 04 Lyric Stage/i })).toBeInTheDocument();
  });

  it("recovers cleanly after a video load error by reloading and replaying on Retry film", () => {
    const playSpy = vi.spyOn(HTMLMediaElement.prototype, "play").mockResolvedValue(undefined);
    const loadSpy = vi.spyOn(HTMLMediaElement.prototype, "load").mockImplementation(() => {});

    render(<PromoShowcase />);

    // Start playback so video is engaged and src is set
    fireEvent.click(screen.getByRole("button", { name: /Play Floating Lyrics — Launch Film/i }));
    const video = document.querySelector("video") as HTMLVideoElement;
    loadSpy.mockClear();
    playSpy.mockClear();

    // Simulate media failure -> alert overlay with Retry film button
    fireEvent.error(video);
    expect(screen.getByRole("alert")).toHaveTextContent(/couldn’t load right now/i);

    // Clicking Retry film reloads the media element even though src matches, then replays
    fireEvent.click(screen.getByRole("button", { name: /Retry film/i }));
    expect(loadSpy).toHaveBeenCalledTimes(1);
    expect(playSpy).toHaveBeenCalledTimes(1);
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });
});
