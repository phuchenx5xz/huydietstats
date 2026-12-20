"""Theme-adaptive inline SVG diagram generators for hard statistics problems.

All SVG helpers use `currentColor` for strokes/text and CSS custom properties
(`var(--accent-fill, ...)`) for shaded probability/rejection regions so diagrams
remain crisp in both Dark Mode (#0a0a0a) and Light Mode without hardcoded white.
Every output string is verified via `xml.etree.ElementTree.fromstring`.
"""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from typing import Any
from xml.sax.saxutils import escape


ACCENT_FILL = "var(--accent-fill, rgba(96, 165, 250, 0.28))"
ACCENT_FILL_SOFT = "var(--accent-fill, rgba(96, 165, 250, 0.18))"
ACCENT_FILL_ALT = "var(--accent-fill-alt, rgba(148, 163, 184, 0.20))"


def _verify_svg(svg: str) -> str:
    ET.fromstring(svg)
    return svg


def _fmt_num(val: float) -> str:
    s = f"{val:.3f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def svg_distribution_curve(
    crit_values: list[float],
    shade: str,
    dist_label: str = "Z",
    center_label: str = "0",
    tail_labels: list[str] | None = None,
) -> str:
    """Build a shaded continuous distribution SVG (Normal/t bell curve or chi-square)."""
    width, height = 440, 200
    x_left, x_right = 36.0, 404.0
    y_base = 152.0
    peak_height = 108.0

    is_chi2 = dist_label.lower().startswith(("chi", "χ"))
    sorted_crits = sorted(float(v) for v in crit_values)

    if is_chi2:
        max_c = max(sorted_crits) if sorted_crits else 12.0
        dom_min = 0.0
        dom_max = max(16.0, max_c * 1.45)

        def pdf_fn(x: float) -> float:
            # Representative right-skewed chi-square density (df=6) normalized to [0, 1].
            if x <= 0.0:
                return 0.0
            k_half = 3.0
            mode = 4.0
            raw = (x ** (k_half - 1.0)) * math.exp(-x / 2.0)
            peak = (mode ** (k_half - 1.0)) * math.exp(-mode / 2.0)
            return raw / peak

        center_dom = 4.0
    else:
        max_abs = max((abs(v) for v in sorted_crits), default=1.96)
        bound = max(3.5, min(4.5, max_abs + 1.1))
        dom_min, dom_max = -bound, bound

        def pdf_fn(x: float) -> float:
            return math.exp(-0.5 * x * x)

        center_dom = 0.0

    def to_px_x(x: float) -> float:
        clamped = max(dom_min, min(dom_max, x))
        return x_left + (clamped - dom_min) / (dom_max - dom_min) * (x_right - x_left)

    def to_px_y(x: float) -> float:
        return y_base - pdf_fn(x) * peak_height

    def area_polygon_path(a: float, b: float, steps: int = 48) -> str:
        lo = max(dom_min, min(dom_max, a))
        hi = max(dom_min, min(dom_max, b))
        if hi <= lo + 1e-6:
            return ""
        pts = [f"M {to_px_x(lo):.2f} {y_base:.2f}"]
        for idx in range(steps + 1):
            xv = lo + (hi - lo) * (idx / steps)
            pts.append(f"L {to_px_x(xv):.2f} {to_px_y(xv):.2f}")
        pts.append(f"L {to_px_x(hi):.2f} {y_base:.2f} Z")
        return " ".join(pts)

    shade_norm = (shade or "none").strip().lower().replace("_", "-")
    intervals: list[tuple[float, float]] = []
    if shade_norm in {"two-tailed", "both"}:
        if len(sorted_crits) >= 2:
            c_low, c_high = sorted_crits[0], sorted_crits[-1]
        elif len(sorted_crits) == 1:
            c_abs = abs(sorted_crits[0])
            c_low, c_high = (-c_abs if not is_chi2 else 0.0), c_abs
        else:
            c_low, c_high = -1.96, 1.96
        intervals = [(dom_min, c_low), (c_high, dom_max)]
    elif shade_norm in {"left", "left-tailed", "lower"} and sorted_crits:
        intervals = [(dom_min, sorted_crits[0])]
    elif shade_norm in {"right", "right-tailed", "upper"} and sorted_crits:
        intervals = [(sorted_crits[-1], dom_max)]
    elif shade_norm in {"between", "middle", "central", "ci"} and len(sorted_crits) >= 2:
        intervals = [(sorted_crits[0], sorted_crits[-1])]

    curve_steps = 96
    curve_pts: list[str] = []
    for idx in range(curve_steps + 1):
        xv = dom_min + (dom_max - dom_min) * (idx / curve_steps)
        cmd = "M" if idx == 0 else "L"
        curve_pts.append(f"{cmd} {to_px_x(xv):.2f} {to_px_y(xv):.2f}")
    curve_d = " ".join(curve_pts)

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="{escape(dist_label)} distribution diagram">',
    ]

    for lo, hi in intervals:
        poly_d = area_polygon_path(lo, hi)
        if poly_d:
            parts.append(f'<path d="{poly_d}" fill="{ACCENT_FILL}" stroke="none"/>')

    # Curve and horizontal axis
    parts.append(
        f'<path d="{curve_d}" fill="none" stroke="currentColor" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
    )
    parts.append(
        f'<line x1="{x_left - 8:.1f}" y1="{y_base:.1f}" x2="{x_right + 8:.1f}" y2="{y_base:.1f}" '
        f'stroke="currentColor" stroke-width="1.4" stroke-opacity="0.75"/>'
    )

    # Center reference tick & label
    cx = to_px_x(center_dom)
    cy = to_px_y(center_dom)
    parts.append(
        f'<line x1="{cx:.2f}" y1="{cy:.2f}" x2="{cx:.2f}" y2="{y_base:.2f}" '
        f'stroke="currentColor" stroke-width="1" stroke-opacity="0.35" stroke-dasharray="3 3"/>'
    )
    if center_label and all(abs(cv - center_dom) > 0.22 * (dom_max - dom_min) / 7.0 for cv in sorted_crits):
        parts.append(
            f'<text x="{cx:.2f}" y="{y_base + 18:.1f}" text-anchor="middle" '
            f'fill="currentColor" font-size="11" opacity="0.8">{escape(center_label)}</text>'
        )

    # Critical value vertical lines & tick labels
    for cv in sorted_crits:
        px = to_px_x(cv)
        py = to_px_y(cv)
        parts.append(
            f'<line x1="{px:.2f}" y1="{py:.2f}" x2="{px:.2f}" y2="{y_base + 4:.2f}" '
            f'stroke="currentColor" stroke-width="1.4" stroke-dasharray="4 3"/>'
        )
        parts.append(
            f'<text x="{px:.2f}" y="{y_base + 18:.1f}" text-anchor="middle" '
            f'fill="currentColor" font-size="11" font-weight="600">{escape(_fmt_num(cv))}</text>'
        )

    # Distribution axis label on far right
    parts.append(
        f'<text x="{x_right + 6:.1f}" y="{y_base + 18:.1f}" text-anchor="start" '
        f'fill="currentColor" font-size="12" font-weight="700">{escape(dist_label)}</text>'
    )

    # Optional tail / region annotations
    if tail_labels:
        for idx, lbl in enumerate(tail_labels):
            if idx < len(intervals):
                lo, hi = intervals[idx]
                mid_x = to_px_x(0.5 * (lo + hi))
                parts.append(
                    f'<text x="{mid_x:.2f}" y="26" text-anchor="middle" '
                    f'fill="currentColor" font-size="11">{escape(lbl)}</text>'
                )
            else:
                parts.append(
                    f'<text x="{0.5 * (x_left + x_right):.2f}" y="{26 + 14 * idx}" text-anchor="middle" '
                    f'fill="currentColor" font-size="11">{escape(lbl)}</text>'
                )

    parts.append("</svg>")
    return _verify_svg("".join(parts))


