"""Dataset schema, LaTeX/currency delimiter, Doane glyph-leak, and SVG validator."""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


VALID_CHAPTERS = {5, 6, 7, 8, 9}
VALID_SOURCES = {"doane", "slide"}
CURRENCY_SPAN = '<span class="currency">$</span>'

GARBLED_DOANE_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"(?:(?<!\w)(?:z|t|p|d\.f\.)|[αμµσπλ])\s+5\s+"),
        "MathematicalPi garbled '=' leaked as '5'",
    ),
    (
        re.compile(r"\bfyn\b"),
        "MathematicalPi garbled 'f/n' leaked as 'fyn'",
    ),
    (
        re.compile(r"\bP\([^)\n]{1,25}\)\s+5\s+\.?\d"),
        "MathematicalPi garbled 'P(...) = ...' leaked as '5'",
    ),
    (
        re.compile(
            r"\b(?:NoodlesOrderSize|Smoking2|DaveSteps|TimeOuts|BobQuiz|RedSox|BeerTaste|DisplayAds)\b"
        ),
        "Doane Excel datafile sidebar badge leaked into text",
    ),
]

WHITE_HEX_RE = re.compile(r"#fff(?:fff)?(?![0-9a-fA-F])", re.IGNORECASE)
PROSE_WORD_IN_CURRENCY_RE = re.compile(r"(?<!\\)\b[A-Za-z]{2,}\b")
RAW_CURRENCY_UNIT_RE = re.compile(
    r"^\s*(?:thousands?|millions?|billions?)\b",
    re.IGNORECASE,
)
RAW_CURRENCY_START_RE = re.compile(
    r"^(?:\d[\d,]*(?:\.\d+)?|\.\d+|\s*(?:thousands?|millions?|billions?)\b)",
    re.IGNORECASE,
)
PURE_NUMERIC_MATH_RE = re.compile(r"^(?:\d[\d,]*(?:\.\d+)?|\.\d+)(?:[A-Za-z]|\\%|%)?$")
MATH_OPERATOR_RE = re.compile(r"[=+\-<>\\^_/*|]")
HTML_TAG_RE = re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(?:\s[^>]*)?>")


def _has_balanced_parens(inner: str) -> bool:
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


def _check_html_math_and_currency(field_name: str, html: str) -> list[str]:
    """Verify balanced '$' math delimiters and reject raw prose currency '$'."""
    errors: list[str] = []
    stripped = html.replace(CURRENCY_SPAN, "CUR_USD")

    # Remove escaped '\$' so only active math delimiters remain.
    clean_chars: list[str] = []
    i = 0
    n = len(stripped)
    while i < n:
        if stripped[i] == "\\" and i + 1 < n and stripped[i + 1] == "$":
            clean_chars.append("  ")
            i += 2
            continue
        clean_chars.append(stripped[i])
        i += 1
    working = "".join(clean_chars)

    # Validate display math '$$...$$' blocks and blank them out before single-'$' scan.
    disp_parts: list[str] = []
    idx = 0
    while idx < len(working):
        pos = working.find("$$", idx)
        if pos == -1:
            disp_parts.append(working[idx:])
            break
        disp_parts.append(working[idx:pos])
        end_pos = working.find("$$", pos + 2)
        if end_pos == -1:
            errors.append(f"{field_name}: unclosed '$$' display math delimiter")
            disp_parts.append("")
            break
        disp_parts.append(" " * (end_pos + 2 - pos))
        idx = end_pos + 2
    single_scan = "".join(disp_parts)

    dollar_positions = [pos for pos, ch in enumerate(single_scan) if ch == "$"]
    if len(dollar_positions) % 2 != 0:
        has_raw_curr = bool(
            re.search(
                r"\$(?:\d|\.\d|\s*(?:thousands?|millions?|billions?)\b)",
                single_scan,
                re.IGNORECASE,
            )
        )
        if has_raw_curr:
            errors.append(
                f"{field_name}: unbalanced '$' with raw currency '$' "
                f"(wrap currency '$' in {CURRENCY_SPAN})"
            )
        else:
            errors.append(f"{field_name}: unbalanced '$' math delimiters")
        return errors

    # Pair consecutive '$' delimiters exactly as KaTeX auto-render does.
    for pair_idx in range(0, len(dollar_positions), 2):
        open_pos = dollar_positions[pair_idx]
        close_pos = dollar_positions[pair_idx + 1]
        inner = single_scan[open_pos + 1 : close_pos]
        tail_after_close = single_scan[close_pos + 1 :]
        after_close = tail_after_close[:1]

        # A closing '$' immediately followed by a digit or currency unit word is raw currency.
        if after_close.isdigit() or (
            RAW_CURRENCY_UNIT_RE.match(tail_after_close)
            and close_pos > 0
            and single_scan[close_pos - 1] == "("
        ):
            errors.append(
                f"{field_name}: raw currency '$' pair detected near "
                f"'{single_scan[open_pos:min(len(single_scan), close_pos + 12)]}' "
                f"(wrap currency '$' in {CURRENCY_SPAN})"
            )
            break

        if RAW_CURRENCY_UNIT_RE.match(inner):
            errors.append(
                f"{field_name}: raw unit currency '$' turning prose into broken math near '${inner}$' "
                f"(wrap currency '$' in {CURRENCY_SPAN})"
            )
            break

        if HTML_TAG_RE.search(inner) or "CUR_USD" in inner or re.search(r"<[A-Za-z]", inner):
            errors.append(
                f"{field_name}: HTML tag, currency span, or unescaped '<letter' inside '$' math span near '${inner}$'"
            )
            break

        inner_dom = inner.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")

        if not _has_balanced_parens(inner_dom):
            errors.append(
                f"{field_name}: unbalanced parentheses inside '$' span near '${inner}$' "
                f"(wrap raw currency '$' in {CURRENCY_SPAN})"
            )
            break

        if RAW_CURRENCY_START_RE.match(inner_dom) and (
            (inner_dom and inner_dom[-1].isspace())
            or PROSE_WORD_IN_CURRENCY_RE.search(inner_dom)
            or (not PURE_NUMERIC_MATH_RE.fullmatch(inner_dom) and not MATH_OPERATOR_RE.search(inner_dom))
        ):
            errors.append(
                f"{field_name}: raw currency '$' turning prose into broken math near '${inner}$' "
                f"(wrap currency '$' in {CURRENCY_SPAN})"
            )
            break

    return errors


