import json
import math
import unittest
from pathlib import Path
from scipy.stats import expon, norm

from scripts.validate_dataset import validate_chapter_file

CH07_PATH = Path("data/statistics-for-business/ch07-continuous.json")


class VerifyCh07MathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = json.loads(CH07_PATH.read_text(encoding="utf-8"))
        cls.by_id = {x["id"]: x for x in cls.items}

    def test_schema_and_coverage(self):
        self.assertEqual(validate_chapter_file(str(CH07_PATH)), [])
        doane = [x for x in self.items if x["source"] == "doane"]
        slides = [x for x in self.items if x["source"] == "slide"]
        self.assertEqual(len(doane), 48)
        self.assertGreaterEqual(len(slides), 8)
        for num in range(65, 113):
            self.assertIn(f"ch07-doane-7.{num}", self.by_id)

    def test_key_calculations(self):
        self.assertIn(f"{norm.ppf(0.20, 12.5, 1.2):.2f}", self.by_id["ch07-doane-7.93"]["solution"]["finalAnswerLatex"])
        self.assertIn(f"{norm.cdf(19.5, 25, math.sqrt(18.75)):.4f}", self.by_id["ch07-doane-7.97"]["solution"]["finalAnswerLatex"])
        self.assertIn(f"{expon.sf(100000, scale=70000):.4f}", self.by_id["ch07-doane-7.103"]["solution"]["finalAnswerLatex"])
        self.assertIn("0.3045", self.by_id["ch07-doane-7.107"]["solution"]["finalAnswerLatex"])
        self.assertIn("0.8136", self.by_id["ch07-doane-7.109"]["solution"]["finalAnswerLatex"])
        self.assertIn(f"{norm.ppf(0.95, 15, 6):.2f}", self.by_id["ch07-slide-L4-normal-vnvc-reorder"]["solution"]["finalAnswerLatex"])
        self.assertIn(f"{expon.ppf(0.30, scale=7.5):.2f}", self.by_id["ch07-slide-L4-expon-plx-manulife-gps"]["solution"]["finalAnswerLatex"])
        self.assertIn(f"{norm.sf(3, 0, math.sqrt(2)*3.25):.4f}", self.by_id["ch07-slide-L4-transform-linear-la-rain"]["solution"]["finalAnswerLatex"])


if __name__ == "__main__":
    unittest.main()
