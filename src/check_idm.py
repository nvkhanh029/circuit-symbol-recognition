"""Check the IDM features (task S1 of the trained classifier brief).

Part 1 builds three drawings by hand (a horizontal line, a vertical line and a
single point), computes their 720 features with blur sigma 1 and prints the
sum of each of the five 12 x 12 images, with the "done when" checks.

Part 2 reports, for each label, the smallest standard deviation of x and of y
of the resampled points over the training drawings (P1-P5), in canvas pixels,
and the number of training drawings with a standard deviation below 5 pixels.
Only the training people are read; P6 and P7 are never used here.

Usage, from the repository folder (the JSON files are in ``data/``):
    python src/check_idm.py
    python src/check_idm.py path/to/data
"""

from __future__ import annotations

import argparse
from collections import defaultdict

import numpy as np

import idm_features
import load_data

TRAINING_PEOPLE = ("P1", "P2", "P3", "P4", "P5")
CHECK_SIGMA = 1.0  # grid cells
LOW_STD = 5.0  # pixels; below this a grid cell may get no point (brief, section 4)
IMAGE_NAMES = ("0 deg", "45 deg", "90 deg", "135 deg", "endpoint")


def hand_drawing(points: list[tuple[float, float]]) -> dict:
    """A drawing with one stroke, in the format load_data returns."""
    return {"strokes": [{"device": "mouse", "points": [[x, y, t] for t, (x, y) in enumerate(points)]}]}


def image_sums(features: np.ndarray) -> list[float]:
    """Sum of each of the five 12 x 12 images."""
    return [float(image.sum()) for image in features.reshape(5, 144)]


def check(name: str, passed: bool) -> bool:
    print(f"  [{'PASS' if passed else 'FAIL'}] {name}")
    return passed


def check_hand_drawings() -> bool:
    drawings = {
        "horizontal line": hand_drawing([(100.0, 200.0), (300.0, 200.0)]),
        "vertical line": hand_drawing([(200.0, 100.0), (200.0, 300.0)]),
        "single point": hand_drawing([(200.0, 200.0)]),
    }
    print(f"Part 1: hand-made drawings, blur sigma {CHECK_SIGMA}")
    print(f"{'drawing':<16}" + "".join(f"{n:>10}" for n in IMAGE_NAMES))
    sums = {}
    all_passed = True
    for name, drawing in drawings.items():
        features = idm_features.idm_features(drawing, CHECK_SIGMA)
        sums[name] = image_sums(features)
        print(f"{name:<16}" + "".join(f"{s:>10.3f}" for s in sums[name]))
        all_passed &= check(f"{name}: {features.size} values, all between 0 and 1",
                            features.size == idm_features.N_FEATURES
                            and bool(np.all((features >= 0) & (features <= 1))))

    h, v, p = sums["horizontal line"], sums["vertical line"], sums["single point"]
    all_passed &= check("horizontal line: 0 deg image has the largest sum", h[0] == max(h))
    all_passed &= check("horizontal line: 90 deg image is 0", h[2] == 0)
    all_passed &= check("horizontal line: endpoint image is not 0", h[4] > 0)
    all_passed &= check("vertical line: 90 deg image has the largest sum", v[2] == max(v))
    all_passed &= check("vertical line: 0 deg image is 0", v[0] == 0)
    all_passed &= check("single point: the four orientation images are 0", p[:4] == [0, 0, 0, 0])
    all_passed &= check("single point: endpoint image is not 0", p[4] > 0)
    return all_passed


def report_standard_deviations(folder) -> None:
    drawings = [d for d in load_data.load_dataset(folder) if d["person"] in TRAINING_PEOPLE]
    found = sorted({d["person"] for d in drawings})
    print(f"\nPart 2: standard deviations of the resampled points, training drawings")
    print(f"People found: {', '.join(found)}; drawings: {len(drawings)}")
    missing = sorted(set(TRAINING_PEOPLE) - set(found))
    if missing:
        print(f"Warning: no drawings for {', '.join(missing)}; the table is incomplete")

    smallest = defaultdict(lambda: [float("inf"), float("inf")])
    low = defaultdict(lambda: [0, 0, 0])  # x below, y below, x or y below
    counts = defaultdict(int)
    for drawing in drawings:
        points = np.array([p for s in idm_features.resampled_strokes(drawing) for p in s])
        std_x, std_y = points.std(axis=0)
        label = drawing["label"]
        counts[label] += 1
        smallest[label][0] = min(smallest[label][0], std_x)
        smallest[label][1] = min(smallest[label][1], std_y)
        low[label][0] += std_x < LOW_STD
        low[label][1] += std_y < LOW_STD
        low[label][2] += std_x < LOW_STD or std_y < LOW_STD

    print(f"{'label':<18}{'drawings':>9}{'min std x':>11}{'min std y':>11}"
          f"{'x < 5 px':>10}{'y < 5 px':>10}{'either':>8}")
    for label in sorted(counts):
        print(f"{label:<18}{counts[label]:>9}{smallest[label][0]:>11.2f}{smallest[label][1]:>11.2f}"
              f"{low[label][0]:>10}{low[label][1]:>10}{low[label][2]:>8}")
    total = [sum(low[label][k] for label in counts) for k in range(3)]
    print(f"{'all':<18}{sum(counts.values()):>9}{'':>11}{'':>11}{total[0]:>10}{total[1]:>10}{total[2]:>8}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Check the IDM features.")
    parser.add_argument("folder", nargs="?", default=load_data.DEFAULT_DATA_FOLDER,
                        help="folder that holds the downloaded JSON files (default: data/)")
    args = parser.parse_args()

    passed = check_hand_drawings()
    print(f"Part 1 result: {'all checks passed' if passed else 'SOME CHECKS FAILED'}")
    report_standard_deviations(args.folder)


if __name__ == "__main__":
    main()
