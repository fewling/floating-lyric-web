// Deterministic Playwright visual, layout, CLS, media, and accessibility regression suite.
// Runs against the exported static production site (`out/`).
// Usage: pnpm build && pnpm test:e2e
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { chromium } from "playwright";

const ROUTES = ["/", "/setup/", "/lrc/", "/privacy/", "/support/"];
const VIEWPORTS = [
  { name: "desktop", width: 1440, height: 900, isMobile: false, hasTouch: false },
  { name: "tablet", width: 768, height: 1024, isMobile: false, hasTouch: true },
  { name: "mobile", width: 375, height: 812, isMobile: true, hasTouch: true },
];
const COLOR_SCHEMES = ["light", "dark"];
const MAX_CLS = 0.01;

function resolveChromiumExecutable() {
  if (process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH) {
    return process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH;
  }
  const defaultPath = chromium.executablePath();
  if (defaultPath && fs.existsSync(defaultPath)) {
    return defaultPath;
  }
  // Fallback for local dev machines with an existing ms-playwright Chromium revision.
  const localAppData = process.env.LOCALAPPDATA;
  if (localAppData) {
    const msPw = path.join(localAppData, "ms-playwright");
    if (fs.existsSync(msPw)) {
      const dirs = fs
        .readdirSync(msPw)
        .filter((entry) => entry.startsWith("chromium-"))
        .sort()
        .reverse();
      for (const dir of dirs) {
        for (const rel of ["chrome-win64/chrome.exe", "chrome-win/chrome.exe"]) {
          const candidate = path.join(msPw, dir, rel);
          if (fs.existsSync(candidate)) return candidate;
        }
      }
    }
  }
  return undefined;
}

async function startPreviewServer() {
  if (process.env.BASE_URL) {
    return { baseUrl: process.env.BASE_URL, stop: async () => {} };
  }
  const outIndex = path.resolve("out", "index.html");
  assert.ok(
    fs.existsSync(outIndex),
    "Static export missing at out/index.html — run `pnpm build` first.",
  );

  const port = Number(process.env.PORT || 4397);
  const child = spawn(process.execPath, ["scripts/preview-export.mjs"], {
    env: { ...process.env, PORT: String(port) },
    stdio: ["ignore", "pipe", "pipe"],
  });

  const baseUrl = `http://127.0.0.1:${port}`;
  const ready = new Promise((resolve, reject) => {
    const timeout = setTimeout(() => {
      reject(new Error(`Preview server did not start within 10s on port ${port}`));
    }, 10000);
    child.stdout.on("data", (chunk) => {
      if (String(chunk).includes("Preview:")) {
        clearTimeout(timeout);
        resolve(undefined);
      }
    });
    child.on("exit", (code) => {
      clearTimeout(timeout);
      reject(new Error(`Preview server exited early with code ${code}`));
    });
  });

  await ready;
  return {
    baseUrl,
    stop: async () => {
      if (!child.killed) {
        child.kill("SIGTERM");
      }
    },
  };
}

