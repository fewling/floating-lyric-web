"""Shaped typography helpers powered by Cinetic Studio lettering.py, HarfBuzz, and Skia."""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import skia as sk

from . import tokens

if str(tokens.CINETIC_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(tokens.CINETIC_SCRIPTS_DIR))

import lettering as lt  # noqa: E402
import stage as st  # noqa: E402


@lru_cache(maxsize=512)
def _shaped(font_path: str, text: str, tracking: float = 0.0, tnum: bool = False):
    features = {"tnum": True} if tnum else None
    return lt.shape(font_path, text, tracking=tracking, features=features)


@lru_cache(maxsize=1024)
def _placed_origin(
    font_path: str,
    text: str,
    size_q: int,
    tracking_q: int,
    tnum: bool,
    align_q: int,
    center_y: bool,
):
    """Cache shaped + placed vector Path at origin (0, 0) so per-frame draw is a pure translate."""
    line = _shaped(font_path, text, tracking_q / 10000.0, tnum)
    placed = line.place(size_q / 10.0, 0.0, 0.0, align=align_q / 100.0, center_ink=center_y)
    return line.width(size_q / 10.0), placed


@lru_cache(maxsize=64)
def _headline_parts(font_path: str, clause_a: str, clause_b: str, size_q: int, y_q: int):
    """Cache shaped headline paths for fast per-frame rendering."""
    full = f"{clause_a}  {clause_b}" if clause_b else clause_a
    full_line = _shaped(font_path, full, -0.025, False)
    full_placed = full_line.place(size_q / 10.0, tokens.WIDTH / 2.0, y_q / 10.0, align=0.5, center_ink=True)
    seg_a = full_placed.select(clause_a)
    seg_b = full_placed.select(clause_b) if clause_b else None
    return seg_a.path, (seg_b.path if seg_b is not None else None)


@lru_cache(maxsize=64)
def _karaoke_line_cache(font_path: str, words_tuple: tuple[str, ...], size_q: int):
    """Cache full line path and per-word paths/ink bounds at origin (x=0, y=0)."""
    full_text = " ".join(words_tuple)
    line = _shaped(font_path, full_text, -0.022, False)
    placed = line.place(size_q / 10.0, 0.0, 0.0, align=0.5, center_ink=False)
    segs = []
    occ_counts: dict[str, int] = {}
    for word in words_tuple:
        occ = occ_counts.get(word, 0)
        occ_counts[word] = occ + 1
        seg = placed.select(word, occurrence=occ)
        segs.append((seg.path, seg.ink))
    return placed.path, placed.ink, tuple(segs)


def measure_text(
    text: str,
    size: float,
    font_path: str = tokens.FONT_REGULAR,
    *,
    tracking: float = 0.0,
    tnum: bool = False,
) -> tuple[float, tuple[float, float, float, float]]:
    """Return (advance_width, ink_bounds_at_origin) for a single-line run."""
    if not text:
        return 0.0, (0.0, 0.0, 0.0, 0.0)
    adv, placed = _placed_origin(font_path, text, round(size * 10), round(tracking * 10000), tnum, 0, False)
    return adv, placed.ink


def draw_text(
    canvas: sk.Canvas,
    text: str,
    x: float,
    y: float,
    size: float,
    color: int,
    font_path: str = tokens.FONT_REGULAR,
    *,
    align: float = 0.0,
    tracking: float = 0.0,
    tnum: bool = False,
    center_y: bool = False,
    blur_sigma: float = 0.0,
) -> tuple[float, float, float, float]:
    """Draw sharp vector outlines via cached HarfBuzz + Skia path."""
    if not text:
        return (x, y, x, y)
    _, placed = _placed_origin(
        font_path,
        text,
        round(size * 10),
        round(tracking * 10000),
        tnum,
        round(align * 100),
        center_y,
    )
    paint = sk.Paint(AntiAlias=True, Color=color)
    if blur_sigma > 0.15:
        paint.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, blur_sigma))
    canvas.save()
    canvas.translate(x, y)
    canvas.drawPath(placed.path, paint)
    canvas.restore()
    l, t, r, b = placed.ink
    return (l + x, t + y, r + x, b + y)


