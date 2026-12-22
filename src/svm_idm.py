"""SVM recognizer on the IDM features (task S2 of docs/trained-classifier.md).

``SvmIdmRecognizer`` has the two methods ``src/evaluate.py`` expects:

    fit(drawings)      # computes the 720 IDM features of every training
                       # drawing and trains an SVM with the RBF kernel
    predict(drawing)   # returns (label, score) for one drawing

Run as a script, it does the check of task S2: train on P1-P4 and test on P5
with C = 1, gamma = "scale" and sigma = 1.
P6 and P7 are never used here.

Usage, from the repository folder (the JSON files are in ``data/``):
    python src/svm_idm.py
"""

from __future__ import annotations

import numpy as np
from sklearn.svm import SVC

import evaluate
from idm_features import idm_features

CHECK_TRAIN = ["P1", "P2", "P3", "P4"]
CHECK_TEST = ["P5"]


class SvmIdmRecognizer:
    """An SVM with the RBF kernel on the 720 IDM feature values."""

    def __init__(self, C: float = 1.0, gamma: float | str = "scale", sigma: float = 1.0):
        self.sigma = sigma  # width of the blur, in cells of the 24 x 24 grid
        self.svm = SVC(kernel="rbf", C=C, gamma=gamma)

    def fit(self, drawings: list[dict]) -> None:
        features = np.array([idm_features(d, self.sigma) for d in drawings])  # one row per drawing
        labels = [d["label"] for d in drawings]
        self.svm.fit(features, labels)

    def predict(self, drawing: dict) -> tuple[str, float]:
        features = idm_features(drawing, self.sigma).reshape(1, -1)  # one row
        label = str(self.svm.predict(features)[0])
        score = float(self.svm.decision_function(features).max())  # not a probability
        return label, score


def main() -> None:
    drawings = evaluate.load_cleaned(evaluate.DEFAULT_DATA)
    train = evaluate.assign_people(drawings, CHECK_TRAIN, "training")
    test = evaluate.assign_people(drawings, CHECK_TEST, "test")
    print(f"Training people: {' '.join(CHECK_TRAIN)} ({len(train)} drawings)")
    print(f"Test people: {' '.join(CHECK_TEST)} ({len(test)} drawings)")
    print('SVM with C = 1, gamma = "scale", sigma = 1')

    print("\n=== Run 1: real labels ===\n")
    recognizer = SvmIdmRecognizer(C=1.0, gamma="scale", sigma=1.0)
    evaluate.evaluate(recognizer, train, test, evaluate.DEFAULT_DATA / "svm_check_real.csv")


if __name__ == "__main__":
    main()