def _count_leaves(nodes: list[dict[str, Any]]) -> int:
    if not nodes:
        return 1
    total = 0
    for node in nodes:
        children = node.get("children") or []
        total += _count_leaves(children) if children else 1
    return max(1, total)


def _max_depth(nodes: list[dict[str, Any]]) -> int:
    if not nodes:
        return 0
    return 1 + max((_max_depth(n.get("children") or []) for n in nodes), default=0)


def svg_probability_tree(branches: list[dict[str, Any]]) -> str:
    """Build a clean multi-branch probability tree SVG (supports 1 to 3+ levels)."""
    if not branches:
        branches = [{"label": "Event", "prob": "1.0"}]

    leaf_count = _count_leaves(branches)
    depth = max(1, _max_depth(branches))
    row_h = 46.0
    pad_y = 24.0
    height = int(max(130.0, pad_y * 2 + leaf_count * row_h))
    col_w = 165.0
    root_x = 28.0
    width = int(root_x + depth * col_w + 95.0)

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="Probability tree diagram">',
    ]

    leaf_cursor = 0

    def assign_y(nodes: list[dict[str, Any]]) -> list[tuple[dict[str, Any], float, list[Any]]]:
        nonlocal leaf_cursor
        laid_out: list[tuple[dict[str, Any], float, list[Any]]] = []
        for node in nodes:
            children = node.get("children") or []
            if children:
                child_layouts = assign_y(children)
                ny = 0.5 * (child_layouts[0][1] + child_layouts[-1][1])
            else:
                child_layouts = []
                ny = pad_y + (leaf_cursor + 0.5) * row_h
                leaf_cursor += 1
            laid_out.append((node, ny, child_layouts))
        return laid_out

    def draw_children(
        layout_nodes: list[tuple[dict[str, Any], float, list[Any]]],
        level: int,
        parent_x: float,
        parent_y: float,
    ) -> None:
        node_x = root_x + level * col_w
        box_half_w = 46.0
        for node, ny, child_layouts in layout_nodes:
            edge_x1 = parent_x + (6.0 if level == 1 else box_half_w)
            edge_x2 = node_x - box_half_w
            parts.append(
                f'<line x1="{edge_x1:.1f}" y1="{parent_y:.1f}" x2="{edge_x2:.1f}" y2="{ny:.1f}" '
                f'stroke="currentColor" stroke-width="1.4" stroke-opacity="0.7"/>'
            )
            prob_str = str(node.get("prob", "")).strip()
            if prob_str:
                mx = 0.5 * (edge_x1 + edge_x2)
                my = 0.5 * (parent_y + ny) - 5.0
                parts.append(
                    f'<text x="{mx:.1f}" y="{my:.1f}" text-anchor="middle" '
                    f'fill="currentColor" font-size="10.5">{escape(prob_str)}</text>'
                )

            label_str = str(node.get("label", "")).strip()
            parts.append(
                f'<rect x="{node_x - box_half_w:.1f}" y="{ny - 13.0:.1f}" '
                f'width="{box_half_w * 2:.1f}" height="26" rx="6" '
                f'fill="{ACCENT_FILL_SOFT}" stroke="currentColor" stroke-width="1.2"/>'
            )
            parts.append(
                f'<text x="{node_x:.1f}" y="{ny + 4.0:.1f}" text-anchor="middle" '
                f'fill="currentColor" font-size="11" font-weight="600">{escape(label_str)}</text>'
            )

            joint_str = str(node.get("joint", "")).strip()
            if joint_str and not child_layouts:
                parts.append(
                    f'<text x="{node_x + box_half_w + 10.0:.1f}" y="{ny + 4.0:.1f}" '
                    f'text-anchor="start" fill="currentColor" font-size="10.5" opacity="0.9">'
                    f'{escape(joint_str)}</text>'
                )

            if child_layouts:
                draw_children(child_layouts, level + 1, node_x, ny)

    top_layouts = assign_y(branches)
    root_y = 0.5 * (top_layouts[0][1] + top_layouts[-1][1])
    parts.append(f'<circle cx="{root_x:.1f}" cy="{root_y:.1f}" r="4.5" fill="currentColor"/>')
    draw_children(top_layouts, 1, root_x, root_y)

    parts.append("</svg>")
    return _verify_svg("".join(parts))