def _check_garbled_glyphs(field_name: str, text: str) -> list[str]:
    errors: list[str] = []
    for pattern, desc in GARBLED_DOANE_PATTERNS:
        m = pattern.search(text)
        if m:
            errors.append(f"{field_name}: {desc} ('{m.group(0)}')")
    return errors


def _check_svg(svg: Any, require_present: bool) -> list[str]:
    errors: list[str] = []
    if svg is None or (isinstance(svg, str) and not svg.strip()):
        if require_present:
            errors.append(
                "solution.diagramSvg: required non-empty inline <svg> when isHard=True and requiresExternalData=False"
            )
        return errors

    if not isinstance(svg, str):
        errors.append("solution.diagramSvg: must be a string or null")
        return errors

    trimmed = svg.strip()
    if not trimmed.startswith("<svg"):
        errors.append("solution.diagramSvg: must start with '<svg'")
        return errors

    try:
        ET.fromstring(trimmed)
    except ET.ParseError as exc:
        errors.append(f"solution.diagramSvg: malformed XML ({exc})")

    if "currentColor" not in trimmed:
        errors.append("solution.diagramSvg: must use theme-adaptive 'currentColor'")

    if WHITE_HEX_RE.search(trimmed):
        errors.append("solution.diagramSvg: must not contain hardcoded white (#fff / #ffffff)")

    return errors


