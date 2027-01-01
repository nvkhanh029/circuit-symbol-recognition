"""Accuracy for 1, 2, 3 and 4 training people (task S5 of docs/trained-classifier.md).

Each person of P1-P5 is the test person in turn. The SVM is trained on every
possible group of 1, 2, 3 and 4 of the other four people (4 + 6 + 4 + 1 = 15
groups) and tested on all drawings of the test person: 5 x 15 = 75 runs.
A cell of the table is the mean accuracy over all groups of the same size.
P6 and P7 are never used here.

Settings (the same in every run): C = 1, gamma = g, sigma = 1, no limit for the
standard deviation, no landmarks. g is computed from the training drawings of
each run.

Usage, from the repository folder (the JSON files are in ``data/``):
    python src/training_people.py
"""

from __future__ import annotations

import tempfile
from itertools import combinations
from pathlib import Path

import numpy as np
from sklearn.svm import SVC

import evaluate
from idm_features import idm_features

PEOPLE = ["P1", "P2", "P3", "P4", "P5"]
GROUP_SIZES = [1, 2, 3, 4]
# evaluate() always saves a matrix. 75 quick saves in data/ can fail while a cloud
# folder is syncing, so this file goes to the temporary folder of the computer.
RUN_CSV = Path(tempfile.gettempdir()) / "training_people_last_run.csv"


class StoredFeaturesRecognizer:
    """The SVM of svm_idm.py, but the features are looked up, not computed again."""

    def __init__(self, features: dict[str, np.ndarray]):
        self.features = features  # drawing id -> 720 values
        self.svm = SVC(kernel="rbf", C=1.0, gamma="scale")  # "scale" is g of the training drawings

    def fit(self, drawings: list[dict]) -> None:
        self.svm.fit(np.array([self.features[d["id"]] for d in drawings]), [d["label"] for d in drawings])

    def predict(self, drawing: dict) -> tuple[str, float]:
        x = self.features[drawing["id"]].reshape(1, -1)
        return str(self.svm.predict(x)[0]), float(self.svm.decision_function(x).max())


def main() -> None:
    drawings = evaluate.assign_people(evaluate.load_cleaned(evaluate.DEFAULT_DATA), PEOPLE, "training")
    features = {d["id"]: idm_features(d, 1.0) for d in drawings}  # once per drawing
    print(f"People: {' '.join(PEOPLE)} ({len(drawings)} drawings)")
    print("SVM with C = 1, gamma = g, sigma = 1\n")

    print("| Run | Test person | Training people | Training drawings | Correct / total | % |")
    print("|---" * 6 + "|")
    accuracies = {(size, person): [] for size in GROUP_SIZES for person in PEOPLE}
    runs = 0
    for person in PEOPLE:
        test = [d for d in drawings if d["person"] == person]
        others = [p for p in PEOPLE if p != person]
        for size in GROUP_SIZES:
            for group in combinations(others, size):
                train = [d for d in drawings if d["person"] in group]
                result = evaluate.evaluate(StoredFeaturesRecognizer(features), train, test, RUN_CSV, verbose=False)
                accuracy = 100 * result["total_correct"] / result["total"]
                accuracies[size, person].append(accuracy)
                runs += 1
                print(f"| {runs} | {person} | {' '.join(group)} | {len(train)} | "
                      f"{result['total_correct']} / {result['total']} | {accuracy:.2f} |", flush=True)

    print("\n| Training people | " + " | ".join(PEOPLE) + " | Mean | Min |")
    print("|---" * 8 + "|")
    for size in GROUP_SIZES:
        cells = [sum(accuracies[size, p]) / len(accuracies[size, p]) for p in PEOPLE]
        numbers = [*cells, sum(cells) / len(cells), min(cells)]
        print(f"| {size} | " + " | ".join(f"{n:.2f}" for n in numbers) + " |")
    print(f"\nFinished runs: {runs}")


if __name__ == "__main__":
    main()
