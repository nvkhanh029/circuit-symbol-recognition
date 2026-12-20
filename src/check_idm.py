"""Check the IDM features (task S1 of the trained classifier brief).

Builds three drawings by hand (a horizontal line, a vertical line and a
single point), computes their 720 features with blur sigma 1 and prints the
sum of each of the five 12 x 12 images, with the "done when" checks.

Usage, from the repository folder:
    python src/check_idm.py
"""

from __future__ import annotations

import numpy as np

import idm_features

CHECK_SIGMA = 1.0  # grid cells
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
    print(f"Hand-made drawings, blur sigma {CHECK_SIGMA}")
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


def main() -> None:
    passed = check_hand_drawings()
    print(f"Result: {'all checks passed' if passed else 'SOME CHECKS FAILED'}")


if __name__ == "__main__":
    main()
