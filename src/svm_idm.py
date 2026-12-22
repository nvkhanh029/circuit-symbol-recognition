"""SVM recognizer on the IDM features (task S2 of docs/trained-classifier.md).

``SvmIdmRecognizer`` has the two methods ``src/evaluate.py`` expects:

    fit(drawings)      # computes the 720 IDM features of every training
                       # drawing and trains an SVM with the RBF kernel
    predict(drawing)   # returns (label, score) for one drawing
"""

from __future__ import annotations

import numpy as np
from sklearn.svm import SVC

from idm_features import idm_features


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
