"""Compare SVM settings on the training people (task S3 of docs/trained-classifier.md).

Leave-one-person-out over P1-P5: each person is tested in turn, with the other
four as training data. This is done for every combination of C, gamma and blur
sigma of the brief (3 x 3 x 3 = 27 combinations, 5 folds each). The script
prints the table of the brief and the pooled confusion matrix of the
combination with the highest mean. It does not choose the settings.
P6 and P7 are never used here.

Usage, from the repository folder (the JSON files are in ``data/``):
    python src/svm_settings.py            # all 27 combinations
    python src/svm_settings.py --check    # only the combination of task S2
"""

from __future__ import annotations

import argparse
import time
from collections import Counter

import numpy as np
from sklearn.svm import SVC

import evaluate
from idm_features import N_FEATURES, idm_features

PEOPLE = ["P1", "P2", "P3", "P4", "P5"]
SIGMAS = [0.5, 1.0, 2.0]
C_VALUES = [0.1, 1.0, 10.0]
GAMMA_FACTORS = [0.1, 1.0, 10.0]  # gamma = factor x g, see StoredFeaturesRecognizer.fit
GAMMA_NAMES = {0.1: "g / 10", 1.0: "g", 10.0: "10 x g"}
FOLD_CSV = evaluate.DEFAULT_DATA / "svm_settings_last_fold.csv"  # evaluate() always saves a matrix
POOLED_CSV = evaluate.DEFAULT_DATA / "svm_settings_pooled.csv"


class StoredFeaturesRecognizer:
    """The SVM of svm_idm.py, but the features are looked up, not computed again."""

    def __init__(self, features: dict[str, np.ndarray], C: float, gamma_factor: float):
        self.features = features  # drawing id -> 720 values
        self.C = C
        self.gamma_factor = gamma_factor

    def fit(self, drawings: list[dict]) -> None:
        x = np.array([self.features[d["id"]] for d in drawings])
        g = 1 / (N_FEATURES * x.var())  # the value scikit-learn uses for gamma="scale"
        self.svm = SVC(kernel="rbf", C=self.C, gamma=self.gamma_factor * g)
        self.svm.fit(x, [d["label"] for d in drawings])

    def predict(self, drawing: dict) -> tuple[str, float]:
        x = self.features[drawing["id"]].reshape(1, -1)
        return str(self.svm.predict(x)[0]), float(self.svm.decision_function(x).max())


def leave_one_person_out(drawings: list[dict], features: dict, C: float, gamma_factor: float) -> dict:
    """Test each person in turn; return the accuracies and the pooled matrix."""
    accuracies = []
    pooled = {label: Counter() for label in sorted({d["label"] for d in drawings})}
    for person in PEOPLE:
        train = [d for d in drawings if d["person"] != person]
        test = [d for d in drawings if d["person"] == person]
        recognizer = StoredFeaturesRecognizer(features, C, gamma_factor)
        result = evaluate.evaluate(recognizer, train, test, FOLD_CSV, verbose=False)
        accuracies.append(100 * result["total_correct"] / result["total"])
        for label, counts in result["matrix"].items():
            pooled[label].update(counts)
    return {"accuracies": accuracies, "mean": sum(accuracies) / len(accuracies),
            "min": min(accuracies), "pooled": pooled}


def edge_settings(sigma: float, C: float, gamma_factor: float) -> list[str]:
    """Names of the settings that are at the smallest or largest value of the grid."""
    chosen = [("sigma", sigma, SIGMAS), ("C", C, C_VALUES), ("gamma", gamma_factor, GAMMA_FACTORS)]
    return [name for name, value, values in chosen if value in (min(values), max(values))]


def print_pooled(run: dict) -> None:
    labels = list(run["pooled"])
    print("true \\ predicted\t" + "\t".join(labels))
    for true in labels:
        print(f"{true}\t" + "\t".join(str(run["pooled"][true][p]) for p in labels))
    print(f"Sum of the matrix: {sum(sum(counts.values()) for counts in run['pooled'].values())}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare SVM settings on P1-P5.")
    parser.add_argument("--check", action="store_true",
                        help="run only C = 1, gamma = g, sigma = 1 (the settings of task S2)")
    args = parser.parse_args()
    sigmas, c_values, gamma_factors = SIGMAS, C_VALUES, GAMMA_FACTORS
    if args.check:
        sigmas, c_values, gamma_factors = [1.0], [1.0], [1.0]

    start = time.perf_counter()
    drawings = evaluate.assign_people(evaluate.load_cleaned(evaluate.DEFAULT_DATA), PEOPLE, "training")
    print(f"Leave-one-person-out over {' '.join(PEOPLE)} ({len(drawings)} drawings)\n")
    print("| Sigma | C | gamma | " + " | ".join(PEOPLE) + " | Mean | Min |")
    print("|---" * 10 + "|")

    runs = []
    for sigma in sigmas:
        features = {d["id"]: idm_features(d, sigma) for d in drawings}  # once per sigma
        for C in c_values:
            for factor in gamma_factors:
                run = leave_one_person_out(drawings, features, C, factor)
                run["settings"] = (sigma, C, factor)
                runs.append(run)
                numbers = [*run["accuracies"], run["mean"], run["min"]]
                print(f"| {sigma:g} | {C:g} | {GAMMA_NAMES[factor]} | "
                      + " | ".join(f"{n:.2f}" for n in numbers) + " |", flush=True)

    best_mean = max(run["mean"] for run in runs)
    for run in runs:
        if run["mean"] != best_mean:
            continue
        sigma, C, factor = run["settings"]
        print(f"\nHighest mean: {best_mean:.2f}% with sigma = {sigma:g}, C = {C:g}, gamma = {GAMMA_NAMES[factor]}")
        if not args.check:
            print("At the edge of the grid: " + (", ".join(edge_settings(sigma, C, factor)) or "none"))
        print("\nPooled confusion matrix of the 5 folds (rows: true label, columns: predicted label)")
        print_pooled(run)
        evaluate.save_matrix_csv(run["pooled"], list(run["pooled"]), POOLED_CSV)
    print(f"\nTime of the run: {time.perf_counter() - start:.1f} s")


if __name__ == "__main__":
    main()
