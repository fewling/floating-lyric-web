"use client";

import { useEffect, useRef, useState, type CSSProperties } from "react";
import { DemoIcon } from "./DemoIcon";
import {
  demo,
  DEMO_CUE_EXTRAS,
  DEMO_THEME_PRESETS,
  type DemoBilingualMode,
  type DemoThemePreset,
} from "@/content/demo";

export type QuoteLineCount = 1 | 2 | 3;

export function selectQuoteEntries(cueIndex: number, count: QuoteLineCount) {
  const firstSung = 1;
  const lastSung = Math.max(firstSung, demo.cues.length - 2);
  const clampedStart =
    cueIndex < firstSung || cueIndex > lastSung
      ? firstSung
      : Math.min(cueIndex, Math.max(firstSung, lastSung - count + 1));

  const entries: Array<{
    index: number;
    text: string;
    translation: string;
    romanization: string;
  }> = [];
  for (let i = 0; i < count; i += 1) {
    const idx = clampedStart + i;
    const cue = demo.cues[idx];
    if (!cue) break;
    const extra = DEMO_CUE_EXTRAS[idx];
    entries.push({
      index: idx,
      text: cue.text,
      translation: extra?.translation ?? "",
      romanization: extra?.romanization ?? "",
    });
  }
  return entries;
}

export function formatQuoteForClipboard(
  entries: ReturnType<typeof selectQuoteEntries>,
  bilingualMode: DemoBilingualMode,
) {
  const body = entries
    .map((entry) => {
      const parts = [entry.text];
      if (bilingualMode !== "off" && entry.translation) {
        parts.push(entry.translation);
      }
      if (bilingualMode === "romanization" && entry.romanization) {
        parts.push(entry.romanization);
      }
      return parts.join("\n");
    })
    .join("\n\n");
  return `“${body}”\n— ${demo.title} · Floating Lyrics`;
}

type QuoteCardModalProps = {
  cueIndex: number;
  activePreset: DemoThemePreset;
  bilingualMode: DemoBilingualMode;
  onSelectPreset: (preset: DemoThemePreset) => void;
  onSelectBilingual: (mode: DemoBilingualMode) => void;
  onClose: () => void;
};

