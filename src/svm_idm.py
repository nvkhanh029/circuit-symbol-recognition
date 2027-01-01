"""SVM recognizer on the IDM features (task S2 of docs/trained-classifier.md).

``SvmIdmRecognizer`` has the two methods ``src/evaluate.py`` expects:

    fit(drawings)      # computes the 720 IDM features of every training
                       # drawing and trains an SVM with the RBF kernel
    predict(drawing)   # returns (label, score) for one drawing

Run as a script, it does the check of task S2: train on P1-P4 and test on P5
with C = 1, gamma = "scale" and sigma = 1, once with the real labels and once
with the training labels shuffled. With shuffled labels there is nothing to
learn, so a high accuracy there would mean that the code sees the answers.
P6 and P7 are never used here.

Usage, from the repository folder (the JSON files are in ``data/``):
    python src/svm_idm.py
"""

from __future__ import annotations

import random

import numpy as np
from sklearn.svm import SVC

import evaluate
from idm_features import idm_features

CHECK_TRAIN = ["P1", "P2", "P3", "P4"]
CHECK_TEST = ["P5"]
SHUFFLE_SEED = 0  # fixed, so that every run shuffles the labels in the same way


class SvmIdmRecognizer:
    """An SVM with the RBF kernel on the 720 IDM feature values."""

    def __init__(self, C: float = 1.0, gamma: float | str = "scale", sigma: float = 1.0,
                 std_limit: float = 0.0):
        self.sigma = sigma  # width of the blur, in cells of the 24 x 24 grid
        self.std_limit = std_limit  # lower limit for the standard deviation, in pixels; 0 = no limit
        self.svm = SVC(kernel="rbf", C=C, gamma=gamma)

    def fit(self, drawings: list[dict]) -> None:
        features = np.array([idm_features(d, self.sigma, self.std_limit) for d in drawings])  # one row per drawing
        labels = [d["label"] for d in drawings]
        self.svm.fit(features, labels)

    def predict(self, drawing: dict) -> tuple[str, float]:
        features = idm_features(drawing, self.sigma, self.std_limit).reshape(1, -1)  # one row
        label = str(self.svm.predict(features)[0])
        score = float(self.svm.decision_function(features).max())  # not a probability
        return label, score


def shuffle_labels(drawings: list[dict], seed: int = SHUFFLE_SEED) -> list[dict]:
    """Copies of the drawings with their labels shuffled at random."""
    labels = [d["label"] for d in drawings]
    random.Random(seed).shuffle(labels)
    return [{**d, "label": label} for d, label in zip(drawings, labels)]


def main() -> None:
    drawings = evaluate.load_cleaned(evaluate.DEFAULT_DATA)
    train = evaluate.assign_people(drawings, CHECK_TRAIN, "training")
    test = evaluate.assign_people(drawings, CHECK_TEST, "test")
    print(f"Training people: {' '.join(CHECK_TRAIN)} ({len(train)} drawings)")
    print(f"Test people: {' '.join(CHECK_TEST)} ({len(test)} drawings)")
    print('SVM with C = 1, gamma = "scale", sigma = 1')

    runs = [
        ("real", "Run 1: real labels", train),
        ("shuffled", f"Run 2: shuffled training labels (seed {SHUFFLE_SEED})", shuffle_labels(train)),
    ]
    for name, title, run_train in runs:
        print(f"\n=== {title} ===\n")
        recognizer = SvmIdmRecognizer(C=1.0, gamma="scale", sigma=1.0)
        evaluate.evaluate(recognizer, run_train, test, evaluate.DEFAULT_DATA / f"svm_check_{name}.csv")


if __name__ == "__main__":
    main()
