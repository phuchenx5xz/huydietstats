import json
import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.extract_doane import (
    decode_span,
    extract_appendix_g_answers,
    extract_chapter_exercises,
    wrap_currency_dollars,
)
from scripts.extract_slides import extract_slide_blocks
from scripts.svg_diagrams import (
    svg_distribution_curve,
    svg_probability_tree,
    svg_venn_two_sets,
)
from scripts.validate_dataset import validate_chapter_file, validate_question


REPO_ROOT = Path(__file__).resolve().parent.parent
DOANE_PDF = REPO_ROOT / "Statistics for Business- Main book.pdf"
SLIDE_L3_PDF = REPO_ROOT / "L3_probability.pdf"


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

    def test_decode_doane_math_pi_4_and_prefixed_subset_fonts(self):
        self.assertEqual(decode_span("ABCDEF+MathematicalPiLTStd-1", "8"), "°")
        self.assertEqual(decode_span("ABCDEF+MathematicalPiLTStd-1", "9"), "'")
        self.assertEqual(decode_span("XYZABC+MathematicalPiLTStd-4", "2"), "-")
        self.assertEqual(decode_span("XYZABC+MathematicalPiLTStd-4", "5"), "=")
        self.assertEqual(decode_span("MathematicalPiLTStd-4", "<"), "∪")
        self.assertEqual(decode_span("MathematicalPiLTStd-4", "ø"), "∪")
        self.assertEqual(decode_span("MathematicalPiLTStd-4", ">"), "∩")
        self.assertEqual(decode_span("MathematicalPiLTStd-4", "ù"), "∩")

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
            svg_probability_tree(
                [
                    {
                        "label": "A",
                        "prob": "0.3",
                        "children": [{"label": "B|A", "prob": "0.8"}],
                    }
                ]
            ),
            svg_venn_two_sets("A", "B", "0.2", "0.1", "0.3", "0.4"),
        ]:
            self.assertTrue(svg.strip().startswith("<svg"))
            self.assertIn("currentColor", svg)
            self.assertNotIn("#ffffff", svg.lower())
            self.assertNotIn("#fff;", svg.lower())
            ET.fromstring(svg)

    def test_svg_distribution_shade_variants(self):
        for crit, shade in [
            ([-1.645], "left"),
            ([1.645], "right"),
            ([-1.96, 1.96], "between"),
        ]:
            svg = svg_distribution_curve(
                crit,
                shade=shade,
                dist_label="t",
                center_label="0",
                tail_labels=["α = 0.05"],
            )
            ET.fromstring(svg)
            self.assertIn("var(--accent-fill", svg)

    def test_validator_accepts_clean_item_and_rejects_svg_white_or_fyn(self):
        clean_svg = svg_venn_two_sets("A", "B", "0.2", "0.1", "0.3", "0.4")
        good_item = {
            "id": "ch05-doane-5.61",
            "chapter": 5,
            "source": "doane",
            "sourceLabel": "Doane 5.61",
            "sectionTopic": "General Probability",
            "isHard": True,
            "requiresExternalData": False,
            "questionHtml": (
                'Bonus rises from <span class="currency">$</span>500 to '
                '<span class="currency">$</span>900 when $\\alpha = 0.05$.'
            ),
            "figure": None,
            "solution": {
                "verificationSource": "appendix_g_and_python",
                "formulasLatex": ["P(A \\cup B) = P(A) + P(B) - P(A \\cap B)"],
                "stepsHtml": "Áp dụng công thức cộng xác suất với $P(A) = 0.3$.",
                "finalAnswerLatex": "0.5",
                "diagramSvg": clean_svg,
            },
        }
        self.assertEqual(validate_question(good_item), [])

        white_svg_item = json.loads(json.dumps(good_item))
        white_svg_item["questionHtml"] = "Compute P(A) = fyn."
        white_svg_item["solution"]["diagramSvg"] = (
            '<svg viewBox="0 0 10 10"><path stroke="#ffffff" d="M0 0 L10 10"/></svg>'
        )
        errs = validate_question(white_svg_item)
        self.assertTrue(any("MathematicalPi" in e or "garbled" in e for e in errs))
        self.assertTrue(any("#fff" in e.lower() or "white" in e.lower() for e in errs))

        # English prose ending in 't 5' ('that 5 or fewer') must not false-positive
        english_prose_item = json.loads(json.dumps(good_item))
        english_prose_item["questionHtml"] = (
            "What is the approximate Poisson probability that 5 or fewer will pass the test?"
        )
        self.assertEqual(validate_question(english_prose_item), [])

        garbled_z_item = json.loads(json.dumps(good_item))
        garbled_z_item["questionHtml"] = "Test statistic z 5 1.96 exceeds cutoff."
        self.assertTrue(
            any("MathematicalPi" in e for e in validate_question(garbled_z_item))
        )

    def test_currency_edge_cases_adjacent_math_html_and_unit_headers(self):
        # Currency adjacent to parenthesized math or separated only by HTML tags
        self.assertEqual(
            wrap_currency_dollars("Cost is $500 ($x = 1$)."),
            'Cost is <span class="currency">$</span>500 ($x = 1$).',
        )
        self.assertEqual(
            wrap_currency_dollars("<p>$500</p><p>$x = 1$</p>"),
            '<p><span class="currency">$</span>500</p><p>$x = 1$</p>',
        )
        self.assertEqual(
            wrap_currency_dollars("Revenue ($ thousands) vs Cost ($ millions)."),
            'Revenue (<span class="currency">$</span> thousands) vs Cost (<span class="currency">$</span> millions).',
        )
        # Valid math inequalities and pure numeric math spans remain untouched
        self.assertEqual(
            wrap_currency_dollars("Given $0 < x < 5$ and $0.5$, cost is $20."),
            'Given $0 < x < 5$ and $0.5$, cost is <span class="currency">$</span>20.',
        )

        base_item = {
            "id": "ch07-doane-7.109",
            "chapter": 7,
            "source": "doane",
            "sourceLabel": "Doane 7.109",
            "sectionTopic": "Triangular Distribution",
            "isHard": False,
            "requiresExternalData": False,
            "questionHtml": "",
            "figure": None,
            "solution": {
                "verificationSource": "appendix_g_and_python",
                "formulasLatex": ["E(X) = (a + b + c)/3"],
                "stepsHtml": "Áp dụng công thức với $0 < x < 1$.",
                "finalAnswerLatex": "1100",
                "diagramSvg": None,
            },
        }
        for bad_html in [
            "Revenue ($ thousands) vs Cost ($ millions).",
            "Bonus is $500 ($x = 1$) in ($ thousands).",
            "<p>$500</p><p>$900</p>",
            "Cost is $500 ($x = 1$) or $900.",
        ]:
            item = json.loads(json.dumps(base_item))
            item["questionHtml"] = bad_html
            errs = validate_question(item)
            self.assertTrue(
                any("currency" in e or "unbalanced" in e for e in errs),
                msg=f"Expected currency/math validation error for {bad_html!r}, got {errs}",
            )

        clean_item = json.loads(json.dumps(base_item))
        clean_item["questionHtml"] = wrap_currency_dollars(
            "Bonus is $500 ($x = 1$) in ($ thousands) when $0 < x < 5$."
        )
        self.assertEqual(validate_question(clean_item), [])

    def test_svg_probability_tree_reused_child_references_do_not_overlap(self):
        shared_stage2 = [
            {"label": "H", "prob": "0.5"},
            {"label": "T", "prob": "0.5"},
        ]
        branches = [
            {"label": "Coin 1: H", "prob": "0.5", "children": shared_stage2},
            {"label": "Coin 1: T", "prob": "0.5", "children": shared_stage2},
        ]
        svg = svg_probability_tree(branches)
        root = ET.fromstring(svg)
        rects = [el for el in root.iter() if el.tag.endswith("rect")]
        # 2 stage-1 nodes + 4 stage-2 leaf nodes = 6 distinct rects
        self.assertEqual(len(rects), 6)
        coords = [(el.attrib["x"], el.attrib["y"]) for el in rects]
        self.assertEqual(len(set(coords)), 6, msg=f"Overlapping node rects: {coords}")

    def test_validate_chapter_file_and_cli_all_mode(self):
        clean_svg = svg_venn_two_sets("A", "B", "0.2", "0.1", "0.3", "0.4")
        sample = [
            {
                "id": "ch05-slide-01",
                "chapter": 5,
                "source": "slide",
                "sourceLabel": "L3 Slide 12",
                "sectionTopic": "Conditional Probability",
                "isHard": True,
                "requiresExternalData": False,
                "questionHtml": "Given $P(A) = 0.4$ and $P(B \\mid A) = 0.5$, find $P(A \\cap B)$.",
                "figure": None,
                "solution": {
                    "verificationSource": "slide_and_python",
                    "formulasLatex": ["P(A \\cap B) = P(A) P(B \\mid A)"],
                    "stepsHtml": "Nhân xác suất có điều kiện: $0.4 \\times 0.5 = 0.20$.",
                    "finalAnswerLatex": "0.20",
                    "diagramSvg": clean_svg,
                },
            }
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            subj_dir = tmp_path / "data" / "statistics-for-business"
            subj_dir.mkdir(parents=True)
            (tmp_path / "data" / "subjects.json").write_text("[]", encoding="utf-8")
            (subj_dir / "meta.json").write_text('{"subjectId": "test"}', encoding="utf-8")
            ch_file = subj_dir / "ch05-probability.json"
            ch_file.write_text(json.dumps(sample, ensure_ascii=False), encoding="utf-8")

            self.assertEqual(validate_chapter_file(str(ch_file)), [])

            proc = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "validate_dataset.py"),
                    "--all",
                    "--root",
                    str(tmp_path),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr + proc.stdout)

    @unittest.skipUnless(DOANE_PDF.exists(), "Local Doane PDF required")
    def test_real_doane_ch5_and_appendix_g_extraction(self):
        exercises = extract_chapter_exercises(str(DOANE_PDF), 5, 230, 234)
        self.assertGreaterEqual(len(exercises), 38)
        nums = {ex["number"] for ex in exercises}
        self.assertIn("5.57", nums)
        self.assertIn("5.96", nums)
        self.assertTrue(any(ex["isHard"] for ex in exercises))
        for ex in exercises:
            self.assertNotRegex(
                ex["text"],
                r"(?:α|µ|σ|π|λ|z|t|p|d\.f\.)\s+5\s+",
            )
            self.assertNotRegex(ex["text"], r"\bfyn\b")

        answers = extract_appendix_g_answers(str(DOANE_PDF), 5)
        self.assertIn("5.61", answers)
        self.assertIn("5.99", answers)
        self.assertIn("^3", answers["5.87"])
        self.assertGreaterEqual(len(answers), 15)

    @unittest.skipUnless(SLIDE_L3_PDF.exists(), "Local L3 slide PDF required")
    def test_real_slide_l3_extraction(self):
        slides = extract_slide_blocks(str(SLIDE_L3_PDF))
        self.assertGreater(len(slides), 10)
        first = slides[0]
        self.assertIn("slideNumber", first)
        self.assertIn("text", first)
        self.assertIn("blocks", first)


if __name__ == "__main__":
    unittest.main()
