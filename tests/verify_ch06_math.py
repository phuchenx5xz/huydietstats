import json
import math
import unittest
from pathlib import Path
from scipy.stats import binom, geom, hypergeom, poisson

from scripts.validate_dataset import validate_chapter_file

CH06_PATH = Path("data/statistics-for-business/ch06-discrete.json")


class VerifyCh06MathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = json.loads(CH06_PATH.read_text(encoding="utf-8"))
        cls.by_id = {x["id"]: x for x in cls.items}

    def test_schema_and_coverage(self):
        self.assertEqual(validate_chapter_file(str(CH06_PATH)), [])
        doane = [x for x in self.items if x["source"] == "doane"]
        slides = [x for x in self.items if x["source"] == "slide"]
        self.assertEqual(len(doane), 50)
        self.assertGreaterEqual(len(slides), 10)
        for num in range(62, 112):
            self.assertIn(f"ch06-doane-6.{num}", self.by_id)

    def test_key_calculations(self):
        self.assertIn("1,370", self.by_id["ch06-doane-6.62"]["solution"]["finalAnswerLatex"])
        self.assertIn("n = 13", self.by_id["ch06-doane-6.77"]["solution"]["finalAnswerLatex"])
        self.assertIn(f"{poisson.sf(0, 0.0377*120):.4f}", self.by_id["ch06-doane-6.89"]["solution"]["finalAnswerLatex"])
        self.assertIn(f"{geom.cdf(6, 0.25):.4f}", self.by_id["ch06-doane-6.99"]["solution"]["finalAnswerLatex"])
        self.assertIn(f"{math.sqrt(1800):.2f}", self.by_id["ch06-doane-6.111"]["solution"]["finalAnswerLatex"])
        self.assertIn(f"{binom.cdf(1, 7, 0.1):.4f}", self.by_id["ch06-slide-L4-binomial-hamming-code"]["solution"]["finalAnswerLatex"])
        self.assertIn(f"{hypergeom.pmf(7, 40, 32, 7):.4f}", self.by_id["ch06-slide-L4-hypergeom-emissions"]["solution"]["finalAnswerLatex"])
        self.assertIn(f"{hypergeom.pmf(0, 40, 8, 5):.4f}", self.by_id["ch06-slide-L4-hypergeom-hiv"]["solution"]["finalAnswerLatex"])


if __name__ == "__main__":
    unittest.main()
