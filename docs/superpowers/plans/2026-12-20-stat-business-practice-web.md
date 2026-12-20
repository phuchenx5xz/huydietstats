# Statistics for Business Practice Web Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a zero-build static study web app (GitHub Pages ready) containing full verified questions, step-by-step LaTeX solutions, and intuitive SVG diagrams for Doane Chapters 5–9 *Chapter Exercises* and Lecturer Slides `L3`–`L6`, featuring *By Chapter* and *Random 10–20 Interleaved Mix* modes.

**Architecture:** Python extraction, verification, and SVG-generation scripts (`scripts/`) transform the local textbook and lecture slide PDFs into validated static JSON files organized by subject and chapter (`data/statistics-for-business/ch05..ch09.json`). A zero-build frontend (`index.html`, `css/styles.css`, modular ES6 JavaScript in `js/`, KaTeX via CDN) renders questions in a black-background/white-text minimalist UI with a Dark/Light toggle and an early Draft Prototype checkpoint right after Chapter 5 is populated.

**Tech Stack:** Vanilla HTML5, CSS3 (CSS Custom Properties), ES6 Modules, KaTeX 0.16 (CDN auto-render), Inline SVG, Python 3.13 (`pymupdf`, `scipy`, `numpy`, `unittest`), Node.js v24 (`node --test`).

**Spec:** `docs/superpowers/specs/2026-12-20-stat-business-practice-web-design.md`

## Global Constraints

- Scope covers **Chapter 5 to Chapter 9** of Doane (*Chapter Exercises* only; skip *Section Exercises*) plus concrete exercises and problem-based examples from lecturer slides **`L3_probability.pdf`, `L4_distribution.pdf`, `L5_inference.pdf`, `L6_htest_one.pdf`**.
- Zero backend, zero database, zero npm/bundler build step required to serve on **GitHub Pages** (`.nojekyll` at root, relative asset/fetch paths `./...`).
- Never commit or stage `*.pdf` files (`*.pdf` must be in `.gitignore`).
- Keep original **English** problem statements verbatim from textbook/slides; write concise step-by-step explanations in **Vietnamese with standard English statistical terms**, verified numerically via Appendix G (odd textbook problems), slide solutions (where provided), and Python `scipy`/`math` (all quantitative problems).
- Decode Doane's `MathematicalPiLTStd-*` and `UniMath*` PDF font spans deterministically into clean LaTeX/Unicode — zero garbled characters like `5` for `=`, `2` for `-`, or `y` for `/`.
- Include theme-adaptive inline `diagramSvg` (`currentColor` / CSS variables) on all hard problems (`isHard: true`, including every Doane `*` problem and multi-step conceptual problems).
- Default theme is **Dark Mode** (black background `#0a0a0a`, white text `#f5f5f5`) with a persistent Light Mode toggle (`localStorage`).
- In **Random Mix** (`10`, `15`, or `20` questions), hide chapter and topic metadata while a question's answer is collapsed, and reveal them when **"Xem đáp án"** is opened.
- Shell environment is Windows PowerShell 5.1; run Python tests via `python -m unittest` (not `pytest`) and JS tests via `node --test`.

## Review Focus

1. **Two US dollar amounts in one business problem (e.g., `$500` and `$1,200`) turning prose into broken KaTeX math, or leftover `MathematicalPi` glyphs (`α 5 .05`, `fyn`)**: Currency `$` outside math must be wrapped as `<span class="currency">$</span>` (ignored by KaTeX auto-render) and `validate_dataset.py` must fail on unescaped currency `$` pairs or raw `MathematicalPi` artifacts (pinned in Task 1).
2. **Random Mix draw count (`15` or `20`) exceeding the filtered eligible pool (e.g., Draft Prototype with 1 chapter + strict filter, or 0 matches) or drawing `requiresExternalData: true` items**: `filterEligibleQuestions` must exclude `requiresExternalData: true` by default and `drawRandomQuestions` must clamp cleanly to `pool.length` without duplicates or crashes (pinned in Task 3).
3. **Chapter/topic spoiler visible before clicking "Xem đáp án" in Random Mix**: Collapsed cards in `random` mode must omit chapter/topic badges from visible header HTML and display them once expanded (pinned in Task 3).
4. **GitHub Pages project subpath (`https://<user>.github.io/<repo>/`) breaking root-relative `/data/...` requests**: Every `fetch` and stylesheet/module link must resolve via `./...` relative paths, never leading `/` (pinned in Task 3).
5. **Hardcoded white SVG strokes disappearing in Light Mode or `*.pdf` files accidentally staged for GitHub**: SVG helpers and validator must enforce `currentColor`/CSS-variable strokes (rejecting hardcoded `#fff`/`#ffffff` strokes) and repository checks must confirm zero tracked `*.pdf` files (pinned in Task 1 and Task 7).

