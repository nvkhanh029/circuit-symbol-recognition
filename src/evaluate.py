"""Measure the accuracy of a recognizer on the collection data.

A recognizer is any object with two methods:

    fit(drawings)          # receives the cleaned training drawings
    predict(drawing)       # receives one cleaned drawing, returns (label, score)

The training people and the test people are command-line arguments, so other
splits can be run without changing the code. Drawings are read only through
``src/load_data.py``.

Outputs:
  * accuracy per test person and for all test people together;
  * an 11 x 11 confusion matrix (rows: true label, columns: predicted label),
    printed and saved as CSV;
  * a list of wrong drawings: id, true label, predicted label, score.

Usage, from the repository folder:
    python src/evaluate.py --recognizer dummy --train P1 P2 P3 P4 P5 --test P6 P7
    python src/evaluate.py --recognizer dollar_p --train P1 P2 P3 P4 P5 --test P6 P7

Do not run the $P baseline on P6 or P7 until the team lead has fixed the
settings (task B4).
"""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path

import dollar_p
import load_data

DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data"
DEFAULT_MATRIX_CSV = DEFAULT_DATA / "confusion_matrix.csv"


class DummyCellRecognizer:
    """Answer ``cell`` for every drawing. Used to check the evaluation script."""

    def fit(self, drawings: list[dict]) -> None:
        pass

    def predict(self, drawing: dict) -> tuple[str, float]:
        return "cell", 1.0


class PDollarAdapter:
    """The $P baseline behind the fit/predict interface.

    $P does not train. ``fit`` only stores the training drawings as templates,
    and ``predict`` compares the input with every template. The stored
    templates are the whole "model"; there are no learned parameters.
    """

    def __init__(self, num_points: int = 32):
        self.num_points = num_points
        self.recognizer = dollar_p.PDollarRecognizer(num_points)

    def fit(self, drawings: list[dict]) -> None:
        self.recognizer = dollar_p.PDollarRecognizer(self.num_points)
        for drawing in drawings:
            strokes = [stroke["points"] for stroke in drawing["strokes"]]
            self.recognizer.add_gesture(drawing["label"], dollar_p.points_from_strokes(strokes))

    def predict(self, drawing: dict) -> tuple[str, float]:
        strokes = [stroke["points"] for stroke in drawing["strokes"]]
        result = self.recognizer.recognize(strokes)
        return result.name, result.score


def load_cleaned(folder: Path) -> list[dict]:
    """Read every round folder (or a flat folder) through load_data and clean."""
    subfolders = sorted(p for p in folder.iterdir() if p.is_dir() and list(p.glob(load_data.FILE_PATTERN)))
    raw: list[dict] = []
    if subfolders:
        for subfolder in subfolders:
            raw += load_data.read_files(subfolder)
    else:
        raw += load_data.read_files(folder)
    kept, _, _ = load_data.clean(raw)
    return kept


def assign_people(drawings: list[dict], people: list[str], role: str) -> list[dict]:
    """Keep the drawings of the given people and fail if one person is missing."""
    chosen = [d for d in drawings if d["person"] in people]
    found = {d["person"] for d in chosen}
    missing = sorted(set(people) - found)
    if missing:
        raise SystemExit(f"No {role} drawings found for: {', '.join(missing)}")
    return chosen


def evaluate(
    recognizer,
    train_drawings: list[dict],
    test_drawings: list[dict],
    matrix_csv: Path = DEFAULT_MATRIX_CSV,
    verbose: bool = True,
) -> dict:
    """Fit on the training drawings, predict the test drawings, print and save.

    Returns the accuracy counts, the confusion matrix and the wrong drawings.
    ``verbose=False`` only suppresses the printing (the CSV is still saved), so
    the leave-one-person-out experiment can reuse this function quietly.
    """
    recognizer.fit(train_drawings)

    labels = sorted({d["label"] for d in train_drawings} | {d["label"] for d in test_drawings})
    matrix = {true: Counter() for true in labels}
    per_person = {person: [0, 0] for person in sorted({d["person"] for d in test_drawings})}
    wrong: list[dict] = []

    for drawing in test_drawings:
        label, score = recognizer.predict(drawing)
        matrix[drawing["label"]][label] += 1
        per_person[drawing["person"]][1] += 1
        if label == drawing["label"]:
            per_person[drawing["person"]][0] += 1
        else:
            wrong.append({
                "id": drawing["id"],
                "true": drawing["label"],
                "predicted": label,
                "score": score,
            })

    total_correct = sum(correct for correct, _ in per_person.values())
    total = sum(count for _, count in per_person.values())

    if verbose:
        print("Accuracy")
        for person, (correct, count) in per_person.items():
            print(f"  {person}: {correct} / {count} ({100 * correct / count:.2f}%)")
        print(f"  All: {total_correct} / {total} ({100 * total_correct / total:.2f}%)")
        print()

        print("Confusion matrix (rows: true label, columns: predicted label)")
        print("true \\ predicted\t" + "\t".join(labels))
        for true in labels:
            counts = [matrix[true][predicted] for predicted in labels]
            print(f"{true}\t" + "\t".join(str(n) for n in counts))
        print()

        print(f"Wrong drawings: {len(wrong)}")
        print(f"{'id':<14} {'true label':<18} {'predicted':<18} score")
        for item in wrong:
            print(f"{item['id']:<14} {item['true']:<18} {item['predicted']:<18} {item['score']:.6f}")
        print()

    save_matrix_csv(matrix, labels, matrix_csv)
    if verbose:
        print(f"Confusion matrix saved to {matrix_csv}")

    return {
        "per_person": per_person,
        "total_correct": total_correct,
        "total": total,
        "matrix": matrix,
        "labels": labels,
        "wrong": wrong,
    }


def save_matrix_csv(matrix: dict, labels: list[str], path: Path) -> None:
    """Save the matrix with the true labels in the first column."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["true \\ predicted", *labels])
        for true in labels:
            writer.writerow([true, *(matrix[true][predicted] for predicted in labels)])


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate a recognizer on the collection data.")
    parser.add_argument("--train", nargs="+", required=True,
                        help="training people, for example: --train P1 P2 P3 P4 P5")
    parser.add_argument("--test", nargs="+", required=True,
                        help="test people, for example: --test P6 P7")
    parser.add_argument("--recognizer", choices=["dummy", "dollar_p"], required=True,
                        help="recognizer to evaluate")
    parser.add_argument("--num-points", type=int, default=32,
                        help="number of points for $P (default: 32)")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA,
                        help="folder with the JSON files (default: data/)")
    parser.add_argument("--matrix-csv", type=Path, default=DEFAULT_MATRIX_CSV,
                        help="where to save the confusion matrix (default: data/confusion_matrix.csv)")
    args = parser.parse_args()

    drawings = load_cleaned(args.data)
    train = assign_people(drawings, args.train, "training")
    test = assign_people(drawings, args.test, "test")

    if args.recognizer == "dummy":
        recognizer = DummyCellRecognizer()
    else:
        recognizer = PDollarAdapter(args.num_points)

    print(f"Training people: {' '.join(sorted(args.train))} ({len(train)} drawings)")
    print(f"Test people: {' '.join(sorted(args.test))} ({len(test)} drawings)")
    print(f"Recognizer: {args.recognizer}" +
          (f", {args.num_points} points" if args.recognizer == "dollar_p" else ""))
    print()

    evaluate(recognizer, train, test, args.matrix_csv)


if __name__ == "__main__":
    main()
