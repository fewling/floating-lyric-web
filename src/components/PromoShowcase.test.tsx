import { fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { PromoShowcase } from "./PromoShowcase";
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
      screen.getByRole("heading", { level: 3, name: /Lyric Stage & Word-by-Word Karaoke/i }),
    ).toBeInTheDocument();
    const switchedVideo = document.querySelector("video") as HTMLVideoElement;
    expect(switchedVideo).toHaveAttribute("poster", "/films/04-lyric-stage-karaoke-poster.webp");

    fireEvent.click(
      screen.getByRole("button", { name: /Play Lyric Stage & Word-by-Word Karaoke/i }),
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
});
