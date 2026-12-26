import cues from "./demo-cues.json";

export type DemoThemePresetId =
  | "frosted-glass"
  | "high-contrast-cinema"
  | "minimal-neon"
  | "dynamic-app-tint"
  | "paper-light";

export type DemoBilingualMode = "off" | "translation" | "romanization";

export type DemoCueExtra = {
  readonly translation: string;
  readonly romanization: string;
};

/**
 * Companion stacked translation & Sing-Along Romanization lines (1-to-1 with
 * `demo.cues`) so visitors can preview bilingual + Romaji display live without
 * mutating the canonical downloadable `.lrc` cue contract.
 */
export const DEMO_CUE_EXTRAS: readonly DemoCueExtra[] = [
  { translation: "♪ Small Hours · イントロ", romanization: "Chiisana jikan · intoro" },
  {
    translation: "街が青い静けさに沈んでいく",
    romanization: "Machi ga aoi shizukesa ni shizunde iku",
  },
  {
    translation: "かすかな光がそっと差し込む",
    romanization: "Kasuka na hikari ga sotto sashikomu",
  },
  {
    translation: "今夜は遠回りして帰ろう",
    romanization: "Kon'ya wa tōmawari shite kaerō",
  },
  {
    translation: "この静けさを胸にしまいながら",
    romanization: "Kono shizukesa o mune ni shimainagara",
  },
  {
    translation: "ページはめくれ、音楽は残る",
    romanization: "Pēji wa mekure, ongaku wa nokoru",
  },
  {
    translation: "忙しい日々を縫う銀の糸",
    romanization: "Isogashii hibi o nuu gin no ito",
  },
  {
    translation: "ふたりの足跡がどこへ向かっても",
    romanization: "Futari no ashiato ga doko e mukatte mo",
  },
  {
    translation: "言葉はそっと寄り添い続ける",
    romanization: "Kotoba wa sotto yorisoi tsuzukeru",
  },
  {
    translation: "街が青い静けさに沈んでいく",
    romanization: "Machi ga aoi shizukesa ni shizunde iku",
  },
  {
    translation: "かすかな光がそっと差し込む",
    romanization: "Kasuka na hikari ga sotto sashikomu",
  },
  {
    translation: "今夜は遠回りして帰ろう",
    romanization: "Kon'ya wa tōmawari shite kaerō",
  },
  {
    translation: "この静けさを胸にしまいながら",
    romanization: "Kono shizukesa o mune ni shimainagara",
  },
  {
    translation: "ページはめくれ、音楽は残る",
    romanization: "Pēji wa mekure, ongaku wa nokoru",
  },
  {
    translation: "忙しい日々を縫う銀の糸",
    romanization: "Isogashii hibi o nuu gin no ito",
  },
  {
    translation: "ふたりの足跡がどこへ向かっても",
    romanization: "Futari no ashiato ga doko e mukatte mo",
  },
  {
    translation: "言葉はそっと寄り添い続ける",
    romanization: "Kotoba wa sotto yorisoi tsuzukeru",
  },
  { translation: "♪ Small Hours · アウトロ", romanization: "Chiisana jikan · autoro" },
] as const;

export type DemoThemePreset = {
  readonly id: DemoThemePresetId;
  readonly name: string;
  readonly surface: "dark" | "light";
  /** Space-separated RGB channels for `rgb(<bgRgb> / <opacity>%)`. */
  readonly bgRgb: string;
  /** Solid fallback color for prefers-reduced-transparency / prefers-contrast: more. */
  readonly solidBg: string;
  readonly textColor: string;
  readonly sweepAccent: string;
  readonly borderColor: string;
  readonly border: boolean;
  readonly blurPx: number;
  readonly opacity: number;
  readonly fontSize: number;
  readonly align: "left" | "center";
  readonly swatchBg: string;
  readonly swatchInk: string;
};