export function QuoteCardModal({
  cueIndex,
  activePreset,
  bilingualMode,
  onSelectPreset,
  onSelectBilingual,
  onClose,
}: QuoteCardModalProps) {
  const dialogRef = useRef<HTMLDivElement>(null);
  const closeRef = useRef<HTMLButtonElement>(null);
  const [lineCount, setLineCount] = useState<QuoteLineCount>(2);
  const [copied, setCopied] = useState(false);

  const entries = selectQuoteEntries(cueIndex, lineCount);
  const isLight = activePreset.surface === "light";

  useEffect(() => {
    closeRef.current?.focus({ preventScroll: true });
    function handleKeyDown(e: KeyboardEvent) {
      if (e.key === "Escape") {
        e.preventDefault();
        onClose();
        return;
      }
      if (e.key !== "Tab") return;
      const root = dialogRef.current;
      if (!root) return;
      const focusable = Array.from(
        root.querySelectorAll<HTMLElement>(
          'button:not([disabled]), [href], input:not([disabled]), [tabindex]:not([tabindex="-1"])',
        ),
      );
      if (focusable.length === 0) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
    document.addEventListener("keydown", handleKeyDown);
    return () => document.removeEventListener("keydown", handleKeyDown);
  }, [onClose]);

  useEffect(() => {
    if (!copied) return;
    const timer = window.setTimeout(() => setCopied(false), 2500);
    return () => window.clearTimeout(timer);
  }, [copied]);

  async function handleCopy() {
    const formatted = formatQuoteForClipboard(entries, bilingualMode);
    try {
      if (typeof navigator !== "undefined" && navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(formatted);
      }
    } catch {
      // Clipboard write may be denied in restricted browsers; keep UI feedback graceful.
    }
    setCopied(true);
  }

  const cardStyle: CSSProperties &
    Record<"--quote-bg" | "--quote-ink" | "--quote-accent" | "--quote-border", string> = {
    "--quote-bg": activePreset.solidBg,
    "--quote-ink": activePreset.textColor,
    "--quote-accent": activePreset.sweepAccent,
    "--quote-border": activePreset.borderColor,
  };

  return (
    <div
      className="quote-modal-backdrop"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        ref={dialogRef}
        className="quote-modal-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="quote-card-dialog-title"
        aria-describedby="quote-card-dialog-desc"
      >
        <div className="quote-modal-header">
          <div>
            <p className="quote-modal-eyebrow">Share Lyric Quote Card</p>
            <h2 id="quote-card-dialog-title">Preview Quote Card</h2>
          </div>
          <button
            ref={closeRef}
            type="button"
            className="quote-modal-close"
            aria-label="Close quote card preview"
            onClick={onClose}
          >
            <DemoIcon name="close" />
          </button>
        </div>
        <p id="quote-card-dialog-desc" className="quote-modal-desc">
          Preview how Floating Lyrics styles 1–3 lyric lines across curated M3E themes on Android.
        </p>

        <article
          className={`quote-card-preview ${isLight ? "quote-card-light" : "quote-card-dark"}`}
          data-quote-preset={activePreset.id}
          data-quote-lines={lineCount}
          data-quote-bilingual={bilingualMode}
          style={cardStyle}
          aria-label={`Styled quote card preview in ${activePreset.name} theme`}
        >
          <span className="quote-card-mark" aria-hidden="true">
            “
          </span>
          <div className="quote-card-lines">
            {entries.map((entry) => (
              <div key={entry.index} className="quote-card-line-group">
                <p className="quote-card-lyric">{entry.text}</p>
                {bilingualMode !== "off" && entry.translation && (
                  <p className="quote-card-translation" lang="ja">
                    {entry.translation}
                  </p>
                )}
                {bilingualMode === "romanization" && entry.romanization && (
                  <p className="quote-card-romanization">{entry.romanization}</p>
                )}
              </div>
            ))}
          </div>
          <footer className="quote-card-footer">
            <div className="quote-card-track">
              <strong>{demo.title}</strong>
              <span>{demo.artist}</span>
            </div>
            <span className="quote-card-brand">
              <DemoIcon name="music" />
              <span>Floating Lyrics</span>
            </span>
          </footer>
        </article>

        <div className="quote-modal-controls">
          <div className="quote-control-row">
            <span className="quote-control-label">Lines</span>
            <div className="quote-segmented" role="group" aria-label="Number of lyric lines">
              {([1, 2, 3] as const).map((count) => (
                <button
                  key={count}
                  type="button"
                  className="quote-seg-btn"
                  aria-pressed={lineCount === count}
                  onClick={() => setLineCount(count)}
                >
                  {count} {count === 1 ? "line" : "lines"}
                </button>
              ))}
            </div>
          </div>

          <div className="quote-control-row">
            <span className="quote-control-label">Translation</span>
            <div className="quote-segmented" role="group" aria-label="Quote card translation">
              {(
                [
                  ["off", "Off"],
                  ["translation", "Bilingual"],
                  ["romanization", "+ Romaji"],
                ] as const
              ).map(([value, label]) => (
                <button
                  key={value}
                  type="button"
                  className="quote-seg-btn"
                  aria-pressed={bilingualMode === value}
                  onClick={() => onSelectBilingual(value)}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>

          <div className="quote-theme-section" role="group" aria-label="Quote card theme">
            <span className="quote-control-label">Theme</span>
            <div className="quote-theme-pills">
              {DEMO_THEME_PRESETS.map((preset) => (
                <button
                  key={preset.id}
                  type="button"
                  className="quote-theme-chip"
                  aria-pressed={preset.id === activePreset.id}
                  onClick={() => onSelectPreset(preset)}
                >
                  <span
                    className="demo-theme-swatch"
                    aria-hidden="true"
                    style={{
                      background: `linear-gradient(135deg, ${preset.swatchBg} 52%, ${preset.swatchInk} 52%)`,
                    }}
                  />
                  <span>{preset.name}</span>
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="quote-modal-actions">
          <button
            type="button"
            className="quote-copy-btn pressable"
            onClick={() => void handleCopy()}
          >
            <DemoIcon name={copied ? "check" : "copy"} />
            <span>{copied ? "Copied!" : "Copy quote"}</span>
          </button>
          <button type="button" className="quote-done-btn" onClick={onClose}>
            Done
          </button>
        </div>

        <p className="sr-only" role="status" aria-live="polite">
          {copied ? "Copied quote to clipboard" : ""}
        </p>
      </div>
    </div>
  );
}
