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

  it("switches live between all 5 curated overlay themes and restores Dynamic App Tint on Reset defaults", () => {
    render(
      <LyricsDemoProvider>
        <div id="experience">
          <div className="product-stage" />
        </div>
      </LyricsDemoProvider>,
    );

    const demoRegion = screen.getByRole("region", { name: "Floating lyrics demo" });
    expect(demoRegion).toHaveAttribute("data-theme-preset", "dynamic-app-tint");
    expect(demoRegion).toHaveClass("demo-dark");

    fireEvent.click(screen.getByRole("button", { name: "Lyrics settings" }));
    const themeGroup = screen.getByRole("group", { name: "Curated overlay themes" });
    expect(themeGroup).toBeInTheDocument();

    const dynamicBtn = screen.getByRole("button", { name: "Dynamic App Tint" });
    const paperBtn = screen.getByRole("button", { name: "Paper Light" });
    const cinemaBtn = screen.getByRole("button", { name: "High-Contrast Cinema" });
    const neonBtn = screen.getByRole("button", { name: "Minimal Neon" });
    const frostedBtn = screen.getByRole("button", { name: "Frosted Glass" });
    const resetButton = screen.getByRole("button", { name: "Reset defaults" });
    const opacitySlider = screen.getByRole("slider", { name: /Background opacity/i });
    const sizeSlider = screen.getByRole("slider", { name: /Lyric size/i });

    expect(dynamicBtn).toHaveAttribute("aria-pressed", "true");
    expect(resetButton).toBeDisabled();

    // Paper Light switches to light surface and enables Reset defaults
    fireEvent.click(paperBtn);
    expect(paperBtn).toHaveAttribute("aria-pressed", "true");
    expect(dynamicBtn).toHaveAttribute("aria-pressed", "false");
    expect(demoRegion).toHaveAttribute("data-theme-preset", "paper-light");
    expect(demoRegion).toHaveClass("demo-light");
    expect(resetButton).toBeEnabled();

    // High-Contrast Cinema updates dark borderless surface, opacity 94%, size 24px
    fireEvent.click(cinemaBtn);
    expect(demoRegion).toHaveAttribute("data-theme-preset", "high-contrast-cinema");
    expect(demoRegion).toHaveAttribute("data-border", "off");
    expect(demoRegion).toHaveClass("demo-dark");
    expect(opacitySlider).toHaveValue("94");
    expect(sizeSlider).toHaveValue("24");

    // Minimal Neon & Frosted Glass apply calibrated opacity/alignment
    fireEvent.click(neonBtn);
    expect(demoRegion).toHaveAttribute("data-theme-preset", "minimal-neon");
    expect(demoRegion).toHaveAttribute("data-align", "center");
    expect(opacitySlider).toHaveValue("78");

    fireEvent.click(frostedBtn);
    expect(demoRegion).toHaveAttribute("data-theme-preset", "frosted-glass");
    expect(demoRegion).toHaveAttribute("data-border", "on");

    // Reset defaults restores Dynamic App Tint and default sliders
    fireEvent.click(resetButton);
    expect(demoRegion).toHaveAttribute("data-theme-preset", "dynamic-app-tint");
    expect(demoRegion).toHaveClass("demo-dark");
    expect(dynamicBtn).toHaveAttribute("aria-pressed", "true");
    expect(opacitySlider).toHaveValue("96");
    expect(sizeSlider).toHaveValue("22");
    expect(resetButton).toBeDisabled();
  });

  it("toggles live .elrc Karaoke Sweep and Bilingual / + Romaji display and restores defaults on Reset", () => {
    const { container } = render(
      <LyricsDemoProvider>
        <div id="experience">
          <div className="product-stage" />
        </div>
      </LyricsDemoProvider>,
    );

    const demoRegion = screen.getByRole("region", { name: "Floating lyrics demo" });
    expect(demoRegion).toHaveAttribute("data-karaoke-sweep", "on");
    expect(demoRegion).toHaveAttribute("data-bilingual", "off");
    expect(container.querySelectorAll(".demo-word").length).toBeGreaterThan(1);
    expect(container.querySelector(".demo-translation-line")).not.toBeInTheDocument();
    expect(container.querySelector(".demo-romanization-line")).not.toBeInTheDocument();

    // Open Settings and toggle Karaoke Sweep off + Bilingual + Romaji on
    fireEvent.click(screen.getByRole("button", { name: "Lyrics settings" }));
    const sweepToggle = screen.getByRole("button", { name: /Karaoke sweep on/i });
    const bilingualBtn = screen.getByRole("button", { name: "Bilingual" });
    const romajiBtn = screen.getByRole("button", { name: "+ Romaji" });
    const resetButton = screen.getByRole("button", { name: "Reset defaults" });

    expect(sweepToggle).toHaveAttribute("aria-pressed", "true");
    fireEvent.click(sweepToggle);
    expect(demoRegion).toHaveAttribute("data-karaoke-sweep", "off");
    expect(resetButton).toBeEnabled();

    fireEvent.click(bilingualBtn);
    expect(demoRegion).toHaveAttribute("data-bilingual", "translation");
    fireEvent.click(screen.getByRole("button", { name: "Done" }));
    expect(container.querySelectorAll(".demo-word")).toHaveLength(0);
    expect(container.querySelector(".demo-translation-line")).toBeInTheDocument();
    expect(container.querySelector(".demo-romanization-line")).not.toBeInTheDocument();

    // Switch to + Romaji and confirm both stacked translation & romanization render
    fireEvent.click(screen.getByRole("button", { name: "Lyrics settings" }));
    fireEvent.click(screen.getByRole("button", { name: "+ Romaji" }));
    expect(demoRegion).toHaveAttribute("data-bilingual", "romanization");
    fireEvent.click(screen.getByRole("button", { name: "Done" }));
    expect(container.querySelector(".demo-translation-line")).toBeInTheDocument();
    expect(container.querySelector(".demo-romanization-line")).toBeInTheDocument();

    // Reset defaults restores Karaoke Sweep ON and Bilingual OFF
    fireEvent.click(screen.getByRole("button", { name: "Lyrics settings" }));
    expect(romajiBtn).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Reset defaults" }));
    expect(demoRegion).toHaveAttribute("data-karaoke-sweep", "on");
    expect(demoRegion).toHaveAttribute("data-bilingual", "off");
    expect(screen.getByRole("button", { name: "Reset defaults" })).toBeDisabled();
  });
});