async function collectAuditMetrics(page) {
  return page.evaluate(() => {
    function parseRgb(str) {
      const match = str.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
      if (!match) return null;
      return {
        r: Number(match[1]),
        g: Number(match[2]),
        b: Number(match[3]),
        a: match[4] !== undefined ? Number(match[4]) : 1,
      };
    }
    function luminance({ r, g, b }) {
      const [R, G, B] = [r, g, b].map((channel) => {
        const v = channel / 255;
        return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
      });
      return 0.2126 * R + 0.7152 * G + 0.0722 * B;
    }
    function blend(fg, bg) {
      const alpha = fg.a;
      return {
        r: Math.round(fg.r * alpha + bg.r * (1 - alpha)),
        g: Math.round(fg.g * alpha + bg.g * (1 - alpha)),
        b: Math.round(fg.b * alpha + bg.b * (1 - alpha)),
        a: 1,
      };
    }
    function effectiveBg(el) {
      const chain = [];
      let current = el;
      while (current && current.nodeType === 1) {
        const bg = parseRgb(getComputedStyle(current).backgroundColor);
        if (bg && bg.a > 0) chain.push(bg);
        current = current.parentElement;
      }
      let result = { r: 255, g: 255, b: 255, a: 1 };
      for (let i = chain.length - 1; i >= 0; i -= 1) {
        result = blend(chain[i], result);
      }
      return result;
    }

    const lowContrast = [];
    const seen = new Set();
    for (const el of document.querySelectorAll(
      "p, a, button, span, h1, h2, h3, li, summary, label",
    )) {
      if (el.classList.contains("sr-only") || el.closest(".sr-only")) continue;
      const rect = el.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0) continue;
      const text = Array.from(el.childNodes)
        .filter((node) => node.nodeType === 3)
        .map((node) => node.textContent?.trim() ?? "")
        .join(" ")
        .trim();
      if (text.length < 2) continue;
      const style = getComputedStyle(el);
      if (style.visibility === "hidden" || parseFloat(style.opacity) === 0) continue;
      const fgRaw = parseRgb(style.color);
      if (!fgRaw) continue;
      const bg = effectiveBg(el);
      const fg = fgRaw.a < 1 ? blend(fgRaw, bg) : fgRaw;
      const l1 = Math.max(luminance(fg), luminance(bg));
      const l2 = Math.min(luminance(fg), luminance(bg));
      const ratio = (l1 + 0.05) / (l2 + 0.05);
      const fontSize = parseFloat(style.fontSize);
      const fontWeight = parseFloat(style.fontWeight) || 400;
      const isLarge = fontSize >= 24 || (fontSize >= 18.66 && fontWeight >= 700);
      const minRequired = isLarge ? 3.0 : 4.5;
      if (ratio < minRequired) {
        const key = `${el.tagName}.${el.className}:${style.color}`;
        if (!seen.has(key)) {
          seen.add(key);
          lowContrast.push({
            selector: `${el.tagName.toLowerCase()}.${String(el.className).trim()}`,
            text: text.slice(0, 32),
            ratio: Number(ratio.toFixed(2)),
            minRequired,
            fg: style.color,
            bg: `rgb(${bg.r}, ${bg.g}, ${bg.b})`,
          });
        }
      }
    }

    const demo = document.querySelector(".live-lyrics");
    const demoRect = demo ? demo.getBoundingClientRect() : null;
    const tabs = document.querySelector(".scene-controls");
    const tabsRect = tabs ? tabs.getBoundingClientRect() : null;
    const tabOverlapPx =
      demoRect && tabsRect
        ? Math.max(
            0,
            Math.min(demoRect.right, tabsRect.right) - Math.max(demoRect.left, tabsRect.left),
          ) *
          Math.max(
            0,
            Math.min(demoRect.bottom, tabsRect.bottom) - Math.max(demoRect.top, tabsRect.top),
          )
        : 0;

    const ids = Array.from(document.querySelectorAll("[id]")).map((el) => el.id);
    const internalLinks = Array.from(document.querySelectorAll("a[href]"))
      .map((a) => a.getAttribute("href"))
      .filter((href) => Boolean(href && (href.startsWith("/") || href.startsWith("#"))));

    const imagesWithoutAltAttr = Array.from(document.querySelectorAll("img"))
      .filter((img) => !img.hasAttribute("alt"))
      .map((img) => img.getAttribute("src"));

    const unlabeledNavs = Array.from(document.querySelectorAll("nav")).filter(
      (nav) => !nav.getAttribute("aria-label") && !nav.getAttribute("aria-labelledby"),
    ).length;

    const hasJsonLd = Boolean(document.querySelector('script[type="application/ld+json"]'));

    return {
      overflowX: document.documentElement.scrollWidth - window.innerWidth,
      cls: Number((window.__cls || 0).toFixed(4)),
      bodyBg: getComputedStyle(document.body).backgroundColor,
      h1Count: document.querySelectorAll("h1").length,
      hasHeader: Boolean(document.querySelector("header")),
      hasMain: Boolean(document.querySelector("main#main")),
      hasFooter: Boolean(document.querySelector("footer")),
      hasJsonLd,
      unlabeledNavs,
      imagesWithoutAltAttr,
      demoPositioned: demo?.getAttribute("data-positioned") === "true",
      demoIsBubble: demo?.classList.contains("demo-bubble") ?? false,
      tabOverlapPx: Math.round(tabOverlapPx),
      ids,
      internalLinks,
      lowContrast,
    };
  });
}

const server = await startPreviewServer();
const executablePath = resolveChromiumExecutable();
const browser = await chromium.launch({
  headless: true,
  ...(executablePath ? { executablePath } : {}),
});

