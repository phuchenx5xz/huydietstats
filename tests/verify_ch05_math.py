import itertools
import json
import math
import unittest
from pathlib import Path

from scripts.validate_dataset import validate_chapter_file

CH05_PATH = Path("data/statistics-for-business/ch05-probability.json")


class VerifyCh05MathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = json.loads(CH05_PATH.read_text(encoding="utf-8"))
        cls.by_id = {x["id"]: x for x in cls.items}

    def test_schema_and_coverage(self):
        self.assertEqual(validate_chapter_file(str(CH05_PATH)), [])
        doane = [x for x in self.items if x["source"] == "doane"]
        slides = [x for x in self.items if x["source"] == "slide"]
        self.assertEqual(len(doane), 43)
        self.assertGreaterEqual(len(slides), 12)
        for num in range(57, 100):
            self.assertIn(f"ch05-doane-5.{num}", self.by_id)

    def test_key_calculations(self):
        # 5.79 MBA 7C3 = 35
        self.assertIn("35", self.by_id["ch05-doane-5.79"]["solution"]["finalAnswerLatex"])
        # 5.88 servers: 3 and 5
        self.assertIn("n = 3", self.by_id["ch05-doane-5.88"]["solution"]["finalAnswerLatex"])
        self.assertIn("n = 5", self.by_id["ch05-doane-5.88"]["solution"]["finalAnswerLatex"])
        # 5.92 birthday thresholds: 23 and 32
        self.assertIn("n = 23", self.by_id["ch05-doane-5.92"]["solution"]["finalAnswerLatex"])
        self.assertIn("n = 32", self.by_id["ch05-doane-5.92"]["solution"]["finalAnswerLatex"])
        # 5.97 ovarian cancer Bayes
        p_c = (1 / 2500) / ((1 / 2500) + 0.05 * (2499 / 2500))
        self.assertIn(f"{p_c:.5f}", self.by_id["ch05-doane-5.97"]["solution"]["finalAnswerLatex"])
        # 5.99 drug test Bayes = 0.20
        self.assertIn("0.20", self.by_id["ch05-doane-5.99"]["solution"]["finalAnswerLatex"])
        # Slide L3 HPG Bayes: 0.8571 and 0.2727
        hpg = self.by_id["ch05-slide-L3-bayes-hpg-steel"]["solution"]["finalAnswerLatex"]
        self.assertIn("0.8571", hpg)
        self.assertIn("0.2727", hpg)
        # Slide L3 Bài Cào exact enumeration
        deck = [(r, s) for s in range(4) for r in range(1, 14)]
        ba_tay = sum(1 for h in itertools.combinations(deck, 3) if all(r >= 11 for r, _ in h))
        chin_nut = sum(
            1 for h in itertools.combinations(deck, 3)
            if not all(r >= 11 for r, _ in h) and sum(10 if r >= 11 else r for r, _ in h) % 10 == 9
        )
        total = math.comb(52, 3)
        bc = self.by_id["ch05-slide-L3-ex-bai-cao"]["solution"]["finalAnswerLatex"]
        self.assertIn(f"{chin_nut/total:.4f}", bc)
        self.assertIn(f"{ba_tay/total:.4f}", bc)


if __name__ == "__main__":
    unittest.main()
