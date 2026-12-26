"""Compare the features without and with a lower limit for the standard deviation
(task S2b of docs/trained-classifier.md).

Leave-one-person-out over P1-P5: each person is tested in turn, with the other
four as training data. Both versions use C = 1, gamma = "scale" and sigma = 1,
so a difference in the results comes from the limit. The script does not choose
a version. P6 and P7 are never used here.

Usage, from the repository folder (the JSON files are in ``data/``):
    python src/compare_std_limit.py
"""

from __future__ import annotations

from collections import Counter

import evaluate
from svm_idm import SvmIdmRecognizer

PEOPLE = ["P1", "P2", "P3", "P4", "P5"]
VERSIONS = [("No limit", 0.0), ("5 pixels", 5.0)]  # name, lower limit in canvas pixels


def leave_one_person_out(drawings: list[dict], std_limit: float) -> dict:
    """Test each person in turn; return the accuracies, the pooled matrix and the wrong ids."""
    accuracies = []
    pooled = {label: Counter() for label in sorted({d["label"] for d in drawings})}
    wrong_ids = set()
    for person in PEOPLE:
        train = [d for d in drawings if d["person"] != person]
        test = [d for d in drawings if d["person"] == person]
        recognizer = SvmIdmRecognizer(C=1.0, gamma="scale", sigma=1.0, std_limit=std_limit)
        result = evaluate.evaluate(recognizer, train, test,
                                   evaluate.DEFAULT_DATA / "std_limit_last_fold.csv", verbose=False)
        accuracies.append(100 * result["total_correct"] / result["total"])
        for label, counts in result["matrix"].items():
            pooled[label].update(counts)
        wrong_ids |= {item["id"] for item in result["wrong"]}
    return {"accuracies": accuracies, "pooled": pooled, "wrong_ids": wrong_ids}


def main() -> None:
    drawings = evaluate.assign_people(evaluate.load_cleaned(evaluate.DEFAULT_DATA), PEOPLE, "training")
    print(f"Leave-one-person-out over {' '.join(PEOPLE)} ({len(drawings)} drawings)")
    print('SVM with C = 1, gamma = "scale", sigma = 1\n')
    runs = [(name, leave_one_person_out(drawings, limit)) for name, limit in VERSIONS]

    print("| Version | " + " | ".join(PEOPLE) + " | Mean | Min |")
    print("|---" * 8 + "|")
    for name, run in runs:
        numbers = [*run["accuracies"], sum(run["accuracies"]) / len(PEOPLE), min(run["accuracies"])]
        print(f"| {name} | " + " | ".join(f"{n:.2f}" for n in numbers) + " |")

    print("\nCorrect drawings per label")
    print("| Label | Drawings | " + " | ".join(name for name, _ in runs) + " |")
    print("|---" * (2 + len(runs)) + "|")
    totals = Counter(d["label"] for d in drawings)
    for label in sorted(totals):
        print(f"| {label} | {totals[label]} | " + " | ".join(str(run["pooled"][label][label]) for _, run in runs) + " |")
    print(f"| all | {len(drawings)} | " + " | ".join(str(len(drawings) - len(run["wrong_ids"])) for _, run in runs) + " |")

    for name, run in runs:
        others = set().union(*(other["wrong_ids"] for other_name, other in runs if other_name != name))
        print(f"\nWrong only with {name}: {len(run['wrong_ids'] - others)} drawings")

    labels = sorted(totals)
    for name, run in runs:
        print(f"\nPooled confusion matrix, {name} (rows: true label, columns: predicted label)")
        print("true \\ predicted\t" + "\t".join(labels))
        for true in labels:
            print(f"{true}\t" + "\t".join(str(run["pooled"][true][p]) for p in labels))
        print(f"Sum of the matrix: {sum(sum(counts.values()) for counts in run['pooled'].values())}")


if __name__ == "__main__":
    main()
