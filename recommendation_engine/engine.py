"""Recycling recommendation engine.

Maps detected class names to reuse, upcycling and recycling options stored in
recommendations.json. Only the Python standard library is used, so the same
file runs in Google Colab and on any computer.

Example:
    engine = RecommendationEngine()
    print(engine.report(["Plastic bottle", "Plastic bottle", "Cardboard"]))
"""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Optional

DEFAULT_JSON = Path(__file__).with_name("recommendations.json")


def normalize_name(name: str) -> str:
    """Lower-case a class name and drop punctuation: 'Plastic_Bottle' -> 'plastic bottle'."""
    text = str(name).lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _name_variants(name: str) -> list[str]:
    """The normalized name plus its singular/plural form."""
    base = normalize_name(name)
    variants = [base]
    if base.endswith("es"):
        variants.append(base[:-2])
    if base.endswith("s"):
        variants.append(base[:-1])
    else:
        variants.append(base + "s")
    return variants


@dataclass(frozen=True)
class Recommendation:
    key: str
    display_name: str
    material: str
    recyclability: str
    recyclability_label: str
    reuse: list[str] = field(default_factory=list)
    upcycling: list[str] = field(default_factory=list)
    industrial_recycling: list[str] = field(default_factory=list)
    new_products: list[str] = field(default_factory=list)
    special_requirements: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class CategorySummary:
    class_name: str
    count: int
    recommendation: Optional[Recommendation]


class RecommendationEngine:
    """Looks up recycling recommendations by detected class name."""

    REQUIRED_FIELDS = (
        "key", "display_name", "material", "aliases", "recyclability", "reuse",
        "upcycling", "industrial_recycling", "new_products", "special_requirements",
    )

    def __init__(self, json_path: str | Path = DEFAULT_JSON):
        self.json_path = Path(json_path)
        with self.json_path.open(encoding="utf-8") as f:
            data = json.load(f)
        self.levels: dict[str, str] = data["recyclability_levels"]
        self.categories: dict[str, Recommendation] = {}
        self._index: dict[str, str] = {}
        for raw in data["categories"]:
            self._add_category(raw)

    def _add_category(self, raw: dict) -> None:
        missing = [k for k in self.REQUIRED_FIELDS if k not in raw]
        if missing:
            raise ValueError(f"Category {raw.get('key', '?')} is missing fields: {missing}")
        if raw["recyclability"] not in self.levels:
            raise ValueError(f"Category {raw['key']} has unknown recyclability '{raw['recyclability']}'")
        if raw["key"] in self.categories:
            raise ValueError(f"Duplicate category key: {raw['key']}")
        rec = Recommendation(
            key=raw["key"],
            display_name=raw["display_name"],
            material=raw["material"],
            recyclability=raw["recyclability"],
            recyclability_label=self.levels[raw["recyclability"]],
            reuse=list(raw["reuse"]),
            upcycling=list(raw["upcycling"]),
            industrial_recycling=list(raw["industrial_recycling"]),
            new_products=list(raw["new_products"]),
            special_requirements=list(raw["special_requirements"]),
        )
        self.categories[rec.key] = rec
        for name in [rec.key, rec.display_name, *raw["aliases"]]:
            norm = normalize_name(name)
            owner = self._index.get(norm)
            if owner is not None and owner != rec.key:
                raise ValueError(f"Alias '{name}' is used by both '{owner}' and '{rec.key}'")
            self._index[norm] = rec.key

    def find(self, class_name: str) -> Optional[Recommendation]:
        """Return the recommendation for a class name, or None when it is not supported."""
        for variant in _name_variants(class_name):
            key = self._index.get(variant)
            if key is not None:
                return self.categories[key]
        return None

    def check_model_classes(self, class_names: Iterable[str]) -> tuple[list[str], list[str]]:
        """Split a model's class names into (supported, unsupported)."""
        supported, unsupported = [], []
        for name in class_names:
            (supported if self.find(name) else unsupported).append(name)
        return supported, unsupported

    def summarize(self, detected_class_names: Iterable[str]) -> list[CategorySummary]:
        """Count detections per class and attach one recommendation per class."""
        counts = Counter(detected_class_names)
        ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        return [CategorySummary(name, count, self.find(name)) for name, count in ordered]

    def report(self, detected_class_names: Iterable[str]) -> str:
        """Plain-text report: counts per class, then recommendations per class."""
        summary = self.summarize(detected_class_names)
        if not summary:
            return "No objects detected."
        total = sum(item.count for item in summary)
        lines = ["Detected objects:"]
        for item in summary:
            lines.append(f"  {item.class_name} - {item.count} object{'s' if item.count != 1 else ''}")
        lines.append(f"Total objects detected: {total}")
        for item in summary:
            lines.append("")
            lines.append(f"=== {item.class_name} ({item.count}) ===")
            rec = item.recommendation
            if rec is None:
                lines.append("  No recommendation: this class is not in the recommendation database.")
                continue
            lines.append(f"  Material: {rec.material}")
            lines.append(f"  Recyclability: {rec.recyclability_label}")
            for title, values in (
                ("Reuse", rec.reuse),
                ("Upcycling", rec.upcycling),
                ("Industrial recycling", rec.industrial_recycling),
                ("New products", rec.new_products),
                ("Special requirements", rec.special_requirements),
            ):
                if values:
                    lines.append(f"  {title}:")
                    lines.extend(f"    - {value}" for value in values)
        return "\n".join(lines)


if __name__ == "__main__":
    engine = RecommendationEngine()
    print(engine.report(["Plastic bottle", "Plastic bottle", "Aluminium can", "Cardboard", "Glass bottle & jar", "Plastic bag & film"]))