def draw_two_tone_headline(
    canvas: sk.Canvas,
    part_a: str,
    part_b: str,
    cx: float,
    cy: float,
    size: float,
    color_a: int,
    color_b: int,
    font_path: str = tokens.FONT_BOLD,
    *,
    tracking: float = -0.036,
    blur_sigma: float = 0.0,
) -> None:
    """Draw a centered two-color single-line headline with BOTH spans locked to the exact
    same typographic baseline (zero vertical jitter from differing ascenders/descenders)."""
    full = f"{part_a} {part_b}"
    full_adv, (_, ink_t, _, ink_b) = measure_text(full, size, font_path, tracking=tracking)
    pre_adv, _ = measure_text(f"{part_a} ", size, font_path, tracking=tracking)
    lx = cx - full_adv / 2.0
    baseline_y = cy - (ink_t + ink_b) * 0.5
    draw_text(
        canvas, part_a, lx, baseline_y, size, color_a, font_path,
        align=0.0, tracking=tracking, center_y=False, blur_sigma=blur_sigma,
    )
    draw_text(
        canvas, part_b, lx + pre_adv, baseline_y, size, color_b, font_path,
        align=0.0, tracking=tracking, center_y=False, blur_sigma=blur_sigma,
    )


def draw_editorial_headline(
    canvas: sk.Canvas,
    clause_a: str,
    clause_b: str,
    t: float,
    t_in: float,
    t_out: float,
    *,
    y_center: float = 112.0,
    size: float = 64.0,
    color_a: int | None = None,
    color_b: int | None = None,
    clause_b_delay: float = 0.22,
    font_path: str = tokens.FONT_SEMIBOLD,
    dark_ground: bool = False,
) -> None:
    """Render an optically centered single-line two-clause editorial headline."""
    if t < t_in - 0.02 or t > t_out + 0.02:
        return

    if color_a is None:
        color_a = tokens.argb(tokens.WHITE if dark_ground else tokens.INK, 1.0)
    if color_b is None:
        color_b = tokens.argb("#9BD8BE" if dark_ground else tokens.MUTED, 1.0)

    path_a, path_b = _headline_parts(font_path, clause_a, clause_b, round(size * 10), round(y_center * 10))

    exit_p = st.travel(t, t_out - 0.20, t_out) if t > t_out - 0.20 else 0.0
    exit_alpha = 1.0 - exit_p
    exit_dy = -10.0 * exit_p

    p_a = st.arrive(t, t_in, t_in + 0.26)
    alpha_a = p_a * exit_alpha
    dy_a = 14.0 * (1.0 - p_a) + exit_dy
    blur_a = 2.6 * (1.0 - p_a)

    if alpha_a > 0.01:
        ca = _mul_alpha(color_a, alpha_a)
        paint = sk.Paint(AntiAlias=True, Color=ca)
        if blur_a > 0.25:
            paint.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, blur_a))
        canvas.save()
        canvas.translate(0.0, dy_a)
        canvas.drawPath(path_a, paint)
        canvas.restore()

    if path_b is not None:
        t_b = t_in + clause_b_delay
        p_b = st.arrive(t, t_b, t_b + 0.26)
        alpha_b = p_b * exit_alpha
        dy_b = 14.0 * (1.0 - p_b) + exit_dy
        blur_b = 2.6 * (1.0 - p_b)
        if alpha_b > 0.01:
            cb = _mul_alpha(color_b, alpha_b)
            paint = sk.Paint(AntiAlias=True, Color=cb)
            if blur_b > 0.25:
                paint.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, blur_b))
            canvas.save()
            canvas.translate(0.0, dy_b)
            canvas.drawPath(path_b, paint)
            canvas.restore()


