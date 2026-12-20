"""Locked Floating Lyrics visual design tokens grounded in product evidence.

Sources audited:
- floating-lyric-web/src/app/globals.css & src/components/LyricsDemo.tsx
- floating-lyric-web/public/app-icon.png
- flutter-floating-lyric (master + PRs #387, #391, #394)
"""

from __future__ import annotations

import os
from pathlib import Path

# Resolve key paths relative to this package.
SHARED_DIR = Path(__file__).resolve().parent
FILMS_DIR = SHARED_DIR.parent
REPO_ROOT = FILMS_DIR.parent

# Official Cinetic Studio v3.0.0 scripts path (can be overridden by env var).
CINETIC_SCRIPTS_DIR = Path(
    os.environ.get(
        "CINETIC_SCRIPTS_DIR",
        r"C:\Users\Felix\.orca\bots\floating-lyrics\skills\cinetic-studio\scripts",
    )
)

# Real brand mark from floating-lyric-web/public/app-icon.png.
APP_ICON_PATH = REPO_ROOT / "public" / "app-icon.png"

# Canvas spec (1080p60 progressive Rec.709).
WIDTH = 1920
HEIGHT = 1080
FPS = 60


def argb(hex_str: str, alpha: float = 1.0) -> int:
    """Convert '#RRGGBB' and alpha in [0, 1] to Skia 0xAARRGGBB integer."""
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    a = max(0, min(255, round(alpha * 255)))
    return (a << 24) | (r << 16) | (g << 8) | b


def rgb(hex_str: str) -> tuple[int, int, int]:
    """Convert '#RRGGBB' to (R, G, B) tuple."""
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# ── Palette: Light Editorial Canvas (floating-lyric-web) ─────────────────────
PAPER = "#FAFAF8"
WHITE = "#FFFFFF"
STAGE_SAGE = "#E0E9E5"
STAGE_WARM = "#E4E4DC"
STAGE_MIST = "#E7E7F0"
LINE = "#DEDEDB"
INK = "#1D1D1F"
MUTED = "#65656B"
BRAND_GREEN = "#087C59"
BRAND_GREEN_LIGHT = "#10A37F"
SELECTION_MINT = "#C4E9D9"
ICON_BLUE = "#3B82F6"
ICON_NOTE_GREEN = "#22C55E"

# ── Palette: Floating Lyrics Overlay Window (dark translucent glass) ─────────
OVERLAY_BG = "#1C2825"
OVERLAY_BG_DEEP = "#15201D"
OVERLAY_BORDER = "#FFFFFF"  # used at low alpha ~0.16
OVERLAY_ACTIVE_LYRIC = "#B9EDCE"  # signature mint luminous active line
OVERLAY_WHITE = "#F5FAF7"
OVERLAY_CONTEXT_LYRIC = "#B6C4BC"
OVERLAY_TRANSLATION = "#DDECE5"
OVERLAY_PILL_BG = "#263B35"
OVERLAY_PILL_ACCENT = "#34D399"

# ── Palette: Fullscreen Lyric Stage & Karaoke Mode (/stage) ──────────────────
STAGE_DARK_BG = "#0B1110"
STAGE_DARK_TOP = "#122622"
STAGE_DARK_GLOW_A = "#14483A"
STAGE_DARK_GLOW_B = "#183052"
STAGE_KARAOKE_UNSWEPT = "#FFFFFF"  # rendered at ~0.34 alpha
STAGE_KARAOKE_SWEPT = "#FFFFFF"    # rendered at 1.0 alpha
STAGE_KARAOKE_EDGE = "#6EE7B7"     # subtle emerald luminous sweep front
STAGE_PAST_LYRIC = "#D6E3DD"       # rendered at ~0.36 alpha
STAGE_NEXT_LYRIC = "#C8D7D0"       # rendered at ~0.26 alpha
PRO_PILL_BG = "#16352C"
PRO_PILL_TEXT = "#6EE7B7"
PRO_PILL_BORDER = "#2DD4BF"

# ── Typography (Windows system sans verified via lettering.py --specimen) ────
WIN_FONTS = Path(r"C:\Windows\Fonts")
FONT_REGULAR = str(WIN_FONTS / "segoeui.ttf")
FONT_SEMIBOLD = str(WIN_FONTS / "seguisb.ttf")
FONT_BOLD = str(WIN_FONTS / "segoeuib.ttf")
FONT_ITALIC = str(WIN_FONTS / "segoeuii.ttf")
FONT_KR_REGULAR = str(WIN_FONTS / "malgun.ttf")
FONT_KR_BOLD = str(WIN_FONTS / "malgunbd.ttf")
FONT_JP_MEDIUM = str(WIN_FONTS / "YuGothM.ttc")
FONT_JP_BOLD = str(WIN_FONTS / "YuGothB.ttc")
FONT_ZH_REGULAR = str(WIN_FONTS / "msjh.ttc")
FONT_ZH_BOLD = str(WIN_FONTS / "msjhbd.ttc")
