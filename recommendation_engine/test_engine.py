"""Unit tests for the recommendation engine. Run: python -m unittest discover recommendation_engine"""
import json
import tempfile
import unittest
from pathlib import Path

from engine import DEFAULT_JSON, RecommendationEngine, normalize_name

# The 24 classes the notebook trains (Section 8). Every one must have a recommendation.
PROJECT_CLASSES = [
    "Plastic bottle", "Glass bottle & jar", "Aluminium can", "Steel can", "Plastic cap & lid",
    "Other metal", "Pop tab", "Cardboard", "Drink carton", "Paper", "Tissue", "Paper cup",
    "Plastic cup", "Styrofoam", "Plastic bag & film", "Plastic wrapper", "Plastic container", "Straw",
    "Other plastic", "Cigarette", "Broken glass", "Aluminium foil", "Rope & string", "Other litter",
]


class NormalizeTests(unittest.TestCase):
    def test_punctuation_and_case(self):
        self.assertEqual(normalize_name("Plastic_Bottle"), "plastic bottle")
        self.assertEqual(normalize_name("Glass bottle & jar"), "glass bottle and jar")
        self.assertEqual(normalize_name("  Pop-tab "), "pop tab")


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = RecommendationEngine()

    def test_all_project_classes_supported(self):
        supported, unsupported = self.engine.check_model_classes(PROJECT_CLASSES)
        self.assertEqual(unsupported, [])
        self.assertEqual(len(supported), len(PROJECT_CLASSES))

    def test_aliases_and_plurals(self):
        self.assertEqual(self.engine.find("plastic bottles").key, "plastic_bottle")
        self.assertEqual(self.engine.find("Clothes").key, "textile")
        self.assertEqual(self.engine.find("Biodegradable").key, "food_waste")
        self.assertEqual(self.engine.find("Can").key, "metal_general")

    def test_unknown_class(self):
        self.assertIsNone(self.engine.find("spaceship"))
        report = self.engine.report(["spaceship"])
        self.assertIn("No recommendation", report)

    def test_summary_counts_and_order(self):
        summary = self.engine.summarize(["Cigarette", "Plastic bottle", "Cigarette", "Paper"])
        self.assertEqual([(s.class_name, s.count) for s in summary],
                         [("Cigarette", 2), ("Paper", 1), ("Plastic bottle", 1)])
        self.assertTrue(all(s.recommendation is not None for s in summary))

    def test_report_format(self):
        report = self.engine.report(["Plastic bottle", "Plastic bottle", "Aluminium can"])
        self.assertIn("Detected objects:", report)
        self.assertIn("Plastic bottle - 2 objects", report)
        self.assertIn("Total objects detected: 3", report)

    def test_every_category_has_options(self):
        data = json.loads(Path(DEFAULT_JSON).read_text(encoding="utf-8"))
        for category in data["categories"]:
            with self.subTest(category=category["key"]):
                options = category["reuse"] + category["upcycling"] + category["industrial_recycling"]
                self.assertTrue(options or category["recyclability"] in ("unknown", "hazardous"))


class ValidationTests(unittest.TestCase):
    def _engine_with(self, categories):
        data = json.loads(Path(DEFAULT_JSON).read_text(encoding="utf-8"))
        data["categories"] = categories
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(data, f)
        self.addCleanup(Path(f.name).unlink)
        return RecommendationEngine(f.name)

    def _category(self, key, aliases=()):
        return {"key": key, "display_name": key.title(), "material": "x", "aliases": list(aliases),
                "recyclability": "limited", "reuse": [], "upcycling": [], "industrial_recycling": [],
                "new_products": [], "special_requirements": []}

    def test_duplicate_alias_rejected(self):
        with self.assertRaises(ValueError):
            self._engine_with([self._category("a", ["shared"]), self._category("b", ["shared"])])

    def test_unknown_level_rejected(self):
        bad = self._category("a")
        bad["recyclability"] = "sometimes"
        with self.assertRaises(ValueError):
            self._engine_with([bad])


if __name__ == "__main__":
    unittest.main()
