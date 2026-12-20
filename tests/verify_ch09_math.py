import json
import subprocess
import unittest
from pathlib import Path
from scipy.stats import binom, chi2, norm

from scripts.validate_dataset import validate_chapter_file

CH09_PATH = Path("data/statistics-for-business/ch09-htest-one.json")


class VerifyCh09MathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = json.loads(CH09_PATH.read_text(encoding="utf-8"))
        cls.by_id = {x["id"]: x for x in cls.items}

    def test_schema_and_coverage(self):
        self.assertEqual(validate_chapter_file(str(CH09_PATH)), [])
        doane = [x for x in self.items if x["source"] == "doane"]
        slides = [x for x in self.items if x["source"] == "slide"]
        self.assertEqual(len(doane), 44)
        self.assertGreaterEqual(len(slides), 7)
        for num in range(66, 110):
            self.assertIn(f"ch09-doane-9.{num}", self.by_id)

    def test_key_calculations(self):
        self.assertIn("2.545", self.by_id["ch09-doane-9.77"]["solution"]["finalAnswerLatex"])
        self.assertIn("0.0258", self.by_id["ch09-doane-9.87"]["solution"]["finalAnswerLatex"])
        self.assertIn("0.098", self.by_id["ch09-doane-9.88"]["solution"]["finalAnswerLatex"])
        self.assertIn("0.0794", self.by_id["ch09-doane-9.101"]["solution"]["finalAnswerLatex"])
        self.assertIn("0.5087", self.by_id["ch09-doane-9.107"]["solution"]["finalAnswerLatex"])
        self.assertIn("131.04", self.by_id["ch09-doane-9.109"]["solution"]["finalAnswerLatex"])
        self.assertIn("12.77", self.by_id["ch09-doane-9.109"]["solution"]["finalAnswerLatex"])
        self.assertIn("Fail to reject", self.by_id["ch09-slide-L6-chi2-variance-assembly"]["solution"]["finalAnswerLatex"])
        xc = 12000 - norm.ppf(0.95) * 100
        self.assertIn(f"{norm.cdf(xc, 11900, 100):.4f}", self.by_id["ch09-slide-L6-power-pvc-pipe"]["solution"]["finalAnswerLatex"])

    def test_repo_ready_for_github_pages(self):
        out = subprocess.check_output(["git", "ls-files", "*.pdf"], text=True).strip()
        self.assertEqual(out, "", "No PDF files may be tracked in git for GitHub Pages")
        self.assertTrue(Path(".nojekyll").exists())


if __name__ == "__main__":
    unittest.main()
