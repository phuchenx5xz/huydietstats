"""Extract Doane Chapter Exercises (Ch. 5-9) and Appendix G odd answers.

Decodes Doane's custom MathematicalPiLTStd-* font spans at the PyMuPDF span
level so symbols like '=', '-', '/', '<=', '>=' never leak as '5', '2', 'y',
'#', or '$', detects '*' hard-problem markers (both inline and left-margin),
and wraps prose US currency '$' signs in <span class="currency">$</span>.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import pymupdf


CHAPTER_EXERCISE_PAGES: dict[int, tuple[int, int]] = {
    5: (230, 234),
    6: (270, 274),
    7: (309, 314),
    8: (356, 360),
    9: (406, 410),
}

APPENDIX_G_PAGES: tuple[int, int] = (805, 830)

DEFAULT_SECTION_TOPICS: dict[int, str] = {
    5: "Probability",
    6: "Discrete Probability Distributions",
    7: "Continuous Probability Distributions",
    8: "Sampling Distributions and Estimation",
    9: "One-Sample Hypothesis Tests",
}

MATH_PI_1_MAP: dict[str, str] = {
    "5": "=",
    "2": "-",
    "1": "+",
    "3": "×",
    "6": "±",
    "8": "°",
    "9": "'",
    "#": "≤",
    "$": "≥",
    ",": "<",
    ".": ">",
    "Þ": "≠",
    "x": "χ",
}

MATH_PI_3_MAP: dict[str, str] = {
    "y": "/",
    "u": "|",
    "ø": "≈",
    "ù": "≈",
}

MATH_PI_4_MAP: dict[str, str] = {
    "2": "-",
    "5": "=",
    "<": "∪",
    "ø": "∪",
    ">": "∩",
    "ù": "∩",
}

LIGATURE_MAP: dict[str, str] = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
    "\u00a0": " ",
}

CURRENCY_SPAN = '<span class="currency">$</span>'
_PROSE_WORD_RE = re.compile(r"(?<!\\)\b[A-Za-z]{2,}\b")
_CURRENCY_UNIT_RE = re.compile(
    r"^\s*(?:thousands?|millions?|billions?)\b",
    re.IGNORECASE,
)
_CURRENCY_AFTER_DOLLAR_RE = re.compile(
    r"^(?:\d|\.\d|\s*(?:thousands?|millions?|billions?)\b)",
    re.IGNORECASE,
)
_PURE_NUMERIC_MATH_RE = re.compile(r"^(?:\d[\d,]*(?:\.\d+)?|\.\d+)(?:\\%|%)?$")
_MATH_OPERATOR_RE = re.compile(r"[=+\-<>\\^_/*|]")
_HTML_TAG_RE = re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(?:\s[^>]*)?>")


def decode_span(font: str, text: str) -> str:
    """Decode a single PyMuPDF font span into clean Unicode characters."""
    if not text:
        return ""
    base_font = (font or "").split("+", 1)[-1]
    char_map: dict[str, str] | None = None
    if base_font.startswith("MathematicalPiLTStd-1"):
        char_map = MATH_PI_1_MAP
    elif base_font.startswith("MathematicalPiLTStd-3"):
        char_map = MATH_PI_3_MAP
    elif base_font.startswith("MathematicalPiLTStd-4"):
        char_map = MATH_PI_4_MAP

    out_chars: list[str] = []
    for ch in text:
        if char_map is not None and ch in char_map:
            out_chars.append(char_map[ch])
        elif ch in LIGATURE_MAP:
            out_chars.append(LIGATURE_MAP[ch])
        else:
            out_chars.append(ch)
    return "".join(out_chars)


def _find_closing_single_dollar(text: str, start_idx: int) -> int:
    """Find unescaped single '$' after start_idx, or -1 if none in paragraph."""
    i = start_idx
    n = len(text)
    while i < n:
        if text[i : i + 2] == "\n\n":
            return -1
        if text[i] == "\\" and i + 1 < n:
            i += 2
            continue
        if text[i] == "$":
            if i + 1 < n and text[i + 1] == "$":
                return -1
            return i
        i += 1
    return -1


def _has_balanced_parens(inner: str) -> bool:
    """Return True if parentheses in `inner` are balanced (allowing half-open intervals)."""
    if re.fullmatch(r"[\[\(][^()\[\]]+[\]\)]", inner.strip()):
        return True
    depth = 0
    i = 0
    n = len(inner)
    while i < n:
        if inner[i] == "\\" and i + 1 < n:
            i += 2
            continue
        if inner[i] == "(":
            depth += 1
        elif inner[i] == ")":
            depth -= 1
            if depth < 0:
                return False
        i += 1
    return depth == 0


def _is_valid_inline_math(text: str, open_idx: int, close_idx: int) -> bool:
    """Return True when text[open_idx:close_idx+1] is a genuine '$...$' math span."""
    inner = text[open_idx + 1 : close_idx]
    if not inner or inner[0].isspace() or inner[-1].isspace():
        return False
    # Closing math '$' is never immediately glued to a following digit (e.g. "...$1,200").
    if close_idx + 1 < len(text) and text[close_idx + 1].isdigit():
        return False
    # Reject spans crossing HTML tags or containing unbalanced '(' / ')'.
    if _HTML_TAG_RE.search(inner) or not _has_balanced_parens(inner):
        return False
    # Unit currency headers like "$ thousands" / "$thousands" are never inline math.
    if _CURRENCY_UNIT_RE.match(inner):
        return False
    # If inner starts with digits/decimal, require either a pure number ("$0.5$")
    # or an actual math operator without prose words.
    if _CURRENCY_AFTER_DOLLAR_RE.match(inner):
        if _PROSE_WORD_RE.search(inner):
            return False
        if not _PURE_NUMERIC_MATH_RE.fullmatch(inner) and not _MATH_OPERATOR_RE.search(inner):
            return False
    return True


def wrap_currency_dollars(html_or_text: str) -> str:
    """Wrap prose currency '$' outside LaTeX math spans in <span class="currency">$</span>."""
    if not html_or_text or "$" not in html_or_text:
        return html_or_text

    out: list[str] = []
    i = 0
    n = len(html_or_text)
    while i < n:
        # Preserve already-wrapped currency span idempotently.
        if html_or_text.startswith(CURRENCY_SPAN, i):
            out.append(CURRENCY_SPAN)
            i += len(CURRENCY_SPAN)
            continue

        # Preserve escaped '\$'.
        if html_or_text[i] == "\\" and i + 1 < n and html_or_text[i + 1] == "$":
            out.append("\\$")
            i += 2
            continue

        if html_or_text[i] == "$":
            # Preserve display math '$$...$$'.
            if i + 1 < n and html_or_text[i + 1] == "$":
                end_disp = html_or_text.find("$$", i + 2)
                if end_disp != -1:
                    out.append(html_or_text[i : end_disp + 2])
                    i = end_disp + 2
                    continue

            # Check if this '$' opens a valid inline math span '$...$'.
            close_idx = _find_closing_single_dollar(html_or_text, i + 1)
            if close_idx != -1 and _is_valid_inline_math(html_or_text, i, close_idx):
                out.append(html_or_text[i : close_idx + 1])
                i = close_idx + 1
                continue

            # Otherwise, if '$' is followed by currency digits or unit words, wrap it.
            if _CURRENCY_AFTER_DOLLAR_RE.match(html_or_text[i + 1 :]):
                out.append(CURRENCY_SPAN)
                i += 1
                continue

        out.append(html_or_text[i])
        i += 1

    return "".join(out)


def _format_topic_heading(raw_heading: str) -> str:
    cleaned = re.sub(r"\s+", " ", raw_heading.replace("’", "'")).strip()
    lower_words = {"and", "or", "of", "in", "for", "to", "vs.", "vs"}
    roman_numerals = {"I", "II", "III", "IV"}
    parts = cleaned.split(" ")
    titled: list[str] = []
    for idx, word in enumerate(parts):
        upper_bare = word.strip(":,()").upper()
        if upper_bare in roman_numerals:
            titled.append(word.upper())
        elif idx > 0 and word.lower() in lower_words:
            titled.append(word.lower())
        else:
            titled.append(word.capitalize())
    return " ".join(titled)


def _decode_line(line: dict[str, Any]) -> dict[str, Any]:
    spans = line.get("spans", [])
    fonts: list[str] = []
    max_size = 0.0
    non_empty_sizes: list[float] = []
    main_y0_vals: list[float] = []
    main_y1_vals: list[float] = []

    for sp in spans:
        sz = float(sp.get("size", 0.0))
        max_size = max(max_size, sz)
        if sp.get("text", "").strip():
            non_empty_sizes.append(sz)

    dominant_size = max(non_empty_sizes, default=max_size)
    for sp in spans:
        sz = float(sp.get("size", 0.0))
        if sp.get("text", "").strip() and sz >= dominant_size * 0.85:
            sb = sp.get("bbox", (0.0, 0.0, 0.0, 0.0))
            main_y0_vals.append(float(sb[1]))
            main_y1_vals.append(float(sb[3]))

    ref_y0 = min(main_y0_vals) if main_y0_vals else 0.0
    ref_y1 = max(main_y1_vals) if main_y1_vals else 0.0

    decoded_parts: list[str] = []
    decoded_spans: list[dict[str, Any]] = []
    for sp in spans:
        f = sp.get("font", "")
        sz = float(sp.get("size", 0.0))
        sb = sp.get("bbox", (0.0, 0.0, 0.0, 0.0))
        fonts.append(f)
        dec_txt = decode_span(f, sp.get("text", ""))
        stripped = dec_txt.strip()

        if (
            dominant_size > 0.0
            and main_y0_vals
            and stripped
            and stripped not in {"®", "™", "*"}
            and sz <= dominant_size * 0.75
        ):
            sp_y0, sp_y1 = float(sb[1]), float(sb[3])
            if sp_y1 < ref_y1 - 2.0:
                if decoded_parts and decoded_parts[-1].endswith(" "):
                    decoded_parts[-1] = decoded_parts[-1].rstrip(" ")
                fmt = f"^{stripped}" if len(stripped) == 1 else f"^{{{stripped}}}"
                if dec_txt.endswith(" "):
                    fmt += " "
                dec_txt = fmt
            elif sp_y0 > ref_y0 + 2.5:
                if decoded_parts and decoded_parts[-1].endswith(" "):
                    decoded_parts[-1] = decoded_parts[-1].rstrip(" ")
                fmt = f"_{stripped}" if len(stripped) == 1 else f"_{{{stripped}}}"
                if dec_txt.endswith(" "):
                    fmt += " "
                dec_txt = fmt

        decoded_parts.append(dec_txt)
        decoded_spans.append({"font": f, "size": sz, "text": dec_txt})

    text = "".join(decoded_parts)
    bbox = line.get("bbox", (0.0, 0.0, 0.0, 0.0))
    return {
        "bbox": (float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3])),
        "text": text,
        "fonts": fonts,
        "maxSize": max_size,
        "spans": decoded_spans,
    }


def _group_visual_rows(lines: list[dict[str, Any]], y_tol: float = 2.5) -> list[dict[str, Any]]:
    """Group PDF lines sharing the same horizontal baseline (e.g. table cells)."""
    if not lines:
        return []
    sorted_lines = sorted(lines, key=lambda item: (item["bbox"][1], item["bbox"][0]))
    rows: list[list[dict[str, Any]]] = []
    for ln in sorted_lines:
        if not rows or abs(ln["bbox"][1] - rows[-1][0]["bbox"][1]) > y_tol:
            rows.append([ln])
        else:
            rows[-1].append(ln)

    merged_rows: list[dict[str, Any]] = []
    for row in rows:
        row.sort(key=lambda item: item["bbox"][0])
        if len(row) == 1:
            merged_rows.append(row[0])
            continue
        pieces: list[str] = []
        all_fonts: list[str] = []
        all_spans: list[dict[str, Any]] = []
        prev_x1: float | None = None
        for cell in row:
            cell_txt = cell["text"].strip()
            if not cell_txt:
                continue
            is_table_font = any("Frutiger" in f for f in cell["fonts"])
            if prev_x1 is not None:
                gap = cell["bbox"][0] - prev_x1
                pieces.append(" | " if (is_table_font and gap > 10.0) else " ")
            pieces.append(cell_txt)
            prev_x1 = cell["bbox"][2]
            all_fonts.extend(cell["fonts"])
            all_spans.extend(cell["spans"])
        merged_rows.append(
            {
                "bbox": (
                    row[0]["bbox"][0],
                    min(c["bbox"][1] for c in row),
                    row[-1]["bbox"][2],
                    max(c["bbox"][3] for c in row),
                ),
                "text": "".join(pieces),
                "fonts": all_fonts,
                "maxSize": max(c["maxSize"] for c in row),
                "spans": all_spans,
            }
        )
    return merged_rows


def _join_exercise_lines(lines: list[str]) -> str:
    """Join wrapped textbook lines while keeping table rows on separate newlines."""
    cleaned_lines: list[str] = []
    for raw in lines:
        s = re.sub(r"[ \t]+", " ", raw).strip()
        if not s:
            continue
        if "|" in s:
            cleaned_lines.append(s)
        elif cleaned_lines and "|" not in cleaned_lines[-1]:
            if cleaned_lines[-1].endswith("-") and len(cleaned_lines[-1]) > 2 and cleaned_lines[-1][-2].isalpha() and s[0].islower():
                cleaned_lines[-1] = cleaned_lines[-1][:-1] + s
            else:
                cleaned_lines[-1] = cleaned_lines[-1] + " " + s
        else:
            cleaned_lines.append(s)
    return "\n".join(cleaned_lines)


def extract_chapter_exercises(
    pdf_path: str,
    chapter: int,
    start_page: int,
    end_page: int,
) -> list[dict[str, Any]]:
    """Extract Doane Chapter Exercises for `chapter` across 1-based pages [start_page, end_page]."""
    exercise_start_re = re.compile(rf"^\s*(\*?)\s*({chapter}\.\d{{2,3}})\b\s*(.*)$")
    end_section_re = re.compile(
        r"^(?:RELATED READING|CHAPTER\s+\d+\s+More Learning Resources|EXAM REVIEW\b)",
        re.IGNORECASE,
    )

    exercises: list[dict[str, Any]] = []
    current_topic = DEFAULT_SECTION_TOPICS.get(chapter, f"Chapter {chapter}")
    current_ex: dict[str, Any] | None = None
    reached_end = False

    with pymupdf.open(pdf_path) as doc:
        for page_num in range(start_page, end_page + 1):
            if reached_end or page_num < 1 or page_num > len(doc):
                break
            page = doc[page_num - 1]
            page_dict = page.get_text("dict")

            raw_lines: list[dict[str, Any]] = []
            standalone_star_ys: list[float] = []

            for block in page_dict.get("blocks", []):
                if block.get("type") != 0:
                    continue
                for line in block.get("lines", []):
                    decoded = _decode_line(line)
                    # Skip running page header at top of page.
                    if decoded["bbox"][1] < 48.0:
                        continue
                    stripped = decoded["text"].strip()
                    if not stripped:
                        continue
                    if stripped == "*" and decoded["bbox"][0] < 175.0:
                        standalone_star_ys.append(decoded["bbox"][1])
                        continue
                    raw_lines.append(decoded)

            visual_rows = _group_visual_rows(raw_lines)

            for row in visual_rows:
                txt = row["text"].strip()
                if not txt:
                    continue

                if end_section_re.match(txt):
                    reached_end = True
                    break

                # Ignore margin 'CHAPTER EXERCISES' or 'CHAPTER REVIEW' banners.
                if any("FrutigerLTStd-Bold" in f for f in row["fonts"]) and txt.upper() in {
                    "CHAPTER EXERCISES",
                    "CHAPTER REVIEW",
                }:
                    continue

                # Section topic headings within Chapter Exercises use ITCAvantGardeStd-DemiObl.
                if any("ITCAvantGardeStd-DemiObl" in f for f in row["fonts"]) and row["maxSize"] >= 9.5:
                    current_topic = _format_topic_heading(txt)
                    continue

                # Check if this row starts a numbered Chapter Exercise (e.g. "5.57" or "*5.97").
                m = exercise_start_re.match(txt)
                has_bold_num = any(
                    "Bold" in sp["font"] and re.search(rf"\b{chapter}\.\d{{2,3}}\b", sp["text"])
                    for sp in row["spans"][:3]
                )
                if m and has_bold_num:
                    if current_ex is not None:
                        raw_joined = _join_exercise_lines(current_ex["_lines"])
                        current_ex["rawText"] = raw_joined
                        current_ex["text"] = wrap_currency_dollars(raw_joined)
                        current_ex["lines"] = list(current_ex["_lines"])
                        del current_ex["_lines"]
                        exercises.append(current_ex)

                    inline_star = bool(m.group(1))
                    margin_star = any(abs(sy - row["bbox"][1]) <= 6.0 for sy in standalone_star_ys)
                    number = m.group(2)
                    first_line_body = m.group(3).strip()

                    current_ex = {
                        "id": f"ch0{chapter}-doane-{number}",
                        "chapter": chapter,
                        "number": number,
                        "sourceLabel": f"Doane {number}",
                        "sectionTopic": current_topic,
                        "isHard": inline_star or margin_star,
                        "page": page_num,
                        "_lines": [first_line_body] if first_line_body else [],
                    }
                    continue

                if current_ex is not None:
                    current_ex["_lines"].append(txt)

    if current_ex is not None:
        raw_joined = _join_exercise_lines(current_ex["_lines"])
        current_ex["rawText"] = raw_joined
        current_ex["text"] = wrap_currency_dollars(raw_joined)
        current_ex["lines"] = list(current_ex["_lines"])
        del current_ex["_lines"]
        exercises.append(current_ex)

    return exercises


def extract_appendix_g_answers(pdf_path: str, chapter: int) -> dict[str, str]:
    """Extract Appendix G odd-numbered answers for `chapter` keyed by problem number."""
    chapter_header_re = re.compile(r"^CHAPTER\s+(\d+)\b", re.IGNORECASE)
    prob_start_re = re.compile(rf"^\s*({chapter}\.\d{{1,3}})\*?\s*(.*)$")

    start_page, end_page = APPENDIX_G_PAGES
    answers: dict[str, str] = {}
    active_chapter: int | None = None
    current_num: str | None = None
    current_lines: list[str] = []

    def _flush() -> None:
        nonlocal current_num, current_lines
        if current_num is not None:
            joined = re.sub(r"\s+", " ", " ".join(current_lines)).strip()
            answers[current_num] = joined
        current_num = None
        current_lines = []

    with pymupdf.open(pdf_path) as doc:
        for page_num in range(start_page, min(end_page, len(doc)) + 1):
            page = doc[page_num - 1]
            page_dict = page.get_text("dict")

            col_lines: dict[int, list[dict[str, Any]]] = {0: [], 1: []}
            for block in page_dict.get("blocks", []):
                if block.get("type") != 0:
                    continue
                for line in block.get("lines", []):
                    decoded = _decode_line(line)
                    if decoded["bbox"][1] < 48.0:
                        continue
                    if not decoded["text"].strip():
                        continue
                    col_idx = 0 if decoded["bbox"][0] < 305.0 else 1
                    col_lines[col_idx].append(decoded)

            for col_idx in (0, 1):
                rows = _group_visual_rows(col_lines[col_idx], y_tol=2.0)
                for row in rows:
                    txt = row["text"].strip()
                    if not txt:
                        continue

                    if any("ITCAvantGarde" in f for f in row["fonts"]):
                        ch_match = chapter_header_re.match(txt)
                        if ch_match:
                            _flush()
                            active_chapter = int(ch_match.group(1))
                            continue

                    if active_chapter != chapter:
                        continue

                    # Check left edge of column for bold problem number.
                    x0 = row["bbox"][0]
                    at_col_left = (col_idx == 0 and x0 < 90.0) or (col_idx == 1 and 305.0 <= x0 < 365.0)
                    has_bold = any(
                        "Bold" in sp["font"] and re.search(rf"\b{chapter}\.\d{{1,3}}\*?", sp["text"])
                        for sp in row["spans"][:2]
                    )
                    m = prob_start_re.match(txt)
                    if at_col_left and has_bold and m:
                        _flush()
                        current_num = m.group(1)
                        rest = m.group(2).strip()
                        if rest:
                            current_lines.append(rest)
                    elif current_num is not None:
                        current_lines.append(txt)

    _flush()
    return answers


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extract Doane Chapter Exercises and Appendix G answers.")
    parser.add_argument("--chapter", type=int, required=True, choices=sorted(CHAPTER_EXERCISE_PAGES.keys()))
    parser.add_argument("--pdf", type=str, default="Statistics for Business- Main book.pdf")
    parser.add_argument("--start-page", type=int, default=None)
    parser.add_argument("--end-page", type=int, default=None)
    parser.add_argument("--out", type=str, default=None)
    args = parser.parse_args(argv)

    default_start, default_end = CHAPTER_EXERCISE_PAGES[args.chapter]
    start_page = args.start_page if args.start_page is not None else default_start
    end_page = args.end_page if args.end_page is not None else default_end

    exercises = extract_chapter_exercises(args.pdf, args.chapter, start_page, end_page)
    appendix_g = extract_appendix_g_answers(args.pdf, args.chapter)

    matched = 0
    for ex in exercises:
        ans = appendix_g.get(ex["number"])
        ex["appendixGAnswer"] = ans
        if ans is not None:
            matched += 1

    out_path = (
        Path(args.out)
        if args.out
        else Path("scripts") / "_raw" / f"doane_ch0{args.chapter}.json"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "chapter": args.chapter,
        "pdf": args.pdf,
        "startPage": start_page,
        "endPage": end_page,
        "exerciseCount": len(exercises),
        "hardCount": sum(1 for ex in exercises if ex["isHard"]),
        "appendixGMatchCount": matched,
        "exercises": exercises,
        "appendixGAnswers": {
            k: v for k, v in appendix_g.items() if any(ex["number"] == k for ex in exercises)
        },
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Extracted Chapter {args.chapter}: {len(exercises)} exercises "
        f"({payload['hardCount']} hard, {matched} Appendix G matches) -> {out_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
