"""Final test of the SVM recognizer (task S4 of docs/trained-classifier.md).

Trains on P1-P5 and tests on P6 and P7. The final test is run once, only after
the team lead has read the reasons for the choices. Without ``--final`` the
script does not touch P6 and P7: it trains on P1-P4 and tests on P5, which
must give the same result as ``src/svm_idm.py``.

Settings: C = 1, gamma = "scale", sigma = 1, no limit for the standard
deviation, no landmarks.

Usage, from the repository folder (the JSON files are in ``data/``):
    python src/svm_final_test.py            # check of the script on P5
    python src/svm_final_test.py --final    # the final test, run once
"""

from __future__ import annotations

import argparse

import evaluate
from svm_idm import SvmIdmRecognizer

FINAL_CSV = evaluate.DEFAULT_DATA / "svm_final_test.csv"
CHECK_CSV = evaluate.DEFAULT_DATA / "svm_final_test_check.csv"


def main() -> None:
    parser = argparse.ArgumentParser(description="Final test of the SVM recognizer.")
    parser.add_argument("--final", action="store_true", help="run the final test on P6 and P7 (once)")
    args = parser.parse_args()

    if args.final:
        train_people, test_people, matrix_csv = ["P1", "P2", "P3", "P4", "P5"], ["P6", "P7"], FINAL_CSV
        if FINAL_CSV.exists():
            raise SystemExit(f"{FINAL_CSV} exists: the final test was already run and is not repeated.")
    else:
        train_people, test_people, matrix_csv = ["P1", "P2", "P3", "P4"], ["P5"], CHECK_CSV

    drawings = evaluate.load_cleaned(evaluate.DEFAULT_DATA)
    train = evaluate.assign_people(drawings, train_people, "training")
    test = evaluate.assign_people(drawings, test_people, "test")
    print(f"Training people: {' '.join(train_people)} ({len(train)} drawings)")
    print(f"Test people: {' '.join(test_people)} ({len(test)} drawings)")
    print('SVM with C = 1, gamma = "scale", sigma = 1\n')
    evaluate.evaluate(SvmIdmRecognizer(C=1.0, gamma="scale", sigma=1.0), train, test, matrix_csv)


if __name__ == "__main__":
    main()
