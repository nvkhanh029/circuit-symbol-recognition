"""Check the Python port of $P against the official JavaScript code.

The official ``pdollar.js`` (downloaded from the official $P page) is run
unchanged in Node.js. Both versions get the same 55 templates (5 drawings per
symbol from P1) and the same 30 drawings from P2 (at least 2 per symbol), and
must return the same label with scores that differ by less than 0.000001.

Put the official file at ``data/pdollar.js`` (``data/`` is ignored by Git) or
give its path with ``--official``. Run from the repository folder:

    python src/compare_dollar_p.py
    python src/compare_dollar_p.py --official /path/to/pdollar.js

Drawings are read only through ``src/load_data.py``. Only P1 and P2 are used.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

import dollar_p
import load_data

DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data"
TEMPLATES_PER_LABEL = 5
INPUTS_TOTAL = 30
INPUTS_MIN_PER_LABEL = 2

# Node.js driver. It loads the official file unchanged, adds the templates and
# recognizes the inputs. Arguments: input JSON, official pdollar.js path.
NODE_DRIVER = r"""
const fs = require("fs");
const vm = require("vm");

const inputPath = process.argv[2];
const officialPath = process.argv[3];
const data = JSON.parse(fs.readFileSync(inputPath, "utf8"));

vm.runInThisContext(fs.readFileSync(officialPath, "utf8"), { filename: officialPath });
if (typeof PDollarRecognizer !== "function") {
  throw new Error("PDollarRecognizer not found in " + officialPath);
}

const recognizer = new PDollarRecognizer();
recognizer.PointClouds = [];  // the 16 example gestures are not needed

const toPoints = (raw) => raw.map(([x, y, id]) => new Point(x, y, id));
for (const template of data.templates) {
  recognizer.AddGesture(template.label, toPoints(template.points));
}

const results = data.inputs.map((item) => {
  const result = recognizer.Recognize(toPoints(item.points));
  return { label: result.Name, score: result.Score };
});
process.stdout.write(JSON.stringify(results));
"""


def load_cleaned(folder: Path) -> list[dict]:
    """Read every round folder (or a flat folder) through load_data and clean."""
    subfolders = sorted(p for p in folder.iterdir() if p.is_dir() and list(p.glob(load_data.FILE_PATTERN)))
    raw: list[dict] = []
    if subfolders:
        for subfolder in subfolders:
            raw += load_data.read_files(subfolder)
    else:
        raw += load_data.read_files(folder)
    kept, _, _ = load_data.clean(raw)
    return kept


def pick_templates(drawings: list[dict], per_label: int) -> list[dict]:
    """The first ``per_label`` drawings of each label, sorted by drawing id."""
    by_label: dict[str, list[dict]] = defaultdict(list)
    for drawing in drawings:
        by_label[drawing["label"]].append(drawing)
    chosen: list[dict] = []
    for label in sorted(by_label):
        chosen += sorted(by_label[label], key=lambda d: d["id"])[:per_label]
    return chosen


def pick_inputs(drawings: list[dict], total: int, min_per_label: int) -> list[dict]:
    """A fixed set of drawings: first ``min_per_label`` per label, then more
    labels in turn until ``total`` is reached."""
    by_label: dict[str, list[dict]] = defaultdict(list)
    for drawing in drawings:
        by_label[drawing["label"]].append(drawing)
    ordered = {label: sorted(by_label[label], key=lambda d: d["id"]) for label in sorted(by_label)}

    chosen: list[dict] = []
    for label in ordered:
        chosen += ordered[label][:min_per_label]

    index = min_per_label
    while len(chosen) < total:
        added = False
        for label in ordered:
            if len(chosen) >= total:
                break
            if index < len(ordered[label]):
                chosen.append(ordered[label][index])
                added = True
        if not added:
            break
        index += 1
    return chosen


def drawing_points(drawing: dict) -> list[list[float]]:
    """Flat [x, y, stroke id] points of a cleaned drawing."""
    points: list[list[float]] = []
    for stroke_id, stroke in enumerate(drawing["strokes"], start=1):
        for point in stroke["points"]:
            points.append([float(point[0]), float(point[1]), stroke_id])
    return points


def run_official(driver_path: Path, input_path: Path, official_path: Path) -> list[dict]:
    completed = subprocess.run(
        ["node", str(driver_path), str(input_path), str(official_path)],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(completed.stdout)


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare the Python $P port with the official JavaScript code.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="folder with the JSON files (default: data/)")
    parser.add_argument("--official", type=Path, default=DEFAULT_DATA / "pdollar.js",
                        help="official pdollar.js (default: data/pdollar.js)")
    args = parser.parse_args()

    if not args.official.is_file():
        raise SystemExit(f"Official file not found: {args.official}")

    drawings = load_cleaned(args.data)
    templates = pick_templates([d for d in drawings if d["person"] == "P1"], TEMPLATES_PER_LABEL)
    inputs = pick_inputs([d for d in drawings if d["person"] == "P2"], INPUTS_TOTAL, INPUTS_MIN_PER_LABEL)

    data = {
        "templates": [{"label": d["label"], "points": drawing_points(d)} for d in templates],
        "inputs": [{"id": d["id"], "label": d["label"], "points": drawing_points(d)} for d in inputs],
    }

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        input_path = tmp_path / "input.json"
        driver_path = tmp_path / "driver.js"
        input_path.write_text(json.dumps(data), encoding="utf-8")
        driver_path.write_text(NODE_DRIVER, encoding="utf-8")
        official_results = run_official(driver_path, input_path, args.official)

    recognizer = dollar_p.PDollarRecognizer(num_points=32)
    for template in data["templates"]:
        recognizer.add_gesture(
            template["label"],
            [dollar_p.Point(x, y, int(stroke_id)) for x, y, stroke_id in template["points"]],
        )

    print(f"Official file: {args.official}")
    print(f"  sha256 {hashlib.sha256(args.official.read_bytes()).hexdigest()}")
    print(f"Templates: {len(templates)} (P1)")
    print(f"Inputs: {len(inputs)} (P2)")
    print()
    print(f"{'input':<12} {'true label':<18} {'official':<18} {'python':<18} {'score diff':>10}  same")
    print("-" * 88)

    same_labels = 0
    max_diff = 0.0
    for item, official in zip(data["inputs"], official_results):
        result = recognizer.recognize_points(
            [dollar_p.Point(x, y, int(stroke_id)) for x, y, stroke_id in item["points"]]
        )
        diff = abs(result.score - official["score"])
        max_diff = max(max_diff, diff)
        same = result.name == official["label"]
        same_labels += same
        print(f"{item['id']:<12} {item['label']:<18} {official['label']:<18} {result.name:<18} {diff:>10.9f}  {'yes' if same else 'NO'}")

    print()
    print(f"Same label: {same_labels} / {len(inputs)}")
    print(f"Largest score difference: {max_diff:.9f}")
    passed = same_labels == len(inputs) and max_diff < 0.000001
    print("Check passed." if passed else "CHECK FAILED.")
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
