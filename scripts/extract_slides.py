"""Extract per-slide text blocks and TOC breadcrumbs from lecturer slide PDFs (L3-L6)."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import pymupdf


LIGATURE_MAP: dict[str, str] = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
    "\u00a0": " ",
}


def _clean_slide_text(text: str) -> str:
    for src, dst in LIGATURE_MAP.items():
        text = text.replace(src, dst)
    return text


def _build_toc_lookup(toc: list[list[Any]], total_slides: int) -> dict[int, list[str]]:
    """Map each 1-based slide index to its active PDF bookmark breadcrumb trail."""
    events_by_page: dict[int, list[tuple[int, str]]] = {}
    for entry in toc:
        if len(entry) >= 3:
            level, title, page_1based = int(entry[0]), str(entry[1]).strip(), int(entry[2])
            events_by_page.setdefault(page_1based, []).append((level, title))

    trail: dict[int, str] = {}
    lookup: dict[int, list[str]] = {}
    for slide_num in range(1, total_slides + 1):
        for level, title in events_by_page.get(slide_num, []):
            trail[level] = title
            for deeper in [k for k in trail if k > level]:
                del trail[deeper]
        lookup[slide_num] = [trail[k] for k in sorted(trail)]
    return lookup


def _classify_slide(title: str, toc_path: list[str]) -> str:
    combined = " | ".join([title, *toc_path]).lower()
    if any(k in combined for k in ("exercise", "practice")):
        return "exercise"
    if "example" in combined:
        return "example"
    return "content"


def extract_slide_blocks(
    pdf_path: str,
    start_slide: int = 1,
    end_slide: int | None = None,
) -> list[dict[str, Any]]:
    """Extract ordered text blocks and TOC headings for slides in [start_slide, end_slide]."""
    slides: list[dict[str, Any]] = []
    with pymupdf.open(pdf_path) as doc:
        total = len(doc)
        first = max(1, start_slide)
        last = min(total, end_slide if end_slide is not None else total)
        toc_lookup = _build_toc_lookup(doc.get_toc(), total)

        for slide_num in range(first, last + 1):
            page = doc[slide_num - 1]
            height = float(page.rect.height) if page.rect.height else 1.0
            footer_cutoff = height * 0.90
            title_cutoff = height * 0.16

            page_dict = page.get_text("dict")
            body_blocks: list[dict[str, Any]] = []
            footer_tokens: list[str] = []

            raw_blocks = [b for b in page_dict.get("blocks", []) if b.get("type") == 0]
            raw_blocks.sort(key=lambda b: (round(float(b["bbox"][1]), 1), round(float(b["bbox"][0]), 1)))

            for block in raw_blocks:
                bbox = [round(float(v), 2) for v in block.get("bbox", (0, 0, 0, 0))]
                lines_out: list[str] = []
                max_font_size = 0.0
                for line in block.get("lines", []):
                    span_texts: list[str] = []
                    for sp in line.get("spans", []):
                        max_font_size = max(max_font_size, float(sp.get("size", 0.0)))
                        span_texts.append(_clean_slide_text(sp.get("text", "")))
                    ln_str = "".join(span_texts).strip()
                    if ln_str:
                        lines_out.append(ln_str)

                if not lines_out:
                    continue
                block_text = "\n".join(lines_out)
                if bbox[1] >= footer_cutoff:
                    footer_tokens.extend(lines_out)
                else:
                    body_blocks.append(
                        {
                            "bbox": bbox,
                            "maxFontSize": round(max_font_size, 2),
                            "text": block_text,
                        }
                    )

            title = ""
            if body_blocks and body_blocks[0]["bbox"][1] <= title_cutoff:
                title = body_blocks[0]["text"].splitlines()[0].strip()

            frame_label = None
            for tok in reversed(footer_tokens):
                if re.match(r"^\d+\s*/\s*\d+$", tok):
                    frame_label = tok.replace(" ", "")
                    break

            toc_path = toc_lookup.get(slide_num, [])
            full_text = "\n\n".join(b["text"] for b in body_blocks)

            slides.append(
                {
                    "slideNumber": slide_num,
                    "frameLabel": frame_label,
                    "title": title,
                    "tocPath": toc_path,
                    "category": _classify_slide(title, toc_path),
                    "text": full_text,
                    "blocks": body_blocks,
                }
            )

    return slides


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extract slide blocks and TOC headings from lecturer PDF.")
    parser.add_argument("--pdf", type=str, required=True)
    parser.add_argument("--start-slide", type=int, default=1)
    parser.add_argument("--end-slide", type=int, default=None)
    parser.add_argument("--out", type=str, default=None)
    args = parser.parse_args(argv)

    pdf_path = Path(args.pdf)
    slides = extract_slide_blocks(str(pdf_path), args.start_slide, args.end_slide)
    out_path = (
        Path(args.out)
        if args.out
        else Path("scripts") / "_raw" / f"slides_{pdf_path.stem}.json"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)

    counts = {
        "exercise": sum(1 for s in slides if s["category"] == "exercise"),
        "example": sum(1 for s in slides if s["category"] == "example"),
        "content": sum(1 for s in slides if s["category"] == "content"),
    }
    payload = {
        "pdf": str(pdf_path),
        "slideCount": len(slides),
        "categoryCounts": counts,
        "slides": slides,
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Extracted {pdf_path.name}: {len(slides)} slides "
        f"(exercise={counts['exercise']}, example={counts['example']}) -> {out_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
