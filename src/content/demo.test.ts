import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import {
  cueAt,
  demo,
  DEMO_CUE_EXTRAS,
  DEMO_THEME_PRESETS,
  DEFAULT_DEMO_PRESET_ID,
  demoThemePresetById,
} from "./demo";

describe("bundled recording and lyrics", () => {
  it("switches only at recorded cue boundaries, including backwards seeks", () => {
    expect(cueAt(0)).toBe(0);
    for (const [index, cue] of demo.cues.entries()) {
      expect(cueAt(cue.time)).toBe(index);
      if (index > 0) expect(cueAt(cue.time - 0.001)).toBe(index - 1);
    }
    expect(cueAt(63)).toBe(16);
    expect(cueAt(3)).toBe(1);
  });
  it("ships exactly the same timestamps and text in its downloadable LRC", () => {
    const lrc = readFileSync("public/demo/small-hours.lrc", "utf8");
    const parsed = [...lrc.matchAll(/\[(\d+):(\d+)\.(\d+)\](.+)/g)].map((match) => ({
      time: Number(match[1]) * 60 + Number(match[2]) + Number(match[3]) / 1000,
      text: match[4],
    }));
    expect(parsed).toEqual(demo.cues);
    expect(readFileSync("public/demo/small-hours.mp3").byteLength).toBeGreaterThan(100000);
  });
  it("exports all 5 curated overlay themes matching shipped Android presets", () => {
    expect(DEMO_THEME_PRESETS.map((preset) => preset.name)).toEqual([
      "Frosted Glass",
      "High-Contrast Cinema",
      "Minimal Neon",
      "Dynamic App Tint",
      "Paper Light",
    ]);
    const fallback = demoThemePresetById(DEFAULT_DEMO_PRESET_ID);
    expect(fallback.id).toBe("dynamic-app-tint");
    expect(fallback.opacity).toBe(demo.opacity);
    expect(fallback.fontSize).toBe(demo.fontSize);
    for (const preset of DEMO_THEME_PRESETS) {
      expect(preset.opacity).toBeGreaterThanOrEqual(30);
      expect(preset.opacity).toBeLessThanOrEqual(100);
      expect(preset.fontSize).toBeGreaterThanOrEqual(16);
      expect(preset.fontSize).toBeLessThanOrEqual(32);
    }
  });
  it("provides 1-to-1 bilingual translation and Sing-Along Romanization companion lines for every cue", () => {
    expect(DEMO_CUE_EXTRAS).toHaveLength(demo.cues.length);
    for (const extra of DEMO_CUE_EXTRAS) {
      expect(extra.translation.trim().length).toBeGreaterThan(0);
      expect(extra.romanization.trim().length).toBeGreaterThan(0);
    }
  });
});
