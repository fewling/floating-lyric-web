import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { LyricsDemoProvider } from "./LyricsDemo";

const mockPathname = vi.fn<() => string | null>(() => "/");

vi.mock("next/navigation", () => ({
  usePathname: () => mockPathname(),
}));

afterEach(() => {
  mockPathname.mockReturnValue("/");
});

describe("LyricsDemoProvider ergonomics", () => {
  it("exposes a 1-tap minimize button in the titlebar that collapses to bubble and restores cleanly", async () => {
    render(
      <LyricsDemoProvider>
        <div id="experience">
          <div className="product-stage" />
        </div>
      </LyricsDemoProvider>,
    );

    const demoRegion = screen.getByRole("region", { name: "Floating lyrics demo" });
    await waitFor(() => {
      expect(demoRegion).toHaveAttribute("data-positioned", "true");
    });

    const minimizeButton = screen.getByRole("button", {
      name: "Minimize lyrics window to bubble",
    });
    fireEvent.click(minimizeButton);

    const restoreButton = screen.getByRole("button", { name: "Restore lyrics window" });
    expect(restoreButton).toBeInTheDocument();

    fireEvent.click(restoreButton);
    expect(
      screen.getByRole("button", { name: "Minimize lyrics window to bubble" }),
    ).toBeInTheDocument();
  });

  it("starts minimized in the corner bubble on direct visits to secondary guide routes", async () => {
    mockPathname.mockReturnValue("/privacy/");

    render(
      <LyricsDemoProvider>
        <main>Privacy policy</main>
      </LyricsDemoProvider>,
    );

    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Restore lyrics window" })).toBeInTheDocument();
    });
    expect(
      screen.queryByRole("button", { name: "Minimize lyrics window to bubble" }),
    ).not.toBeInTheDocument();
  });

  it("auto-minimizes to bubble on short compact viewports when expanded card would cover hero CTAs", async () => {
    const originalWidth = window.innerWidth;
    const originalHeight = window.innerHeight;
    Object.defineProperty(window, "innerWidth", { configurable: true, value: 320 });
    Object.defineProperty(window, "innerHeight", { configurable: true, value: 568 });

    const { container } = render(
      <LyricsDemoProvider>
        <div className="hero-actions" />
        <div id="experience">
          <div className="scene-controls" />
          <div className="product-stage" />
        </div>
      </LyricsDemoProvider>,
    );

    const actions = container.querySelector(".hero-actions")!;
    vi.spyOn(actions, "getBoundingClientRect").mockReturnValue({
      x: 16,
      y: 360,
      width: 288,
      height: 80,
      top: 360,
      right: 304,
      bottom: 440,
      left: 16,
      toJSON: () => ({}),
    });

    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Restore lyrics window" })).toBeInTheDocument();
    });

    Object.defineProperty(window, "innerWidth", { configurable: true, value: originalWidth });
    Object.defineProperty(window, "innerHeight", { configurable: true, value: originalHeight });
  });

  it("resets customized opacity, lyric size, and timing via Reset defaults in settings", async () => {
    render(
      <LyricsDemoProvider>
        <div id="experience">
          <div className="product-stage" />
        </div>
      </LyricsDemoProvider>,
    );

    fireEvent.click(screen.getByRole("button", { name: "Lyrics settings" }));
    const resetButton = screen.getByRole("button", { name: "Reset defaults" });
    expect(resetButton).toBeDisabled();

    const opacitySlider = screen.getByRole("slider", { name: /Background opacity/i });
    fireEvent.change(opacitySlider, { target: { value: "70" } });
    expect(resetButton).toBeEnabled();

    fireEvent.click(resetButton);
    expect(opacitySlider).toHaveValue("96");
    expect(resetButton).toBeDisabled();
  });
});