---

## File Map

- `.gitignore` — Excludes `*.pdf`, `__pycache__/`, `.pytest_cache/`, `scripts/_raw/`.
- `.nojekyll` — Empty marker so GitHub Pages serves static files directly.
- `scripts/extract_doane.py` — Extracts Doane Ch.5–9 *Chapter Exercises* (with `MathematicalPiLTStd-*` span decoding, `*` hard-flag detection, and currency `$` wrapping) and Appendix G odd solutions into intermediate JSON under `scripts/_raw/`.
- `scripts/extract_slides.py` — Extracts exercise and problem-example slides from `L3`–`L6` into `scripts/_raw/`.
- `scripts/svg_diagrams.py` — Deterministic mathematical SVG generators (shaded Normal/$t$/$\chi^2$ curves, Bayes probability trees, two-set Venn diagrams) using `currentColor` and CSS custom properties.
- `scripts/validate_dataset.py` — Validates chapter JSON schema, balanced `$` math delimiters, safe `<span class="currency">$</span>` usage, well-formed theme-safe `diagramSvg` on `isHard: true`, and zero `MathematicalPi` corruption patterns.
- `tests/test_pipeline.py` — Python `unittest` suite testing glyph decoding, currency escaping, SVG generation, and dataset validation.
- `tests/verify_ch05_math.py` .. `tests/verify_ch09_math.py` — Python `scipy`/`math` verification scripts proving numerical answers in each chapter's JSON match exact calculations and Appendix G.
- `data/subjects.json` — Multi-subject registry listing `statistics-for-business`.
- `data/statistics-for-business/meta.json` — Chapter 5–9 metadata and Lecture 3–6 mapping.
- `data/statistics-for-business/ch05-probability.json` .. `ch09-htest-one.json` — Final verified question & solution datasets.
- `index.html` — Single entry HTML loading KaTeX 0.16 CDN, `css/styles.css`, and `js/app.js`.
- `css/styles.css` — Minimalist high-contrast black/white Dark Mode default + `[data-theme="light"]` overrides, table styling, solution accordion, and SVG diagram theme tokens.
- `js/state.js` — Observable UI state store and `localStorage` theme persistence.
- `js/dataLoader.js` — Relative-path (`./data/...`) JSON loader with in-memory chapter cache.
- `js/utils/randomizer.js` — Question filtering and Fisher-Yates non-repeating random sampler.
- `js/renderers/filters.js` — Mode tabs (*Theo chương* / *Luyện ngẫu nhiên*), chapter selector, source/difficulty filters, and random batch controls (`10` / `15` / `20`).
- `js/renderers/questionCard.js` — Question card HTML renderer with spoiler-free Random Mix header and collapsible **"Xem đáp án"** panel.
- `js/app.js` — DOM controller wiring store, data loading, event delegation, and KaTeX `renderMathInElement` (`ignoredClasses: ["currency"]`).
- `tests/web.test.mjs` — Node built-in test runner (`node --test`) verifying `randomizer.js`, `questionCard.js`, `state.js`, and GitHub Pages relative URLs.

---

### Task 1: Repository Setup, PDF Decoding, SVG Builders & Dataset Validator

**Files:**
- Create: `.gitignore`
- Create: `.nojekyll`
- Create: `scripts/extract_doane.py`
- Create: `scripts/extract_slides.py`
- Create: `scripts/svg_diagrams.py`
- Create: `scripts/validate_dataset.py`
- Test: `tests/test_pipeline.py`

**Interfaces:**
- Produces:
  - `scripts/extract_doane.py`: `decode_span(font: str, text: str) -> str`, `wrap_currency_dollars(html_or_text: str) -> str`, `extract_chapter_exercises(pdf_path: str, chapter: int, start_page: int, end_page: int) -> list[dict]`, `extract_appendix_g_answers(pdf_path: str, chapter: int) -> dict[str, str]`
  - `scripts/extract_slides.py`: `extract_slide_blocks(pdf_path: str, start_slide: int = 1, end_slide: int | None = None) -> list[dict]`
  - `scripts/svg_diagrams.py`: `svg_distribution_curve(crit_values: list[float], shade: str, dist_label: str = "Z", center_label: str = "0", tail_labels: list[str] | None = None) -> str`, `svg_probability_tree(branches: list[dict]) -> str`, `svg_venn_two_sets(label_a: str, label_b: str, val_a_only: str, val_inter: str, val_b_only: str, val_outside: str = "") -> str`
  - `scripts/validate_dataset.py`: `validate_question(item: dict) -> list[str]`, `validate_chapter_file(path: str) -> list[str]` (CLI: `python scripts/validate_dataset.py <file_or_--all>`)

