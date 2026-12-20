import json
import math
import unittest
from pathlib import Path
from scipy.stats import chi2, norm, t as t_dist

from scripts.validate_dataset import validate_chapter_file

CH08_PATH = Path("data/statistics-for-business/ch08-sampling-est.json")


class VerifyCh08MathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = json.loads(CH08_PATH.read_text(encoding="utf-8"))
        cls.by_id = {x["id"]: x for x in cls.items}

    def test_schema_and_coverage(self):
        self.assertEqual(validate_chapter_file(str(CH08_PATH)), [])
        doane = [x for x in self.items if x["source"] == "doane"]
        slides = [x for x in self.items if x["source"] == "slide"]
        self.assertEqual(len(doane), 38)
        self.assertGreaterEqual(len(slides), 7)
        for num in range(60, 98):
            self.assertIn(f"ch08-doane-8.{num}", self.by_id)

    def test_key_calculations(self):
        self.assertIn("0.9333", self.by_id["ch08-doane-8.65"]["solution"]["finalAnswerLatex"])
        self.assertIn("4.38", self.by_id["ch08-doane-8.73"]["solution"]["finalAnswerLatex"])
        self.assertIn("6.80", self.by_id["ch08-doane-8.73"]["solution"]["finalAnswerLatex"])
        self.assertIn("136", self.by_id["ch08-doane-8.79"]["solution"]["finalAnswerLatex"])
        self.assertIn("0.0044", self.by_id["ch08-doane-8.89"]["solution"]["finalAnswerLatex"])
        self.assertIn("385", self.by_id["ch08-doane-8.93"]["solution"]["finalAnswerLatex"])
        self.assertIn("1537", self.by_id["ch08-doane-8.93"]["solution"]["finalAnswerLatex"])
        piz_lo = 39 * 12.50 / chi2.ppf(0.975, 39)
        self.assertIn(f"{piz_lo:.2f}", self.by_id["ch08-slide-L5-ci-variance-pizza"]["solution"]["finalAnswerLatex"])
        self.assertIn("2,401", self.by_id["ch08-slide-L5-sample-size-onions-atm"]["solution"]["finalAnswerLatex"])


if __name__ == "__main__":
    unittest.main()