def draw_karaoke_line(
    canvas: sk.Canvas,
    words: list[tuple[str, float, float]],
    stage_t: float,
    x_center: float,
    y_baseline: float,
    size: float,
    *,
    font_path: str = tokens.FONT_BOLD,
    unswept_alpha: float = 0.30,
    line_alpha: float = 1.0,
    word_scale_lift: float = 0.05,
    flat_line_mode: bool = False,
) -> tuple[float, float, float, float]:
    """Render a Pro Karaoke Mode line with smooth 60fps word-level left-to-right sweep
    and subtle 1.05x active-word optical scale lift (or flat whole-line mode for A/B contrast)."""
    # Quantize size to 0.5px so scaling into center stays silky while hitting cache
    size_q = round(size * 2) * 5
    words_tuple = tuple(w for w, _, _ in words)
    full_path, full_ink, segs = _karaoke_line_cache(font_path, words_tuple, size_q)

    canvas.save()
    canvas.translate(x_center, y_baseline)

    if flat_line_mode:
        # Flat, static whole-line highlight (used in Beat 5A before Word-by-word Karaoke snaps in)
        flat_paint = sk.Paint(
            AntiAlias=True,
            Color=tokens.argb("#DCE5E1", 0.78 * line_alpha),
        )
        canvas.drawPath(full_path, flat_paint)
        canvas.restore()
        l_ink, t_ink, r_ink, b_ink = full_ink
        return (l_ink + x_center, t_ink + y_baseline, r_ink + x_center, b_ink + y_baseline)

    base_paint = sk.Paint(
        AntiAlias=True,
        Color=tokens.argb(tokens.STAGE_KARAOKE_UNSWEPT, unswept_alpha * line_alpha),
    )
    swept_paint = sk.Paint(
        AntiAlias=True,
        Color=tokens.argb(tokens.STAGE_KARAOKE_SWEPT, line_alpha),
    )
    glow_paint = sk.Paint(
        AntiAlias=True,
        Color=tokens.argb(tokens.STAGE_KARAOKE_EDGE, 0.56 * line_alpha),
    )
    glow_paint.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 8.0))

    # Draw per-word so an actively sung word lifts smoothly by 1.05x around its optical center
    # without leaving a double-ghost underneath!
    for (_, w_start, w_end), (seg_path, (wl, wt, wr, wb)) in zip(words, segs):
        if stage_t <= w_start:
            canvas.drawPath(seg_path, base_paint)
            continue

        clip_top = wt - 28.0
        clip_bot = wb + 28.0
        if stage_t >= w_end:
            p = 1.0
        else:
            p = max(0.0, min(1.0, (stage_t - w_start) / max(1e-4, w_end - w_start)))

        bell = (4.0 * p * (1.0 - p)) if 0.0 < p < 1.0 else 0.0
        active_bump = -3.8 * bell
        w_sc = 1.0 + word_scale_lift * bell
        wcx = (wl + wr) * 0.5
        wcy = (wt + wb) * 0.5
        sweep_x = wl - 2.0 + (wr - wl + 6.0) * p

        canvas.save()
        if w_sc != 1.0 or active_bump != 0.0:
            canvas.translate(wcx, wcy + active_bump)
            canvas.scale(w_sc, w_sc)
            canvas.translate(-wcx, -wcy)

        # Draw unswept remainder of the active word
        if p < 1.0:
            canvas.drawPath(seg_path, base_paint)

        # Draw luminous swept portion clipped cleanly to the moving frontier
        canvas.save()
        canvas.clipRect(sk.Rect.MakeLTRB(wl - 18.0, clip_top, sweep_x, clip_bot))
        if 0.04 < p < 0.98:
            canvas.save()
            canvas.clipRect(sk.Rect.MakeLTRB(sweep_x - 38.0, clip_top, sweep_x + 4.0, clip_bot))
            canvas.drawPath(seg_path, glow_paint)
            canvas.restore()
        canvas.drawPath(seg_path, swept_paint)
        canvas.restore()

        canvas.restore()

    canvas.restore()
    l_ink, t_ink, r_ink, b_ink = full_ink
    return (l_ink + x_center, t_ink + y_baseline, r_ink + x_center, b_ink + y_baseline)


def _mul_alpha(color: int, factor: float) -> int:
    a = (color >> 24) & 0xFF
    na = max(0, min(255, round(a * factor)))
    return (na << 24) | (color & 0x00FFFFFF)
