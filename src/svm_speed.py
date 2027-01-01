"""Average time of one SVM recognition (task S6 of docs/trained-classifier.md).

Trains on all 1,637 training drawings of P1-P5 with C = 1, gamma = "scale" and
sigma = 1, then measures the time of ``predict``. One time includes the 720
features and the prediction, not the loading of the data or the training.
The inputs are the same 50 training drawings as in task E2 of the baseline
(the first 10 of each person), each recognized 10 times.
P6 and P7 are never used here. Only the time is measured, not the accuracy.

Usage, from the repository folder (the JSON files are in ``data/``):
    python src/svm_speed.py
"""

from __future__ import annotations

import time

import evaluate
from svm_idm import SvmIdmRecognizer

PEOPLE = ["P1", "P2", "P3", "P4", "P5"]
INPUTS_PER_PERSON = 10
ROUNDS = 10


def main() -> None:
    drawings = evaluate.assign_people(evaluate.load_cleaned(evaluate.DEFAULT_DATA), PEOPLE, "training")
    recognizer = SvmIdmRecognizer(C=1.0, gamma="scale", sigma=1.0)
    recognizer.fit(drawings)

    inputs = []
    for person in PEOPLE:
        inputs += sorted((d for d in drawings if d["person"] == person), key=lambda d: d["id"])[:INPUTS_PER_PERSON]

    recognizer.predict(inputs[0])  # warm-up, not timed
    times = []
    for _ in range(ROUNDS):
        for drawing in inputs:
            start = time.perf_counter()
            recognizer.predict(drawing)
            times.append(time.perf_counter() - start)

    print(f"Training drawings: {len(drawings)}")
    print(f"Recognitions: {len(times)} ({len(inputs)} drawings, {ROUNDS} times each)")
    print(f"Average time of one recognition: {1000 * sum(times) / len(times):.1f} ms")
    print(f"Shortest: {1000 * min(times):.1f} ms, longest: {1000 * max(times):.1f} ms")


if __name__ == "__main__":
    main()