- [ ] **Step 1: Initialize Git repository with `.gitignore` and `.nojekyll`**

Initialize git (`git init` if `.git` is absent), create `.nojekyll` (empty file), and create `.gitignore` ignoring `*.pdf`, `__pycache__/`, `scripts/_raw/`, and `.DS_Store`.
Verify: `git status --short` lists zero `.pdf` files.

- [ ] **Step 2: Write failing pipeline unit tests in `tests/test_pipeline.py`**

```python
import unittest
from scripts.extract_doane import decode_span, wrap_currency_dollars
from scripts.svg_diagrams import svg_distribution_curve, svg_probability_tree, svg_venn_two_sets
from scripts.validate_dataset import validate_question


class PipelineTests(unittest.TestCase):
    def test_decode_doane_math_spans(self):
        self.assertEqual(decode_span("MathematicalPiLTStd-1", "5"), "=")
        self.assertEqual(decode_span("MathematicalPiLTStd-1", "2"), "-")
        self.assertEqual(decode_span("MathematicalPiLTStd-1", "1"), "+")
        self.assertEqual(decode_span("MathematicalPiLTStd-1", "3"), "×")
        self.assertEqual(decode_span("MathematicalPiLTStd-1", "6"), "±")
        self.assertEqual(decode_span("MathematicalPiLTStd-1", "#"), "≤")
        self.assertEqual(decode_span("MathematicalPiLTStd-1", "$"), "≥")
        self.assertEqual(decode_span("MathematicalPiLTStd-1", ","), "<")
        self.assertEqual(decode_span("MathematicalPiLTStd-1", "."), ">")
        self.assertEqual(decode_span("MathematicalPiLTStd-1", "Þ"), "≠")
        self.assertEqual(decode_span("MathematicalPiLTStd-3", "y"), "/")
        self.assertEqual(decode_span("MathematicalPiLTStd-3", "u"), "|")
        self.assertEqual(decode_span("MathematicalPiLTStd-3", "ø"), "≈")
        self.assertEqual(decode_span("TimesLTStd-Roman", "5"), "5")

    def test_currency_dollar_vs_latex_validation(self):
        wrapped = wrap_currency_dollars("Cost rises from $500 to $1,200 when $x = 5$.")
        self.assertIn('<span class="currency">$</span>500', wrapped)
        self.assertIn('<span class="currency">$</span>1,200', wrapped)
        self.assertIn("$x = 5$", wrapped)

        bad_item = {
            "id": "ch05-doane-5.60",
            "chapter": 5,
            "source": "doane",
            "sourceLabel": "Doane 5.60",
            "sectionTopic": "Probability",
            "isHard": True,
            "requiresExternalData": False,
            "questionHtml": "At α 5 .05, bonus goes from $500 to $900.",
            "figure": None,
            "solution": {
                "verificationSource": "python_scipy",
                "formulasLatex": ["P(A) = 0.5"],
                "stepsHtml": "Bước 1...",
                "finalAnswerLatex": "0.5",
                "diagramSvg": None,
            },
        }
        errors = validate_question(bad_item)
        self.assertTrue(any("MathematicalPi" in e or "garbled" in e for e in errors))
        self.assertTrue(any("currency" in e for e in errors))
        self.assertTrue(any("diagramSvg" in e for e in errors))

    def test_svg_uses_theme_adaptive_colors(self):
        for svg in [
            svg_distribution_curve([-1.96, 1.96], shade="two-tailed", dist_label="Z"),
            svg_probability_tree([{"label": "A", "prob": "0.3", "children": [{"label": "B|A", "prob": "0.8"}]}]),
            svg_venn_two_sets("A", "B", "0.2", "0.1", "0.3", "0.4"),
        ]:
            self.assertTrue(svg.strip().startswith("<svg"))
            self.assertIn("currentColor", svg)
            self.assertNotIn("#ffffff", svg.lower())
            self.assertNotIn("#fff;", svg.lower())


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 3: Run tests to verify failure**

Run: `python -m unittest tests/test_pipeline.py -v`
Expected: FAIL (`ModuleNotFoundError: No module named 'scripts.extract_doane'`).

- [ ] **Step 4: Implement `scripts/extract_doane.py`, `scripts/extract_slides.py`, `scripts/svg_diagrams.py`, and `scripts/validate_dataset.py`**

Key implementation details:
- `extract_doane.py`: maps `MathematicalPiLTStd-1` (`5`→`=`, `2`→`-`, `1`→`+`, `3`→`×`, `6`→`±`, `8`→`°`, `9`→`'`, `#`→`≤`, `$`→`≥`, `,`→`<`, `.`→`>`, `Þ`→`≠`), `MathematicalPiLTStd-3` (`y`→`/`, `u`→`|`, `ø`→`≈`), and `MathematicalPiLTStd-4` (`2`→`-`, `5`→`=`, `<`/`ø`→`∪`, `>`/`ù`→`∩`) at the PyMuPDF `get_text("dict")` span level; detects `*` before/near problem numbers (`5.57`..`9.109`) to set `isHard`; extracts Appendix G pages `805`–`830` keyed by problem number (`"5.57"`, etc.); provides `wrap_currency_dollars` replacing currency `$<digits>` outside existing `$...$` math spans with `<span class="currency">$</span><digits>`; supports CLI dump to `scripts/_raw/doane_ch0X.json`.
- `extract_slides.py`: extracts per-slide text blocks and TOC headings from `L3`–`L6` PDFs into `scripts/_raw/slides_L*.json` to inspect every `Exercises`, `Practices`, and `Examples` slide cleanly without missing multi-slide worked examples.
- `svg_diagrams.py`: generates clean responsive `<svg viewBox="...">` strings using `stroke="currentColor"`, `fill="currentColor"`, and CSS variable `var(--accent-fill, rgba(96, 165, 250, 0.28))` for shaded rejection/probability areas, XML-checked via `xml.etree.ElementTree.fromstring`.
- `validate_dataset.py`: checks required schema fields (`id`, `chapter` in `5..9`, `source` in `{"doane", "slide"}`, `sourceLabel`, `sectionTopic`, `isHard`, `requiresExternalData`, `questionHtml`, `solution.{verificationSource, formulasLatex, stepsHtml, finalAnswerLatex, diagramSvg}`), checks balanced `$` math delimiters after stripping `<span class="currency">$</span>`, rejects raw currency `$<digit>` outside `<span class="currency">`, rejects Doane glyph leak regexes (`r"(?:α|µ|σ|π|λ|z|t|p|d\.f\.)\s+5\s+"`, `r"\bfyn\b"`), requires valid `<svg` XML with `currentColor` (and no `#fff`/`#ffffff`) whenever `isHard` is `True` and `requiresExternalData` is `False`.