def validate_question(item: dict[str, Any]) -> list[str]:
    """Validate a single Question dict against schema, math/currency, glyph, and SVG rules."""
    if not isinstance(item, dict):
        return ["item must be a JSON object"]

    errors: list[str] = []

    qid = item.get("id")
    if not isinstance(qid, str) or not qid.strip():
        errors.append("id: required non-empty string")

    chapter = item.get("chapter")
    if isinstance(chapter, bool) or not isinstance(chapter, int) or chapter not in VALID_CHAPTERS:
        errors.append(f"chapter: must be an integer in {sorted(VALID_CHAPTERS)}")

    source = item.get("source")
    if not isinstance(source, str) or source not in VALID_SOURCES:
        errors.append(f"source: must be one of {sorted(VALID_SOURCES)}")

    for str_field in ("sourceLabel", "sectionTopic", "questionHtml"):
        val = item.get(str_field)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"{str_field}: required non-empty string")

    is_hard = item.get("isHard")
    if not isinstance(is_hard, bool):
        errors.append("isHard: must be a boolean")

    req_ext = item.get("requiresExternalData")
    if not isinstance(req_ext, bool):
        errors.append("requiresExternalData: must be a boolean")

    if "figure" not in item:
        errors.append("figure: key must be present (null or relative path/object)")
    else:
        fig = item.get("figure")
        if fig is not None and not isinstance(fig, (str, dict)):
            errors.append("figure: must be null, string, or object")
        elif isinstance(fig, str) and fig.startswith("/"):
            errors.append("figure: path must be relative ('./...'), not root-relative ('/...')")

    q_html = item.get("questionHtml")
    if isinstance(q_html, str) and q_html.strip():
        errors.extend(_check_garbled_glyphs("questionHtml", q_html))
        errors.extend(_check_html_math_and_currency("questionHtml", q_html))

    sol = item.get("solution")
    if not isinstance(sol, dict):
        errors.append("solution: required object")
        return errors

    for sol_str_field in ("verificationSource", "stepsHtml", "finalAnswerLatex"):
        val = sol.get(sol_str_field)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"solution.{sol_str_field}: required non-empty string")

    formulas = sol.get("formulasLatex")
    if not isinstance(formulas, list) or not all(isinstance(f, str) for f in formulas):
        errors.append("solution.formulasLatex: must be a list of strings")
    else:
        for idx, formula in enumerate(formulas):
            errors.extend(_check_garbled_glyphs(f"solution.formulasLatex[{idx}]", formula))

    steps_html = sol.get("stepsHtml")
    if isinstance(steps_html, str) and steps_html.strip():
        errors.extend(_check_garbled_glyphs("solution.stepsHtml", steps_html))
        errors.extend(_check_html_math_and_currency("solution.stepsHtml", steps_html))

    final_ans = sol.get("finalAnswerLatex")
    if isinstance(final_ans, str) and final_ans.strip():
        errors.extend(_check_garbled_glyphs("solution.finalAnswerLatex", final_ans))

    require_svg = bool(is_hard is True and req_ext is False)
    errors.extend(_check_svg(sol.get("diagramSvg"), require_present=require_svg))

    return errors


def validate_chapter_file(path: str) -> list[str]:
    """Validate a chapter JSON array file and return all error strings (`[]` if valid)."""
    file_path = Path(path)
    if not file_path.exists():
        return [f"{path}: file does not exist"]

    try:
        data = json.loads(file_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"{path}: invalid JSON ({exc})"]

    if not isinstance(data, list) or len(data) == 0:
        return [f"{path}: root must be a non-empty JSON array of Question objects"]

    errors: list[str] = []
    seen_ids: set[str] = set()
    for idx, item in enumerate(data):
        label = item.get("id", f"index-{idx}") if isinstance(item, dict) else f"index-{idx}"
        if isinstance(item, dict) and isinstance(item.get("id"), str):
            qid = item["id"]
            if qid in seen_ids:
                errors.append(f"{file_path.name} [{qid}]: duplicate question id")
            seen_ids.add(qid)
        for err in validate_question(item):
            errors.append(f"{file_path.name} [{label}]: {err}")

    return errors


def _discover_chapter_files(root: Path) -> list[Path]:
    data_dir = root / "data"
    if not data_dir.exists():
        return []
    files: list[Path] = []
    for candidate in sorted(data_dir.glob("*/*.json")):
        if candidate.name == "meta.json":
            continue
        files.append(candidate)
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Statistics practice chapter JSON files.")
    parser.add_argument("target", nargs="?", default=None, help="Path to a chapter JSON file")
    parser.add_argument("--all", action="store_true", help="Validate all data/*/*.json chapter files")
    parser.add_argument("--root", type=str, default=".", help="Repository root for --all discovery")
    args = parser.parse_args(argv)

    if args.all:
        files = _discover_chapter_files(Path(args.root))
        if not files:
            print(f"ERROR: no chapter JSON files found under {Path(args.root) / 'data'}", file=sys.stderr)
            return 1
    elif args.target:
        files = [Path(args.target)]
    else:
        parser.error("Provide a chapter JSON file path or pass --all")
        return 2

    all_errors: list[str] = []
    global_ids: dict[str, str] = {}
    total_questions = 0

    for fp in files:
        file_errors = validate_chapter_file(str(fp))
        all_errors.extend(file_errors)
        if fp.exists():
            try:
                arr = json.loads(fp.read_text(encoding="utf-8"))
                if isinstance(arr, list):
                    total_questions += len(arr)
                    for item in arr:
                        if isinstance(item, dict) and isinstance(item.get("id"), str):
                            qid = item["id"]
                            if qid in global_ids and global_ids[qid] != str(fp):
                                all_errors.append(
                                    f"Duplicate id '{qid}' across {global_ids[qid]} and {fp}"
                                )
                            global_ids[qid] = str(fp)
            except Exception:
                pass

    if all_errors:
        for err in all_errors:
            print(f"FAIL: {err}", file=sys.stderr)
        print(f"FAILED: {len(all_errors)} validation error(s) across {len(files)} file(s).", file=sys.stderr)
        return 1

    print(f"OK: 0 errors across {len(files)} file(s) ({total_questions} questions).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
