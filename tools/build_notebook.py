"""Build notebooks/Waste_Detection_and_Recycling.ipynb from notebook_src/notebook.src.

The source file holds cells separated by lines that start with '#%% md' or '#%% code'.
Placeholders {{RECOMMENDATIONS_JSON}} and {{ENGINE_PY}} are replaced with the files in
recommendation_engine/, so the notebook is self-contained.

Checks run on every build (standard library only):
  * every code cell is valid Python once IPython magics ('!' and '%' lines) are blanked
  * the embedded engine files cannot break the r'''...''' strings that hold them
  * the class mapping covers all TACO categories (when an annotations.json path is given)
  * every project class has a recommendation entry

Usage:  python tools/build_notebook.py [path/to/taco/annotations.json]
"""

from __future__ import annotations

import ast
import json
import re
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "notebook_src" / "notebook.src"
OUT = ROOT / "notebooks" / "Waste_Detection_and_Recycling.ipynb"
ENGINE_DIR = ROOT / "recommendation_engine"

sys.path.insert(0, str(ENGINE_DIR))
from engine import RecommendationEngine  # noqa: E402


def parse_cells(text: str) -> list[tuple[str, str]]:
    cells, kind, lines = [], None, []
    for line in text.splitlines():
        marker = re.match(r"^#%% (md|code)\s*$", line)
        if marker:
            if kind is not None:
                cells.append((kind, "\n".join(lines).strip("\n")))
            kind, lines = marker.group(1), []
        else:
            lines.append(line)
    if kind is not None:
        cells.append((kind, "\n".join(lines).strip("\n")))
    return cells


def blank_magics(code: str) -> str:
    """Replace IPython-only lines with 'pass' (same indentation) so ast can parse the cell."""
    out = []
    for line in code.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("!", "%")):
            out.append(line[: len(line) - len(stripped)] + "pass")
        else:
            out.append(line)
    return "\n".join(out)


def find_literal(cells: list[tuple[str, str]], name: str):
    for kind, source in cells:
        if kind != "code":
            continue
        tree = ast.parse(blank_magics(source))
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
                return ast.literal_eval(node.value)
    raise LookupError(name)


def main() -> None:
    json_text = (ENGINE_DIR / "recommendations.json").read_text(encoding="utf-8").rstrip("\n")
    engine_text = (ENGINE_DIR / "engine.py").read_text(encoding="utf-8").rstrip("\n")
    json.loads(json_text)
    for name, text in (("recommendations.json", json_text), ("engine.py", engine_text)):
        if "'''" in text or text.endswith("\\"):
            sys.exit(f"{name} cannot be embedded in r'''...''' (contains ''' or ends with a backslash)")

    cells = parse_cells(SRC.read_text(encoding="utf-8"))
    errors = []
    for index, (kind, source) in enumerate(cells):
        if kind == "code":
            try:
                compile(blank_magics(source), f"cell {index}", "exec")
            except SyntaxError as error:
                errors.append(f"cell {index}: {error}")
    if errors:
        sys.exit("Syntax errors:\n" + "\n".join(errors))

    # Class mapping and recommendation checks
    mapping = find_literal(cells, "TACO_TO_PROJECT")
    classes = find_literal(cells, "PROJECT_CLASSES")
    unknown_targets = sorted(set(mapping.values()) - set(classes))
    if unknown_targets:
        sys.exit(f"Mapping targets that are not classes: {unknown_targets}")
    if len(set(classes)) != len(classes):
        sys.exit("PROJECT_CLASSES has duplicates")
    engine = RecommendationEngine(ENGINE_DIR / "recommendations.json")
    _, unsupported = engine.check_model_classes(classes)
    if unsupported:
        sys.exit(f"Classes without a recommendation entry: {unsupported}")
    if len(sys.argv) > 1:
        coco = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        taco_names = {c["name"] for c in coco["categories"]}
        missing = sorted(taco_names - set(mapping))
        extra = sorted(set(mapping) - taco_names)
        if missing or extra:
            sys.exit(f"Mapping mismatch. Missing: {missing}. Not in TACO: {extra}")
        print(f"Mapping covers all {len(taco_names)} TACO categories")

    nb_cells = []
    for kind, source in cells:
        source = source.replace("{{RECOMMENDATIONS_JSON}}", json_text).replace("{{ENGINE_PY}}", engine_text)
        cell = {"cell_type": "markdown" if kind == "md" else "code", "id": uuid.uuid5(
            uuid.NAMESPACE_URL, f"waste-notebook/{len(nb_cells)}").hex[:12], "metadata": {},
                "source": source.splitlines(keepends=True)}
        if kind == "code":
            cell.update({"execution_count": None, "outputs": []})
        nb_cells.append(cell)
    leftover = [p for p in ("{{RECOMMENDATIONS_JSON}}", "{{ENGINE_PY}}") if p in json.dumps(nb_cells)]
    if leftover:
        sys.exit(f"Placeholders were not replaced: {leftover}")
    notebook = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "accelerator": "GPU",
            "colab": {"gpuType": "T4", "provenance": [], "toc_visible": True,
                      "name": "Waste_Detection_and_Recycling.ipynb"},
            "kernelspec": {"display_name": "Python 3", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "cells": nb_cells,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    n_code = sum(1 for k, _ in cells if k == "code")
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(cells)} cells ({n_code} code, {len(cells) - n_code} markdown), "
          f"{len(classes)} classes, all with recommendations")


if __name__ == "__main__":
    main()