/**
 * Curated overlay theme presets synced verbatim with the 5 built-in M3E themes
 * shipped in the Android app (`kBuiltInOverlayThemePresets`). Every palette is
 * calibrated for >= 7:1 WCAG AAA contrast on both Light and Dark web pages.
 */
export const DEMO_THEME_PRESETS: readonly DemoThemePreset[] = [
  {
    id: "frosted-glass",
    name: "Frosted Glass",
    surface: "dark",
    bgRgb: "20 24 32",
    solidBg: "#141820",
    textColor: "#f5f4f0",
    sweepAccent: "#ffffff",
    borderColor: "rgba(245, 244, 240, 0.24)",
    border: true,
    blurPx: 18,
    opacity: 78,
    fontSize: 22,
    align: "center",
    swatchBg: "#141820",
    swatchInk: "#f5f4f0",
  },
  {
    id: "high-contrast-cinema",
    name: "High-Contrast Cinema",
    surface: "dark",
    bgRgb: "10 11 14",
    solidBg: "#0a0b0e",
    textColor: "#ffffff",
    sweepAccent: "#9ee9c6",
    borderColor: "rgba(255, 255, 255, 0.14)",
    border: false,
    blurPx: 10,
    opacity: 94,
    fontSize: 24,
    align: "center",
    swatchBg: "#0a0b0e",
    swatchInk: "#ffffff",
  },
  {
    id: "minimal-neon",
    name: "Minimal Neon",
    surface: "dark",
    bgRgb: "16 18 24",
    solidBg: "#101218",
    textColor: "#ffd166",
    sweepAccent: "#fff0b3",
    borderColor: "rgba(255, 209, 102, 0.28)",
    border: false,
    blurPx: 12,
    opacity: 78,
    fontSize: 24,
    align: "center",
    swatchBg: "#101218",
    swatchInk: "#ffd166",
  },
  {
    id: "dynamic-app-tint",
    name: "Dynamic App Tint",
    surface: "dark",
    bgRgb: "28 40 37",
    solidBg: "#1c2825",
    textColor: "#b8ecd0",
    sweepAccent: "#7ef0b8",
    borderColor: "rgba(184, 211, 193, 0.22)",
    border: true,
    blurPx: 8,
    opacity: 96,
    fontSize: 22,
    align: "left",
    swatchBg: "#1c2825",
    swatchInk: "#b8ecd0",
  },
  {
    id: "paper-light",
    name: "Paper Light",
    surface: "light",
    bgRgb: "250 246 238",
    solidBg: "#faf6ee",
    textColor: "#1a1c1e",
    sweepAccent: "#066447",
    borderColor: "rgba(26, 28, 30, 0.16)",
    border: true,
    blurPx: 8,
    opacity: 96,
    fontSize: 22,
    align: "left",
    swatchBg: "#faf6ee",
    swatchInk: "#1a1c1e",
  },
] as const;

export const DEFAULT_DEMO_PRESET_ID: DemoThemePresetId = "dynamic-app-tint";

export function demoThemePresetById(id: DemoThemePresetId): DemoThemePreset {
  return (
    DEMO_THEME_PRESETS.find((preset) => preset.id === id) ??
    DEMO_THEME_PRESETS.find((preset) => preset.id === DEFAULT_DEMO_PRESET_ID) ??
    DEMO_THEME_PRESETS[0]
  );
}

// Reversible editorial defaults. No preferences are persisted between visits.
export const demo = {
  title: "Small Hours",
  artist: "Floating Lyrics prototype",
  audio: "/demo/small-hours.mp3",
  duration: 68,
  theme: "dark",
  defaultPresetId: DEFAULT_DEMO_PRESET_ID,
  opacity: 96,
  fontSize: 22,
  invitation: "Try with music",
  cues,
};

export function cueAt(seconds: number) {
  return demo.cues.findLastIndex((cue) => cue.time <= seconds);
}
export function clock(seconds: number) {
  const value = Math.max(0, Math.floor(seconds));
  return `${Math.floor(value / 60)}:${String(value % 60).padStart(2, "0")}`;
}
