import { render } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import Home from "@/app/page";
import SetupPage, { metadata as setupMetadata } from "@/app/setup/page";
import LrcPage, { metadata as lrcMetadata } from "@/app/lrc/page";
import PrivacyPage, { metadata as privacyMetadata } from "@/app/privacy/page";
import SupportPage, { metadata as supportMetadata } from "@/app/support/page";
import { metadata as rootMetadata } from "@/app/layout";
import { home } from "./home";
import { lrcArticle, privacyArticle, setupArticle, supportArticle } from "./articles";
import { promoFilms } from "./films";
import { demo, DEMO_THEME_PRESETS } from "./demo";
import { SITE } from "./site";

const UNRELEASED_KARAOKE_CREDITS_PATTERN =
  /karaoke\s+credits|karaoke\s+studio|studio\s+audio\s+sync|studio\s+sync|starter\s+credits|credit\s+packs?|credit\s+wallet|pay-per-use|karaokeCredits\/\{uid\}|10\s*\/\s*30\s*\/\s*100|consumable\s+credit|RevenueCat|ephemeral\s+(local\s+)?audio\s+alignment/i;

const RETIRED_ONBOARDING_PATTERN =
  /3-step\s+(guided\s+)?onboarding|permission\s+rescue|try\s+live\s+preview/i;

function serializeValue(value: unknown): string {
  if (typeof value === "string") return value;
  if (Array.isArray(value)) return value.map(serializeValue).join(" ");
  if (value && typeof value === "object") {
    return Object.values(value).map(serializeValue).join(" ");
  }
  return "";
}

describe("Upcoming Android launch copy guardrails (no Karaoke Credits, zero onboarding)", () => {
  it("contains zero unreleased Karaoke Studio/Credits or retired 3-step onboarding copy across all content modules and metadata", () => {
    const sources: Record<string, string> = {
      home: serializeValue(home),
      setupArticle: serializeValue(setupArticle),
      lrcArticle: serializeValue(lrcArticle),
      privacyArticle: serializeValue(privacyArticle),
      supportArticle: serializeValue(supportArticle),
      promoFilms: serializeValue(promoFilms),
      demo: serializeValue({ demo, DEMO_THEME_PRESETS }),
      site: serializeValue(SITE),
      metadata: serializeValue([
        rootMetadata,
        setupMetadata,
        lrcMetadata,
        privacyMetadata,
        supportMetadata,
      ]),
    };

    for (const [name, text] of Object.entries(sources)) {
      expect(text, `${name} must not mention unreleased Karaoke Studio/Credits`).not.toMatch(
        UNRELEASED_KARAOKE_CREDITS_PATTERN,
      );
      expect(text, `${name} must not mention retired 3-step onboarding`).not.toMatch(
        RETIRED_ONBOARDING_PATTERN,
      );
    }
  });

  it("contains zero unreleased Karaoke Studio/Credits or retired 3-step onboarding copy across all rendered public pages", () => {
    const pages: Array<[string, () => ReturnType<typeof render>]> = [
      ["/", () => render(<Home />)],
      ["/setup/", () => render(<SetupPage />)],
      ["/lrc/", () => render(<LrcPage />)],
      ["/privacy/", () => render(<PrivacyPage />)],
      ["/support/", () => render(<SupportPage />)],
    ];

    for (const [route, renderPage] of pages) {
      const { container, unmount } = renderPage();
      const text = container.textContent ?? "";
      expect(text, `${route} must not render unreleased Karaoke Studio/Credits copy`).not.toMatch(
        UNRELEASED_KARAOKE_CREDITS_PATTERN,
      );
      expect(text, `${route} must not render retired 3-step onboarding copy`).not.toMatch(
        RETIRED_ONBOARDING_PATTERN,
      );
      unmount();
    }
  });

  it("preserves shipped .elrc word-by-word sweep, 5 curated overlay themes, Lyric Stage film wiring, and direct-to-Play 2-row permission setup", () => {
    const homeText = serializeValue(home);
    const setupText = serializeValue(setupArticle);
    const lrcText = serializeValue(lrcArticle);

    // Default .elrc word-by-word sweep
    expect(homeText).toMatch(/\.elrc/i);
    expect(homeText).toMatch(/word-by-word/i);
    expect(lrcText).toMatch(/\.elrc/i);
    expect(lrcText).toMatch(/word-by-word/i);

    // All 5 curated overlay themes
    const expectedThemes = [
      "Frosted Glass",
      "High-Contrast Cinema",
      "Minimal Neon",
      "Dynamic App Tint",
      "Paper Light",
    ];
    expect(DEMO_THEME_PRESETS.map((p) => p.name)).toEqual(expectedThemes);
    for (const theme of expectedThemes) {
      expect(homeText).toContain(theme);
      expect(setupText).toContain(theme);
    }

    // Lyric Stage & Film 04 asset wiring preserved without 404s or credit claims
    const film04 = promoFilms.find((film) => film.id === "04-lyric-stage-karaoke");
    expect(film04).toBeDefined();
    expect(film04?.videoSrc).toBe("/films/04-lyric-stage-karaoke.mp4");
    expect(film04?.posterSrc).toBe("/films/04-lyric-stage-karaoke-poster.webp");
    expect(film04?.title).toMatch(/Lyric Stage/i);
    expect(film04?.title).toMatch(/\.elrc/i);
    expect(serializeValue(film04)).toMatch(/GPU fluid shader/i);
    expect(serializeValue(film04)).toMatch(/standby clock/i);

    // Direct-to-Play zero-onboarding flow & 2-row permission sheet
    expect(homeText).toMatch(/direct-to-Play|straight to the Play tab/i);
    expect(setupText).toMatch(/straight to the Play tab/i);
    expect(setupText).toMatch(/2-row/i);
    expect(setupText).toMatch(/Display over other apps/i);
    expect(setupText).toMatch(/Notification access/i);
  });
});