def svg_venn_two_sets(
    label_a: str,
    label_b: str,
    val_a_only: str,
    val_inter: str,
    val_b_only: str,
    val_outside: str = "",
) -> str:
    """Build a two-set Venn diagram inside sample space box S."""
    width, height = 380, 195
    cx_a, cx_b, cy, radius = 152, 228, 102, 62

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="Venn diagram for {escape(label_a)} and {escape(label_b)}">',
        f'<rect x="14" y="12" width="{width - 28}" height="{height - 24}" rx="10" '
        f'fill="none" stroke="currentColor" stroke-width="1.3" stroke-opacity="0.55"/>',
        '<text x="26" y="30" fill="currentColor" font-size="11" font-weight="600" opacity="0.75">S</text>',
        f'<circle cx="{cx_a}" cy="{cy}" r="{radius}" fill="{ACCENT_FILL}" '
        f'stroke="currentColor" stroke-width="1.6"/>',
        f'<circle cx="{cx_b}" cy="{cy}" r="{radius}" fill="{ACCENT_FILL_ALT}" '
        f'stroke="currentColor" stroke-width="1.6"/>',
        f'<text x="{cx_a - 30}" y="{cy - radius - 8}" text-anchor="middle" '
        f'fill="currentColor" font-size="12" font-weight="700">{escape(label_a)}</text>',
        f'<text x="{cx_b + 30}" y="{cy - radius - 8}" text-anchor="middle" '
        f'fill="currentColor" font-size="12" font-weight="700">{escape(label_b)}</text>',
        f'<text x="{cx_a - 28}" y="{cy + 4}" text-anchor="middle" '
        f'fill="currentColor" font-size="12" font-weight="600">{escape(str(val_a_only))}</text>',
        f'<text x="{0.5 * (cx_a + cx_b):.1f}" y="{cy + 4}" text-anchor="middle" '
        f'fill="currentColor" font-size="12" font-weight="700">{escape(str(val_inter))}</text>',
        f'<text x="{cx_b + 28}" y="{cy + 4}" text-anchor="middle" '
        f'fill="currentColor" font-size="12" font-weight="600">{escape(str(val_b_only))}</text>',
    ]

    if str(val_outside).strip():
        parts.append(
            f'<text x="{width - 28}" y="{height - 22}" text-anchor="end" '
            f'fill="currentColor" font-size="11" opacity="0.85">{escape(str(val_outside))}</text>'
        )

    parts.append("</svg>")
    return _verify_svg("".join(parts))