- [ ] **Step 5: Run pipeline unit tests and dry-run raw extractors on Chapter 5 + L3**

Run: `python -m unittest tests/test_pipeline.py -v`
Expected: PASS (3 tests OK).
Run: `python scripts/extract_doane.py --chapter 5` and `python scripts/extract_slides.py --pdf L3_probability.pdf`
Expected: Creates `scripts/_raw/doane_ch05.json` (~40 raw exercises + Appendix G matches) and `scripts/_raw/slides_L3_probability.json` with exit code 0.

- [ ] **Step 6: Commit Task 1**

```powershell
git add .gitignore .nojekyll scripts/ tests/test_pipeline.py docs/
git commit -m "feat: add PDF math-font extractors, SVG diagram builders, and dataset validator"
```

---

### Task 2: Chapter 5 Verified Dataset (Doane Ch.5 Chapter Exercises + Slide `L3_probability.pdf`)

**Files:**
- Create: `data/subjects.json`
- Create: `data/statistics-for-business/meta.json`
- Create: `data/statistics-for-business/ch05-probability.json`
- Test: `tests/verify_ch05_math.py`

**Interfaces:**
- Consumes: `scripts/extract_doane.py`, `scripts/extract_slides.py`, `scripts/svg_diagrams.py`, `scripts/validate_dataset.py`
- Produces:
  - `data/subjects.json`: `[{ "id": "statistics-for-business", "title": "Statistics for Business", "metaPath": "./data/statistics-for-business/meta.json" }]`
  - `data/statistics-for-business/meta.json`: `{ "subjectId": "statistics-for-business", "title": "Statistics for Business", "chapters": [{ "chapter": 5, "lecture": "Lecture 3", "title": "Probability", "file": "./data/statistics-for-business/ch05-probability.json" }, ...chapters 6..9] }`
  - `data/statistics-for-business/ch05-probability.json`: Array of validated Question objects covering all Doane Ch.5 *Chapter Exercises* (`5.57`–`5.96`) and `L3_probability.pdf` exercises & problem examples (including *3-card draw without replacement*, *Bài Cào: Chín Nút & Ba Tây*, *HPG steel Bayes' theorem*, contingency tables, law of addition, conditional probability, counting rules).

- [ ] **Step 1: Write `tests/verify_ch05_math.py` asserting Chapter 5 completeness and exact math checks**

Include `unittest` assertions checking:
1. `validate_chapter_file("data/statistics-for-business/ch05-probability.json")` returns `[]`.
2. Both `"doane"` (all Chapter Exercises `5.57`–`5.96` present) and `"slide"` (`L3` problems including *Bài Cào* and *HPG* Bayes) sources exist.
3. Programmatic Python math checks (`math.comb`, exact rational/float probabilities) verify key numerical calculations (including *Bài Cào* "Chín Nút" and "Ba Tây" combinatorics, *HPG* Bayes posterior, and odd-numbered Doane exercises cross-checked against Appendix G).

- [ ] **Step 2: Run `python -m unittest tests/verify_ch05_math.py -v` to confirm initial failure**

Run: `python -m unittest tests/verify_ch05_math.py -v`
Expected: FAIL (`FileNotFoundError: data/statistics-for-business/ch05-probability.json`).

- [ ] **Step 3: Create `data/subjects.json`, `data/statistics-for-business/meta.json`, and build `data/statistics-for-business/ch05-probability.json`**

Use `scripts/_raw/doane_ch05.json` and `scripts/_raw/slides_L3_probability.json`, compute every quantitative result in Python, format clean HTML tables for contingency-table exercises, attach `svg_probability_tree` or `svg_venn_two_sets` to every `isHard: true` problem, and cross-check every odd Doane exercise against Appendix G.

- [ ] **Step 4: Run math verification and schema validator**

Run: `python -m unittest tests/verify_ch05_math.py -v`
Expected: PASS.
Run: `python scripts/validate_dataset.py data/statistics-for-business/ch05-probability.json`
Expected: Exit code 0 (`OK: 0 errors`).

- [ ] **Step 5: Commit Task 2**

```powershell
git add data/subjects.json data/statistics-for-business/meta.json data/statistics-for-business/ch05-probability.json tests/verify_ch05_math.py
git commit -m "feat(data): add verified Chapter 5 Probability dataset from Doane and L3 slides"
```

---

### Task 3: Static Web App Draft Prototype (Black/White UI, Light Toggle, By-Chapter & Random Mix) + User Review Checkpoint

**Files:**
- Create: `index.html`
- Create: `css/styles.css`
- Create: `js/state.js`
- Create: `js/dataLoader.js`
- Create: `js/utils/randomizer.js`
- Create: `js/renderers/filters.js`
- Create: `js/renderers/questionCard.js`
- Create: `js/app.js`
- Test: `tests/web.test.mjs`

**Interfaces:**
- Consumes: `./data/subjects.json`, `./data/statistics-for-business/meta.json`, `./data/statistics-for-business/ch05-probability.json` (gracefully handles not-yet-created `ch06..ch09` files during Draft Prototype stage so Chapter 5 + Random Mix work immediately!)
- Produces:
  - `js/state.js`: `createStore(initialState)`, `loadTheme(storage)` (defaults to `'dark'`), `saveTheme(theme, storage)`
  - `js/dataLoader.js`: `buildDataUrl(relativePath)` (enforces `./` prefix), `loadSubjects(fetchFn)`, `loadSubjectMeta(metaPath, fetchFn)`, `loadAvailableChapters(chaptersMeta, fetchFn)`
  - `js/utils/randomizer.js`: `filterEligibleQuestions(questions, { source = 'all', hardOnly = false, excludeExternal = true })`, `drawRandomQuestions(questions, count, rng = Math.random)`
  - `js/renderers/questionCard.js`: `renderQuestionCardHtml(question, { mode, index, total, isRevealed })`
  - `js/renderers/filters.js`: `renderControlsHtml(state, chaptersMeta)`

- [ ] **Step 1: Write failing frontend unit tests in `tests/web.test.mjs`**

```javascript
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { filterEligibleQuestions, drawRandomQuestions } from '../js/utils/randomizer.js';
import { renderQuestionCardHtml } from '../js/renderers/questionCard.js';
import { buildDataUrl } from '../js/dataLoader.js';
import { loadTheme, saveTheme } from '../js/state.js';

const samplePool = Array.from({ length: 8 }, (_, i) => ({
  id: `ch05-q${i + 1}`,
  chapter: 5 + (i % 2),
  source: i % 2 === 0 ? 'doane' : 'slide',
  sourceLabel: `Doane 5.${60 + i}`,
  sectionTopic: 'Bayes Theorem',
  isHard: i < 3,
  requiresExternalData: i === 7,
  questionHtml: '<p>Find $P(A)$ when bonus is <span class="currency">$</span>500.</p>',
  figure: null,
  solution: {
    verificationSource: 'appendix_g_and_python',
    formulasLatex: ['P(A) = 0.5'],
    stepsHtml: '<p>Áp dụng công thức...</p>',
    finalAnswerLatex: 'P(A) = 0.5',
    diagramSvg: i < 3 ? '<svg viewBox="0 0 100 50"><path stroke="currentColor"/></svg>' : null,
  },
}));

test('drawRandomQuestions clamps to eligible pool and excludes external-data items', () => {
  const eligible = filterEligibleQuestions(samplePool, { source: 'all', hardOnly: false });
  assert.equal(eligible.length, 7);
  assert.equal(eligible.some((q) => q.requiresExternalData), false);

  const drawn = drawRandomQuestions(eligible, 15);
  assert.equal(drawn.length, 7);
  assert.equal(new Set(drawn.map((q) => q.id)).size, 7);
  assert.deepEqual(drawRandomQuestions([], 10), []);
});

test('random mode hides chapter and topic spoilers until answer is revealed', () => {
  const collapsedHtml = renderQuestionCardHtml(samplePool[0], {
    mode: 'random',
    index: 1,
    total: 15,
    isRevealed: false,
  });
  assert.equal(collapsedHtml.includes('Chapter 5'), false);
  assert.equal(collapsedHtml.includes('Bayes Theorem'), false);
  assert.equal(collapsedHtml.includes('Doane 5.60'), false);

  const revealedHtml = renderQuestionCardHtml(samplePool[0], {
    mode: 'random',
    index: 1,
    total: 15,
    isRevealed: true,
  });
  assert.equal(revealedHtml.includes('Chapter 5'), true);
  assert.equal(revealedHtml.includes('Doane 5.60'), true);
  assert.equal(revealedHtml.includes('<svg'), true);
});

test('theme defaults to dark and persists changes', () => {
  const mem = new Map();
  const storage = { getItem: (k) => mem.get(k) ?? null, setItem: (k, v) => mem.set(k, v) };
  assert.equal(loadTheme(storage), 'dark');
  saveTheme('light', storage);
  assert.equal(loadTheme(storage), 'light');
});

test('relative URLs are preserved for GitHub Pages project subpaths', () => {
  assert.equal(buildDataUrl('/data/subjects.json'), './data/subjects.json');
  assert.equal(buildDataUrl('data/subjects.json'), './data/subjects.json');
  const html = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
  assert.equal(/href="\/[^/]/.test(html), false);
  assert.equal(/src="\/[^/]/.test(html), false);
});
```

- [ ] **Step 2: Run `node --test tests/web.test.mjs` to verify failure**

Run: `node --test tests/web.test.mjs`
Expected: FAIL (`ERR_MODULE_NOT_FOUND`).

- [ ] **Step 3: Implement `index.html`, `css/styles.css`, and modular ES6 scripts in `js/`**

Key requirements:
- `index.html`: loads KaTeX `0.16.11` CSS + `katex.min.js` + `contrib/auto-render.min.js` via jsDelivr CDN, links `./css/styles.css` and `<script type="module" src="./js/app.js"></script>`, sets `<html lang="vi" data-theme="dark">`.
- `css/styles.css`: pure black/near-black default palette (`--bg: #0a0a0a`, `--surface: #121212`, `--border: #262626`, `--text: #f5f5f5`, `--muted: #a3a3a3`, `--accent-fill: rgba(96, 165, 250, 0.25)`) and crisp Light Mode (`[data-theme="light"]`: `--bg: #ffffff`, `--surface: #f8f9fa`, `--border: #e5e7eb`, `--text: #111827`, `--muted: #4b5563`, `--accent-fill: rgba(37, 99, 235, 0.18)`), clean data table borders, `* Khó` badge, source badge (`Sách Doane` / `Slide Giảng viên`), and responsive max-width reading layout (`860px`).
- `js/dataLoader.js`: `loadAvailableChapters` catches `404` on chapters not yet populated during Draft Prototype stage and marks them `"Đang cập nhật"` in the chapter selector while keeping loaded chapters and Random Mix 100% functional.
- `js/renderers/questionCard.js`: renders `questionHtml`, optional `<img class="question-figure" src="${buildDataUrl(question.figure)}" alt="...">` into `assets/figures/` when `question.figure` is non-null, and the collapsible **"Xem đáp án"** panel containing `formulasLatex`, `stepsHtml`, `finalAnswerLatex`, verification badge, and `diagramSvg`.
- `js/app.js`: renders math via `renderMathInElement(container, { delimiters: [{ left: '$$', right: '$$', display: true }, { left: '$', right: '$', display: false }], ignoredClasses: ['currency'], throwOnError: false })`.

- [ ] **Step 4: Run `node --test tests/web.test.mjs`**

Run: `node --test tests/web.test.mjs`
Expected: PASS (4 tests OK).

- [ ] **Step 5: Commit Task 3 and present Draft Web Prototype for user preview**

```powershell
git add index.html css/ js/ tests/web.test.mjs
git commit -m "feat(web): build minimalist dark/light static web prototype with chapter and random modes"
```

*(Note: At the end of Task 3, serve locally or open via browser subagent / give user localhost preview URL if requested, while proceeding or incorporating any UI feedback they give.)*

---

### Task 4: Chapter 6 Verified Dataset — Discrete Probability Distributions (Doane Ch.6 + Slide `L4` Discrete)

**Files:**
- Create: `data/statistics-for-business/ch06-discrete.json`
- Test: `tests/verify_ch06_math.py`

**Interfaces:**
- Consumes: `scripts/extract_doane.py` (Ch.6 pages `270`–`274`, exercises `6.62`–`6.91`), `scripts/extract_slides.py` (`L4_distribution.pdf` slides `1`–`97`), `scripts/svg_diagrams.py`, `scripts/validate_dataset.py`
- Produces: `data/statistics-for-business/ch06-discrete.json`

- [ ] **Step 1: Write `tests/verify_ch06_math.py` with `scipy.stats` (`binom`, `poisson`, `hypergeom`, `geom`, `nbinom`) checks and schema assertions**
- [ ] **Step 2: Run `python -m unittest tests/verify_ch06_math.py -v` and confirm FAIL**
- [ ] **Step 3: Extract raw Ch.6 + `L4` (slides 1–97, including *Bầu Cua / Gourd-Crab-Prawn-Fish*, discrete expectation/variance, Uniform, Bernoulli, Binomial, Poisson, Hypergeometric, Geometric, Negative Binomial) and author verified solutions + SVG diagrams for all `isHard: true` questions into `data/statistics-for-business/ch06-discrete.json`**
- [ ] **Step 4: Run `python -m unittest tests/verify_ch06_math.py -v` and `python scripts/validate_dataset.py data/statistics-for-business/ch06-discrete.json` (both PASS)**
- [ ] **Step 5: Commit `data/statistics-for-business/ch06-discrete.json` and `tests/verify_ch06_math.py`**

---

### Task 5: Chapter 7 Verified Dataset — Continuous Probability Distributions (Doane Ch.7 + Slide `L4` Continuous)

**Files:**
- Create: `data/statistics-for-business/ch07-continuous.json`
- Test: `tests/verify_ch07_math.py`

**Interfaces:**
- Consumes: `scripts/extract_doane.py` (Ch.7 pages `309`–`314`, exercises `7.65`–`7.112`), `scripts/extract_slides.py` (`L4_distribution.pdf` slides `98`–`177`), `scripts/svg_diagrams.py`, `scripts/validate_dataset.py`
- Produces: `data/statistics-for-business/ch07-continuous.json`

- [ ] **Step 1: Write `tests/verify_ch07_math.py` with `scipy.stats` (`uniform`, `norm`, `expon`, `triang`) checks and schema assertions**
- [ ] **Step 2: Run `python -m unittest tests/verify_ch07_math.py -v` and confirm FAIL**
- [ ] **Step 3: Extract raw Ch.7 + `L4` (slides 98–177, including Continuous Uniform, Normal/Standard Normal, Normal approximations, Exponential/mean time between events, Triangular, and Random Variable Transformations) and author verified solutions + shaded density SVG diagrams (`svg_distribution_curve`) for all `isHard: true` questions into `data/statistics-for-business/ch07-continuous.json`**
- [ ] **Step 4: Run `python -m unittest tests/verify_ch07_math.py -v` and `python scripts/validate_dataset.py data/statistics-for-business/ch07-continuous.json` (both PASS)**
- [ ] **Step 5: Commit `data/statistics-for-business/ch07-continuous.json` and `tests/verify_ch07_math.py`**

---

### Task 6: Chapter 8 Verified Dataset — Sampling Distributions & Estimation (Doane Ch.8 + Slide `L5_inference.pdf`)

**Files:**
- Create: `data/statistics-for-business/ch08-sampling-est.json`
- Test: `tests/verify_ch08_math.py`

**Interfaces:**
- Consumes: `scripts/extract_doane.py` (Ch.8 pages `356`–`360`, exercises `8.60`–`8.97`), `scripts/extract_slides.py` (`L5_inference.pdf` slides `1`–`129`), `scripts/svg_diagrams.py`, `scripts/validate_dataset.py`
- Produces: `data/statistics-for-business/ch08-sampling-est.json`

- [ ] **Step 1: Write `tests/verify_ch08_math.py` with `scipy.stats` (`norm`, `t`) checks for CLT probabilities, $z$/$t$ confidence intervals, finite population correction, and sample size $n$ rounding-up rules**
- [ ] **Step 2: Run `python -m unittest tests/verify_ch08_math.py -v` and confirm FAIL**
- [ ] **Step 3: Extract raw Ch.8 + `L5` (estimator properties, sampling distribution of $\bar{X}$ and $P$, CLT, confidence intervals for $\mu$ with $\sigma$ known/unknown and for $\pi$, sample size determination) and author verified solutions + two-sided CI / sampling distribution SVG curves for all `isHard: true` questions into `data/statistics-for-business/ch08-sampling-est.json`**
- [ ] **Step 4: Run `python -m unittest tests/verify_ch08_math.py -v` and `python scripts/validate_dataset.py data/statistics-for-business/ch08-sampling-est.json` (both PASS)**
- [ ] **Step 5: Commit `data/statistics-for-business/ch08-sampling-est.json` and `tests/verify_ch08_math.py`**

---

### Task 7: Chapter 9 Verified Dataset — One-Sample Hypothesis Tests (Doane Ch.9 + Slide `L6_htest_one.pdf`) & GitHub Pages Readiness

**Files:**
- Create: `data/statistics-for-business/ch09-htest-one.json`
- Test: `tests/verify_ch09_math.py`

**Interfaces:**
- Consumes: `scripts/extract_doane.py` (Ch.9 pages `406`–`410`, exercises `9.66`–`9.109`), `scripts/extract_slides.py` (`L6_htest_one.pdf` slides `1`–`133`), `scripts/svg_diagrams.py`, `scripts/validate_dataset.py`
- Produces: `data/statistics-for-business/ch09-htest-one.json` and complete all-chapter GitHub Pages bundle.

- [ ] **Step 1: Write `tests/verify_ch09_math.py` verifying $z$-test and $t$-test for $\mu$ (including raw sample data problems like `9.88` RedSox), $z$-test for $\pi$, $\chi^2$-test for variance $\sigma^2$ (`L6`), Type II error $\beta$ & Power calculations, and zero staged `*.pdf` files (`test_repo_ready_for_github_pages`)**
- [ ] **Step 2: Run `python -m unittest tests/verify_ch09_math.py -v` and confirm FAIL**
- [ ] **Step 3: Extract raw Ch.9 + `L6` (hypothesis formalization scenarios, one-tailed/two-tailed tests of $\mu$, $\pi$, and $\sigma^2$, $p$-value vs critical value decision rules, and Power calculations) and author verified solutions + shaded rejection-region/$p$-value SVG curves (`svg_distribution_curve`) for all `isHard: true` questions into `data/statistics-for-business/ch09-htest-one.json`**
- [ ] **Step 4: Run full project verification suite**

Run: `python -m unittest discover -s tests -p "test*.py" -v`
Run: `python -m unittest discover -s tests -p "verify_*.py" -v`
Run: `python scripts/validate_dataset.py --all`
Run: `node --test tests/web.test.mjs`
Run: `git ls-files "*.pdf"` (Expected: empty output)
Expected: All unit tests, math verifications, and dataset validations PASS with 0 errors and 0 tracked PDFs.

- [ ] **Step 5: Commit Task 7**

```powershell
git add data/statistics-for-business/ch09-htest-one.json tests/verify_ch09_math.py
git commit -m "feat(data): add verified Chapter 9 Hypothesis Testing dataset and verify GitHub Pages bundle"
```