try {
  // 1. Collect all anchors per route first
  const anchorsByRoute = new Map();
  {
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await ctx.newPage();
    for (const route of ROUTES) {
      await page.goto(server.baseUrl + route, { waitUntil: "networkidle" });
      const ids = await page.evaluate(() =>
        Array.from(document.querySelectorAll("[id]")).map((el) => el.id),
      );
      anchorsByRoute.set(route, new Set(ids));
    }
    await ctx.close();
  }

  // 2. Matrix check: 5 routes x 3 viewports x 2 color schemes
  let passedChecks = 0;
  for (const colorScheme of COLOR_SCHEMES) {
    for (const vp of VIEWPORTS) {
      const ctx = await browser.newContext({
        viewport: { width: vp.width, height: vp.height },
        isMobile: vp.isMobile,
        hasTouch: vp.hasTouch,
        colorScheme,
      });
      const page = await ctx.newPage();
      const pageErrors = [];
      page.on("pageerror", (error) => pageErrors.push(error.message));

      await page.addInitScript(() => {
        window.__cls = 0;
        try {
          new PerformanceObserver((list) => {
            for (const entry of list.getEntries()) {
              if (!entry.hadRecentInput) window.__cls += entry.value;
            }
          }).observe({ type: "layout-shift", buffered: true });
        } catch {
          // Ignore unsupported browser environments.
        }
      });

      for (const route of ROUTES) {
        pageErrors.length = 0;
        await page.goto(server.baseUrl + route, { waitUntil: "networkidle" });
        await page.waitForTimeout(250);
        const metrics = await collectAuditMetrics(page);
        const label = `${colorScheme} ${vp.name} (${vp.width}x${vp.height}) ${route}`;

        assert.deepEqual(pageErrors, [], `[${label}] Unexpected pageerror(s)`);
        assert.ok(
          metrics.overflowX <= 0,
          `[${label}] Horizontal overflow detected: ${metrics.overflowX}px`,
        );
        assert.ok(
          metrics.cls <= MAX_CLS,
          `[${label}] CLS exceeded threshold (${MAX_CLS}): ${metrics.cls}`,
        );
        assert.equal(
          metrics.h1Count,
          1,
          `[${label}] Expected exactly 1 <h1>, got ${metrics.h1Count}`,
        );
        assert.ok(
          metrics.hasHeader && metrics.hasMain && metrics.hasFooter,
          `[${label}] Missing landmark`,
        );
        assert.ok(metrics.hasJsonLd, `[${label}] Missing JSON-LD structured data`);
        assert.equal(metrics.unlabeledNavs, 0, `[${label}] Unlabeled <nav> landmark found`);
        assert.deepEqual(
          metrics.imagesWithoutAltAttr,
          [],
          `[${label}] Images missing alt attribute`,
        );
        assert.deepEqual(
          metrics.lowContrast,
          [],
          `[${label}] WCAG AA contrast violation(s): ${JSON.stringify(metrics.lowContrast)}`,
        );

        if (colorScheme === "dark") {
          assert.equal(
            metrics.bodyBg,
            "rgb(13, 20, 18)",
            `[${label}] Dark mode canvas expected rgb(13, 20, 18), got ${metrics.bodyBg}`,
          );
        } else {
          assert.equal(
            metrics.bodyBg,
            "rgb(250, 250, 248)",
            `[${label}] Light mode canvas expected rgb(250, 250, 248), got ${metrics.bodyBg}`,
          );
        }

        // Verify Floating Lyrics Demo positioning & non-occlusion invariants
        assert.ok(metrics.demoPositioned, `[${label}] Floating lyrics demo was not positioned`);
        if (route === "/") {
          assert.equal(metrics.demoIsBubble, false, `[${label}] Home demo should start expanded`);
          assert.equal(
            metrics.tabOverlapPx,
            0,
            `[${label}] Floating demo overlaps Reading/Browsing/Listening tabs (${metrics.tabOverlapPx}px²)`,
          );
        } else {
          assert.equal(
            metrics.demoIsBubble,
            true,
            `[${label}] Secondary route should start with demo minimized to bubble`,
          );
        }

        // Verify all internal hash anchors resolve
        for (const href of metrics.internalLinks) {
          if (href.startsWith("#")) {
            const id = href.slice(1);
            if (id) {
              assert.ok(
                anchorsByRoute.get(route)?.has(id),
                `[${label}] Broken same-page anchor ${href}`,
              );
            }
          } else if (href.includes("#")) {
            const [targetPath, id] = href.split("#");
            const normalized = targetPath.endsWith("/") ? targetPath : `${targetPath}/`;
            assert.ok(
              anchorsByRoute.get(normalized)?.has(id),
              `[${label}] Broken cross-page anchor ${href}`,
            );
          }
        }

        passedChecks += 1;
      }

      await ctx.close();
    }
  }

  // 3. Interactive Cinetic Studio 6-Film Showcase + Demo Minimize + Reduced Motion checks
  {
    const ctx = await browser.newContext({
      viewport: { width: 1440, height: 900 },
      reducedMotion: "reduce",
    });
    const page = await ctx.newPage();
    await page.goto(server.baseUrl + "/", { waitUntil: "networkidle" });
    await page.locator("#films").scrollIntoViewIfNeeded();
    await page.waitForTimeout(300);

    // Reduced-motion notice visible before play
    await page.getByText(/Reduced motion is on/i).waitFor({ state: "visible" });

    // Verify all 6 posters loaded at 16:9 (1280x720) & video is lazy + playsInline + paused
    const filmState = await page.evaluate(() => {
      const video = document.querySelector(".promo-video");
      const thumbs = Array.from(document.querySelectorAll(".promo-reel-thumb img"));
      return {
        preload: video?.getAttribute("preload"),
        playsInline: video?.playsInline ?? false,
        autoplay: video?.hasAttribute("autoplay") ?? false,
        paused: video?.paused ?? false,
        posterCount: thumbs.length,
        allPostersLoaded: thumbs.every(
          (img) => img.complete && img.naturalWidth === 1280 && img.naturalHeight === 720,
        ),
      };
    });
    assert.equal(filmState.preload, "none", "Promo video must use preload='none'");
    assert.equal(filmState.playsInline, true, "Promo video must set playsInline");
    assert.equal(filmState.autoplay, false, "Promo video must not autoplay");
    assert.equal(filmState.paused, true, "Promo video must start paused");
    assert.equal(filmState.posterCount, 6, "Expected all 6 Cinetic Studio film posters");
    assert.equal(
      filmState.allPostersLoaded,
      true,
      "All 6 film posters must load cleanly at 1280x720",
    );

    // Switching all 6 films never autoplays
    const cards = page.locator(".promo-reel-card");
    for (let i = 0; i < 6; i += 1) {
      await cards.nth(i).click();
      const paused = await page.evaluate(() => document.querySelector(".promo-video")?.paused);
      assert.equal(paused, true, `Switching to film ${i + 1} must not autoplay`);
    }

    // Pressing Play on a film automatically minimizes the floating lyrics demo to bubble
    await page.locator(".promo-play-button").click();
    await page.getByRole("button", { name: "Restore lyrics window" }).waitFor({ state: "visible" });

    // Restoring and opening Settings verifies the 5-preset Curated Overlay Theme switcher
    await page.getByRole("button", { name: "Restore lyrics window" }).click();
    await page.getByRole("button", { name: "Lyrics settings" }).click();
    await page.getByRole("group", { name: "Curated overlay themes" }).waitFor({ state: "visible" });
    const presetCheck = await page.evaluate(() => {
      const panel = document.querySelector("#demo-settings");
      const chips = Array.from(document.querySelectorAll(".demo-theme-chip"));
      return {
        names: chips.map((el) => el.textContent?.trim()),
        panelOverflowX: panel ? panel.scrollWidth - panel.clientWidth : 0,
      };
    });
    assert.deepEqual(
      presetCheck.names,
      ["Frosted Glass", "High-Contrast Cinema", "Minimal Neon", "Dynamic App Tint", "Paper Light"],
      "Settings panel must render all 5 curated overlay themes",
    );
    assert.ok(
      presetCheck.panelOverflowX <= 0,
      `Settings panel horizontal overflow with theme bar: ${presetCheck.panelOverflowX}px`,
    );

    await page.getByRole("button", { name: "Paper Light" }).click();
    const afterPaper = await page.evaluate(() => {
      const demo = document.querySelector(".live-lyrics");
      return {
        preset: demo?.getAttribute("data-theme-preset"),
        isLight: demo?.classList.contains("demo-light") ?? false,
      };
    });
    assert.equal(
      afterPaper.preset,
      "paper-light",
      "Paper Light preset must update data-theme-preset",
    );
    assert.equal(afterPaper.isLight, true, "Paper Light preset must switch demo to .demo-light");

    await page.getByRole("button", { name: "Minimal Neon" }).click();
    const afterNeon = await page.evaluate(() =>
      document.querySelector(".live-lyrics")?.getAttribute("data-theme-preset"),
    );
    assert.equal(afterNeon, "minimal-neon", "Minimal Neon preset must update data-theme-preset");

    // Wave 10: Verify Karaoke Sweep + Bilingual / + Romaji live toggles & #demo-settings slider focus rings
    const sweepBtn = page.getByRole("button", { name: /Karaoke sweep on/i });
    await sweepBtn.click();
    assert.equal(
      await page.evaluate(() =>
        document.querySelector(".live-lyrics")?.getAttribute("data-karaoke-sweep"),
      ),
      "off",
      "Karaoke sweep toggle must switch data-karaoke-sweep to off",
    );
    await page.getByRole("button", { name: /Karaoke sweep off/i }).click();
    await page.getByRole("button", { name: "+ Romaji" }).click();
    assert.equal(
      await page.evaluate(() =>
        document.querySelector(".live-lyrics")?.getAttribute("data-bilingual"),
      ),
      "romanization",
      "+ Romaji button must switch data-bilingual to romanization",
    );

    // Tab through range sliders inside #demo-settings and verify visible >=2px focus ring
    const sliderIds = ["demo-opacity", "demo-font-size", "demo-timing"];
    for (const id of sliderIds) {
      await page.locator(`#${id}`).focus();
      await page.keyboard.press("ArrowRight");
      const ring = await page.evaluate((sliderId) => {
        const el = document.getElementById(sliderId);
        const s = el ? getComputedStyle(el) : null;
        return s ? { style: s.outlineStyle, width: parseFloat(s.outlineWidth) } : null;
      }, id);
      assert.ok(
        ring && ring.style !== "none" && ring.width >= 2,
        `Slider #${id} must render a visible >=2px focus ring, got ${JSON.stringify(ring)}`,
      );
    }

    await page.getByRole("button", { name: "Done" }).click();
    const bilingualRendered = await page.evaluate(() => ({
      words: document.querySelectorAll(".demo-word").length,
      hasTranslation: Boolean(document.querySelector(".demo-translation-line")),
      hasRomanization: Boolean(document.querySelector(".demo-romanization-line")),
    }));
    assert.ok(bilingualRendered.words > 1, "Karaoke sweep must render per-word .demo-word spans");
    assert.equal(
      bilingualRendered.hasTranslation,
      true,
      "+ Romaji mode must render .demo-translation-line",
    );
    assert.equal(
      bilingualRendered.hasRomanization,
      true,
      "+ Romaji mode must render .demo-romanization-line",
    );

    await page.getByRole("button", { name: "Lyrics settings" }).click();
    await page.getByRole("button", { name: "Reset defaults" }).click();
    const afterReset = await page.evaluate(() => {
      const demo = document.querySelector(".live-lyrics");
      return {
        preset: demo?.getAttribute("data-theme-preset"),
        isDark: demo?.classList.contains("demo-dark") ?? false,
        sweep: demo?.getAttribute("data-karaoke-sweep"),
        bilingual: demo?.getAttribute("data-bilingual"),
      };
    });
    assert.equal(
      afterReset.preset,
      "dynamic-app-tint",
      "Reset defaults must restore dynamic-app-tint preset",
    );
    assert.equal(afterReset.isDark, true, "Reset defaults must restore .demo-dark");
    assert.equal(afterReset.sweep, "on", "Reset defaults must restore karaoke sweep on");
    assert.equal(afterReset.bilingual, "off", "Reset defaults must restore bilingual off");

    // Wave 11: Verify Interactive Quote Card Modal (lines, + Romaji, theme sync, Copy quote, Escape)
    await page.getByRole("button", { name: "Preview quote card" }).click();
    const quoteDialog = page.getByRole("dialog", { name: "Preview Quote Card" });
    await quoteDialog.waitFor({ state: "visible" });
    await quoteDialog.getByRole("button", { name: "3 lines" }).click();
    await quoteDialog.getByRole("button", { name: "+ Romaji" }).click();
    await quoteDialog.getByRole("button", { name: "Paper Light" }).click();
    const quoteCheck = await page.evaluate(() => {
      const dialog = document.querySelector(".quote-modal-dialog");
      const preview = document.querySelector(".quote-card-preview");
      return {
        dialogOverflowX: dialog ? dialog.scrollWidth - dialog.clientWidth : 0,
        preset: preview?.getAttribute("data-quote-preset"),
        lyrics: document.querySelectorAll(".quote-card-lyric").length,
        translations: document.querySelectorAll(".quote-card-translation").length,
        romanizations: document.querySelectorAll(".quote-card-romanization").length,
      };
    });
    assert.ok(
      quoteCheck.dialogOverflowX <= 0,
      `Quote Card modal horizontal overflow: ${quoteCheck.dialogOverflowX}px`,
    );
    assert.equal(
      quoteCheck.preset,
      "paper-light",
      "Quote Card theme chip must sync to paper-light",
    );
    assert.equal(quoteCheck.lyrics, 3, "Quote Card must render 3 lyric lines");
    assert.equal(quoteCheck.translations, 3, "Quote Card must render 3 translation lines");
    assert.equal(quoteCheck.romanizations, 3, "Quote Card must render 3 romanization lines");
    await quoteDialog.getByRole("button", { name: "Copy quote" }).click();
    await quoteDialog.getByRole("button", { name: "Copied!" }).waitFor({ state: "visible" });
    await page.keyboard.press("Escape");
    await quoteDialog.waitFor({ state: "hidden" });

    // Settings panel remains open underneath — reset defaults, close Settings, and minimize to docked bubble
    await page.getByRole("button", { name: "Reset defaults" }).click();
    await page.getByRole("button", { name: "Done" }).click();
    await page.getByRole("button", { name: "Minimize lyrics window to bubble" }).click();
    await page.getByRole("button", { name: "Restore lyrics window" }).waitFor({ state: "visible" });
    const bubbleDock = await page.evaluate(() => {
      const rect = document.querySelector(".live-lyrics")?.getBoundingClientRect();
      return rect
        ? {
            rightGap: Math.round(window.innerWidth - rect.right),
            bottomGap: Math.round(window.innerHeight - rect.bottom),
          }
        : null;
    });
    assert.ok(
      bubbleDock && bubbleDock.rightGap <= 24 && bubbleDock.bottomGap <= 24,
      `Minimized bubble should dock near bottom-right corner, got ${JSON.stringify(bubbleDock)}`,
    );

    await ctx.close();
  }

  // 4. Wave 5 edge-case guards: 320x568 tiny mobile, 200% enlarged text, and Dark High Contrast
  {
    const ctx = await browser.newContext({
      viewport: { width: 320, height: 568 },
      isMobile: true,
      hasTouch: true,
      colorScheme: "dark",
    });
    const page = await ctx.newPage();
    await page.goto(server.baseUrl + "/", { waitUntil: "networkidle" });
    await page.waitForTimeout(250);
    const tiny = await page.evaluate(() => {
      const demo = document.querySelector(".live-lyrics");
      const icon = document.querySelector("header .app-icon");
      return {
        overflowX: document.documentElement.scrollWidth - window.innerWidth,
        isBubble: demo?.classList.contains("demo-bubble") ?? false,
        headerIconLoaded: Boolean(icon && icon.complete && icon.naturalWidth > 0),
      };
    });
    assert.ok(tiny.overflowX <= 0, `320x568 horizontal overflow: ${tiny.overflowX}px`);
    assert.equal(
      tiny.isBubble,
      true,
      "320x568 short mobile must auto-minimize demo to clear hero CTAs",
    );
    assert.equal(tiny.headerIconLoaded, true, "Header AppIcon must load eagerly on first paint");
    await ctx.close();
  }

  {
    const ctx = await browser.newContext({
      viewport: { width: 375, height: 812 },
      isMobile: true,
      hasTouch: true,
    });
    const page = await ctx.newPage();
    await page.addInitScript(() => {
      document.addEventListener("DOMContentLoaded", () => {
        document.documentElement.style.fontSize = "32px";
      });
    });
    await page.goto(server.baseUrl + "/", { waitUntil: "networkidle" });
    await page.waitForTimeout(250);
    const zoomed = await page.evaluate(() => ({
      overflowX: document.documentElement.scrollWidth - window.innerWidth,
      isBubble: document.querySelector(".live-lyrics")?.classList.contains("demo-bubble") ?? false,
    }));
    assert.ok(zoomed.overflowX <= 0, `200% zoom mobile overflow: ${zoomed.overflowX}px`);
    assert.equal(
      zoomed.isBubble,
      true,
      "200% zoom mobile must auto-minimize demo to clear hero CTAs",
    );
    await ctx.close();
  }

  {
    const ctx = await browser.newContext({
      viewport: { width: 1440, height: 900 },
      colorScheme: "dark",
    });
    const page = await ctx.newPage();
    await page.emulateMedia({ colorScheme: "dark", contrast: "more" });
    await page.goto(server.baseUrl + "/", { waitUntil: "networkidle" });
    await page.waitForTimeout(200);
    const hc = await page.evaluate(() => {
      const header = getComputedStyle(document.querySelector(".site-header"));
      const controls = getComputedStyle(document.querySelector(".scene-controls"));
      return {
        headerBg: header.backgroundColor,
        headerBlur: header.backdropFilter,
        controlsBg: controls.backgroundColor,
        controlsBlur: controls.backdropFilter,
      };
    });
    assert.ok(
      !hc.headerBg.startsWith("rgba("),
      `Dark high-contrast header must be opaque, got ${hc.headerBg}`,
    );
    assert.equal(hc.headerBlur, "none", "Dark high-contrast header must disable backdrop blur");
    assert.ok(
      !hc.controlsBg.startsWith("rgba("),
      `Dark high-contrast scene controls must be opaque, got ${hc.controlsBg}`,
    );
    assert.equal(
      hc.controlsBlur,
      "none",
      "Dark high-contrast scene controls must disable backdrop blur",
    );
    await ctx.close();
  }

  // 5. Branded M3E 404 page check (Light & Dark)
  for (const colorScheme of COLOR_SCHEMES) {
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, colorScheme });
    const page = await ctx.newPage();
    await page.goto(server.baseUrl + "/404.html", { waitUntil: "networkidle" });
    await page.waitForTimeout(200);
    const notFound = await page.evaluate(() => ({
      h1: document.querySelector("h1")?.textContent?.trim(),
      overflowX: document.documentElement.scrollWidth - window.innerWidth,
      hasHomeLink: Boolean(document.querySelector(".not-found-primary")),
    }));
    assert.match(
      notFound.h1 ?? "",
      /isn’t here/i,
      `Expected branded M3E 404 heading in ${colorScheme}`,
    );
    assert.ok(
      notFound.overflowX <= 0,
      `404 horizontal overflow in ${colorScheme}: ${notFound.overflowX}px`,
    );
    assert.equal(
      notFound.hasHomeLink,
      true,
      `404 missing primary Back to overview link in ${colorScheme}`,
    );
    await ctx.close();
  }

  // 6. Print stylesheet check from Dark Mode (always crisp white paper + chrome hidden)
  {
    const ctx = await browser.newContext({
      viewport: { width: 1440, height: 900 },
      colorScheme: "dark",
    });
    const page = await ctx.newPage();
    await page.goto(server.baseUrl + "/privacy/", { waitUntil: "networkidle" });
    await page.emulateMedia({ media: "print", colorScheme: "dark" });
    await page.waitForTimeout(150);
    const printState = await page.evaluate(() => ({
      bodyBg: getComputedStyle(document.body).backgroundColor,
      bodyColor: getComputedStyle(document.body).color,
      headerDisplay: getComputedStyle(document.querySelector(".site-header")).display,
      tocDisplay: getComputedStyle(document.querySelector(".article-toc")).display,
    }));
    assert.equal(
      printState.bodyBg,
      "rgb(255, 255, 255)",
      `Print mode must force white paper even from Dark Mode, got ${printState.bodyBg}`,
    );
    assert.equal(printState.headerDisplay, "none", "Print mode must hide .site-header");
    assert.equal(printState.tocDisplay, "none", "Print mode must hide .article-toc");
    await ctx.close();
  }

  // 7. Wave 10: 1280x800 laptop edge width + Keyboard Tab focus-ring visibility audit
  for (const colorScheme of COLOR_SCHEMES) {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, colorScheme });
    const page = await ctx.newPage();
    await page.goto(server.baseUrl + "/", { waitUntil: "networkidle" });
    await page.waitForTimeout(200);
    const laptop = await page.evaluate(() => ({
      overflowX: document.documentElement.scrollWidth - window.innerWidth,
      h1Count: document.querySelectorAll("h1").length,
    }));
    assert.ok(laptop.overflowX <= 0, `1280x800 (${colorScheme}) overflow: ${laptop.overflowX}px`);
    assert.equal(laptop.h1Count, 1, `1280x800 (${colorScheme}) must have exactly 1 h1`);

    // Tab through top header & hero actions verifying every focused control shows a >=2px focus ring
    for (let step = 0; step < 10; step += 1) {
      await page.keyboard.press("Tab");
      const focused = await page.evaluate(() => {
        const el = document.activeElement;
        if (!el || el === document.body) return null;
        const s = getComputedStyle(el);
        return {
          tag: el.tagName.toLowerCase(),
          outlineStyle: s.outlineStyle,
          outlineWidth: parseFloat(s.outlineWidth),
        };
      });
      assert.ok(
        focused && focused.outlineStyle !== "none" && focused.outlineWidth >= 2,
        `1280x800 (${colorScheme}) Tab step ${step + 1} missing >=2px focus ring: ${JSON.stringify(focused)}`,
      );
    }
    await ctx.close();
  }

  // 8. Wave 11: Production Craft & Technical Hygiene (0 console/page/HTTP-4xx errors, robots, sitemap, OG/Twitter, internal links, LCP/video dims)
  {
    const robotsRes = await fetch(server.baseUrl + "/robots.txt");
    assert.equal(robotsRes.status, 200, "/robots.txt must return HTTP 200");
    assert.match(
      await robotsRes.text(),
      /Sitemap:\s+https:\/\/floating-lyrics\.web\.app\/sitemap\.xml/,
    );

    const sitemapRes = await fetch(server.baseUrl + "/sitemap.xml");
    assert.equal(sitemapRes.status, 200, "/sitemap.xml must return HTTP 200");
    assert.match(
      sitemapRes.headers.get("content-type") ?? "",
      /xml/i,
      "/sitemap.xml must serve XML Content-Type",
    );
    const sitemapXml = await sitemapRes.text();
    for (const route of ROUTES) {
      assert.ok(
        sitemapXml.includes(`https://floating-lyrics.web.app${route}`),
        `/sitemap.xml missing route ${route}`,
      );
    }

    const ogRes = await fetch(server.baseUrl + "/og.png");
    assert.equal(ogRes.status, 200, "/og.png must return HTTP 200");
    assert.match(ogRes.headers.get("content-type") ?? "", /image\/png/i);

    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await ctx.newPage();
    const consoleErrors = [];
    const pageErrors = [];
    const failedResponses = [];
    page.on("console", (msg) => {
      if (msg.type() === "error") consoleErrors.push(msg.text());
    });
    page.on("pageerror", (err) => pageErrors.push(String(err)));
    page.on("response", (res) => {
      if (res.status() >= 400) failedResponses.push(`${res.status()} ${res.url()}`);
    });

    const internalPaths = new Set();
    for (const route of ROUTES) {
      await page.goto(server.baseUrl + route, { waitUntil: "networkidle" });
      const hygiene = await page.evaluate(() => {
        const q = (sel) =>
          document.querySelector(sel)?.getAttribute("content") ||
          document.querySelector(sel)?.getAttribute("href") ||
          "";
        const headerImg = document.querySelector("header img.app-icon");
        const video = document.querySelector("video.promo-video");
        return {
          canonical: q('link[rel="canonical"]'),
          ogImage: q('meta[property="og:image"]'),
          twitterCard: q('meta[name="twitter:card"]'),
          skipHref: document.querySelector(".skip-link")?.getAttribute("href"),
          hasMain: Boolean(document.getElementById("main")),
          headerFetchPriority: headerImg?.getAttribute("fetchpriority"),
          videoWidth: video?.getAttribute("width"),
          videoHeight: video?.getAttribute("height"),
          links: Array.from(document.querySelectorAll("a[href]"))
            .map((a) => a.getAttribute("href"))
            .filter((h) => h && h.startsWith("/")),
          metaDescription: q('meta[name="description"]'),
          bodyText: document.body.innerText,
        };
      });
      const bannedLaunchPattern =
        /karaoke\s+credits|karaoke\s+studio|studio\s+audio\s+sync|starter\s+credits|credit\s+packs?|pay-per-use|3-step\s+(guided\s+)?onboarding/i;
      assert.equal(
        bannedLaunchPattern.test(hygiene.metaDescription),
        false,
        `[${route}] meta description contains unreleased/retired launch copy: ${hygiene.metaDescription}`,
      );
      assert.equal(
        bannedLaunchPattern.test(hygiene.bodyText),
        false,
        `[${route}] rendered page contains unreleased/retired launch copy`,
      );
      assert.equal(
        hygiene.canonical,
        `https://floating-lyrics.web.app${route}`,
        `[${route}] canonical mismatch`,
      );
      assert.equal(
        hygiene.ogImage,
        "https://floating-lyrics.web.app/og.png",
        `[${route}] og:image mismatch`,
      );
      assert.equal(hygiene.twitterCard, "summary_large_image", `[${route}] twitter:card mismatch`);
      assert.equal(hygiene.skipHref, "#main", `[${route}] skip link must point to #main`);
      assert.equal(hygiene.hasMain, true, `[${route}] missing #main landmark`);
      assert.equal(
        hygiene.headerFetchPriority,
        "high",
        `[${route}] eager header AppIcon must set fetchPriority="high"`,
      );
      if (route === "/") {
        assert.equal(hygiene.videoWidth, "1280", "Promo video must set intrinsic width=1280");
        assert.equal(hygiene.videoHeight, "720", "Promo video must set intrinsic height=720");
      }
      for (const href of hygiene.links) internalPaths.add(href.split("#")[0]);
    }
    for (const target of internalPaths) {
      const res = await fetch(server.baseUrl + target);
      assert.equal(res.status, 200, `Broken internal link ${target}: HTTP ${res.status}`);
    }
    assert.deepEqual(
      failedResponses,
      [],
      `Unexpected HTTP >=400 responses: ${failedResponses.join(", ")}`,
    );
    assert.deepEqual(consoleErrors, [], `Unexpected console errors: ${consoleErrors.join(", ")}`);
    assert.deepEqual(pageErrors, [], `Unexpected page errors: ${pageErrors.join(", ")}`);
    await ctx.close();
  }

  console.log(
    `PASS: Playwright regression suite verified ${passedChecks} route/viewport/theme checks + 6-film showcase + Wave 9/10/11 theme/karaoke/bilingual/quote-card controls + 0 console/404 errors + SEO/links/focus-rings + reduced-motion + 320px/1280px/200%/Dark-HC/404/print edge cases.`,
  );
} finally {
  await browser.close();
  await server.stop();
}
