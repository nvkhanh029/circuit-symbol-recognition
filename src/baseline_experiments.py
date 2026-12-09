"""The B3 experiments on the training people P1-P5.

Runs, in this order:
  E1. Taps: how many training drawings have a tap, and whether resampling to
      32 points keeps at least one point from each tap.
  E2. Speed: average recognition time with all 1,637 templates, for 32, 64 and
      96 points, from 50 recognitions each.
  E3. Number of points: leave-one-person-out accuracy for 32, 64 and 96 points,
      with the pooled confusion matrix of the five folds.

Only P1-P5 are used. If E2 estimates that one 96-point E3 run would take more
than 2 hours, E3 stops before running 96 points, as the task brief says.

Usage, from the repository folder:
    python src/baseline_experiments.py
    python src/baseline_experiments.py --workers 1
    python src/baseline_experiments.py --speed-reps 50

Tables and matrices are written to ``data/`` (ignored by Git) and printed.
The leave-one-person-out folds are independent; ``--workers`` only runs them in
parallel to save wall time. The accuracy does not depend on it.
"""

from __future__ import annotations

import argparse
import csv
import json
import multiprocessing
import os
import platform
import subprocess
import tempfile
import time
from collections import Counter
from pathlib import Path

import dollar_p
from evaluate import PDollarAdapter, evaluate as run_evaluation, load_cleaned, save_matrix_csv

PEOPLE = ["P1", "P2", "P3", "P4", "P5"]
POINTS = [32, 64, 96]
DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data"
SPEED_REPS = 50
SPEED_INPUTS_PER_PERSON = 10
STOP_HOURS = 2.0


def drawing_strokes(drawing: dict) -> list[list[list[float]]]:
    """The strokes of a cleaned drawing, as load_data returns them."""
    return [stroke["points"] for stroke in drawing["strokes"]]


def is_tap(points: list[list[float]]) -> bool:
    """A stroke is a tap when all its points are at the same place (no ink)."""
    if not points:
        return False
    x0, y0 = points[0][0], points[0][1]
    return all(point[0] == x0 and point[1] == y0 for point in points)


def machine_info() -> tuple[str, str]:
    """CPU description and RAM of the laptop running the experiment."""
    chip = ""
    cores = ""
    ram = ""
    try:
        output = subprocess.check_output(
            ["system_profiler", "SPHardwareDataType"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        for line in output.splitlines():
            key, _, value = line.strip().partition(":")
            if key == "Chip":
                chip = value.strip()
            elif key == "Total Number of Cores":
                cores = value.strip()
            elif key == "Memory":
                ram = value.strip()
    except Exception:
        pass

    if not chip:
        chip = platform.processor() or platform.machine()
    if not cores:
        cores = str(os.cpu_count())
    if not ram:
        try:
            pages = os.sysconf("SC_PHYS_PAGES")
            size = os.sysconf("SC_PAGE_SIZE")
            ram = f"{pages * size / 2**30:.1f} GiB"
        except Exception:
            ram = "unknown"
    return f"{chip}, {cores} cores", ram


def run_e1(train: list[dict], output_dir: Path) -> None:
    """Count taps in the training drawings and check they survive resampling."""
    print("E1. Taps (training people P1-P5)")
    print()
    rows = {label: [0, 0, 0] for label in sorted({d["label"] for d in train})}
    bad_length = 0

    for drawing in sorted(train, key=lambda d: d["id"]):
        points = dollar_p.points_from_strokes(drawing_strokes(drawing))
        resampled = dollar_p.resample(points, 32)
        if len(resampled) != 32:
            bad_length += 1
        resampled_ids = {point.id for point in resampled}

        drawing_has_tap = False
        for stroke_id, stroke in enumerate(drawing["strokes"], start=1):
            if is_tap(stroke["points"]):
                rows[drawing["label"]][1] += 1
                if stroke_id in resampled_ids:
                    rows[drawing["label"]][2] += 1
                drawing_has_tap = True
        if drawing_has_tap:
            rows[drawing["label"]][0] += 1

    print(f"{'Label':<18} {'Drawings with a tap':>20} {'Taps':>6} {'Taps with a resampled point':>28}")
    print("-" * 78)
    for label, (drawings, taps, kept) in rows.items():
        print(f"{label:<18} {drawings:>20} {taps:>6} {kept:>28}")
    print("-" * 78)
    print(f"{'Total':<18} {sum(r[0] for r in rows.values()):>20} "
          f"{sum(r[1] for r in rows.values()):>6} {sum(r[2] for r in rows.values()):>28}")
    print()
    if bad_length:
        print(f"Warning: {bad_length} drawings did not resample to exactly 32 points.")
        print()

    path = output_dir / "e1_taps.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["label", "drawings_with_a_tap", "taps", "taps_with_resampled_point"])
        for label, values in rows.items():
            writer.writerow([label, *values])
        writer.writerow(["total", *(sum(r[i] for r in rows.values()) for i in range(3))])
    print(f"Saved {path}")
    print()


def run_e2(train: list[dict], output_dir: Path, reps: int, points: list[int]) -> dict[int, float]:
    """Average recognition time for the given points. Returns seconds per point setting."""
    cpu, ram = machine_info()
    print("E2. Speed (all 1,637 templates, P1-P5)")
    print(f"Laptop: {cpu}, {os.cpu_count()} logical cores, {ram} RAM")
    print()

    inputs: list[dict] = []
    for person in PEOPLE:
        person_drawings = sorted((d for d in train if d["person"] == person), key=lambda d: d["id"])
        inputs += person_drawings[:SPEED_INPUTS_PER_PERSON]
    print(f"Inputs: {len(inputs)} drawings ({SPEED_INPUTS_PER_PERSON} per person), "
          f"{reps} timed recognitions per point setting")
    print()

    estimates: dict[int, float] = {}
    rows: list[tuple[int, float, float]] = []
    for num_points in points:
        recognizer = dollar_p.PDollarRecognizer(num_points)
        for drawing in train:
            recognizer.add_gesture(drawing["label"], dollar_p.points_from_strokes(drawing_strokes(drawing)))

        recognizer.recognize(drawing_strokes(inputs[0]))  # warm-up, not timed
        times: list[float] = []
        for i in range(reps):
            drawing = inputs[i % len(inputs)]
            start = time.perf_counter()
            recognizer.recognize(drawing_strokes(drawing))
            times.append(time.perf_counter() - start)

        average = sum(times) / len(times)
        estimate = average * len(train)
        estimates[num_points] = estimate
        rows.append((num_points, average, estimate))
        print(f"{num_points:>3} points: average {average:.3f} s "
              f"(min {min(times):.3f}, max {max(times):.3f}); "
              f"one E3 run about {estimate / 60:.1f} min ({estimate / 3600:.2f} h)", flush=True)

    print()
    print(f"{'Points':>6} {'Average time per recognition (s)':>34} {'Estimated time of one E3 run':>32}")
    print("-" * 76)
    for num_points, average, estimate in rows:
        print(f"{num_points:>6} {average:>34.3f} {estimate / 3600:>28.2f} h")
    print()

    path = output_dir / "e2_speed.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["points", "average_s", "estimated_e3_s"])
        for row in rows:
            writer.writerow(row)
    print(f"Saved {path}")
    with open(output_dir / "e2_speed.json", "w", encoding="utf-8") as f:
        json.dump({str(k): v for k, v in estimates.items()}, f)
    print()
    return estimates


def loo_fold(task: tuple[str, int, str]) -> tuple[str, list[int], dict, list[str]]:
    """One leave-one-person-out fold, run in a worker process."""
    person, num_points, data_dir = task
    drawings = load_cleaned(Path(data_dir))
    train = [d for d in drawings if d["person"] in PEOPLE and d["person"] != person]
    test = [d for d in drawings if d["person"] == person]

    recognizer = PDollarAdapter(num_points)
    with tempfile.TemporaryDirectory() as tmp:
        result = run_evaluation(recognizer, train, test, Path(tmp) / "matrix.csv", verbose=False)
    return person, result["per_person"][person], result["matrix"], result["labels"]


def run_e3(
    data_dir: Path,
    estimates: dict[int, float],
    output_dir: Path,
    workers: int,
    points: list[int],
) -> None:
    """Leave-one-person-out accuracy for each point setting and pooled matrices."""
    print("E3. Number of points (leave-one-person-out over P1-P5)")
    if workers > 1:
        print(f"Folds run in parallel with {workers} workers (accuracy is the same).")
    print()

    table_rows: list[tuple] = []
    header = ["Points", *PEOPLE, "Mean", "Min"]
    print(" | ".join(f"{h:<18}" for h in header))
    print("-" * 150)

    for num_points in points:
        estimate = estimates.get(num_points, 0.0)
        if num_points == 96 and estimate > STOP_HOURS * 3600:
            print(f"{num_points:>6} | STOP: estimated {estimate / 3600:.2f} h for one run, "
                  f"more than {STOP_HOURS:.0f} h. Not run; report to the team lead.")
            print()
            continue

        print(f"Running {num_points}-point folds ...", flush=True)
        start = time.perf_counter()
        fold_tasks = [(person, num_points, str(data_dir)) for person in PEOPLE]
        if workers > 1:
            with multiprocessing.Pool(processes=min(workers, len(fold_tasks))) as pool:
                results = pool.map(loo_fold, fold_tasks)
        else:
            results = [loo_fold(task) for task in fold_tasks]
        results.sort(key=lambda result: PEOPLE.index(result[0]))

        labels = sorted(set().union(*(set(result[3]) for result in results)))
        pooled = {label: Counter() for label in labels}
        accuracies: dict[str, list[int]] = {}
        for person, counts, matrix, _ in results:
            accuracies[person] = counts
            for label in labels:
                pooled[label].update(matrix[label])

        percentages = [100 * correct / total for correct, total in accuracies.values()]
        mean = sum(percentages) / len(percentages)
        minimum = min(percentages)
        cells = [f"{accuracies[p][0]}/{accuracies[p][1]} ({100 * accuracies[p][0] / accuracies[p][1]:.1f}%)"
                 for p in PEOPLE]
        row = [str(num_points), *cells, f"{mean:.1f}%", f"{minimum:.1f}%"]
        table_rows.append(row)
        print(" | ".join(f"{cell:<18}" for cell in row))

        correct_all = sum(correct for correct, _ in accuracies.values())
        total_all = sum(total for _, total in accuracies.values())
        print(f"  pooled: {correct_all} / {total_all} ({100 * correct_all / total_all:.2f}%), "
              f"wall time {time.perf_counter() - start:.1f} s")
        print()

        print(f"Pooled confusion matrix, {num_points} points (rows: true, columns: predicted)")
        print("true \\ predicted\t" + "\t".join(labels))
        for label in labels:
            counts = [pooled[label][predicted] for predicted in labels]
            print(f"{label}\t" + "\t".join(str(n) for n in counts))
        print()
        matrix_path = output_dir / f"confusion_loo_{num_points}.csv"
        save_matrix_csv(pooled, labels, matrix_path)
        print(f"Saved {matrix_path}")
        print()

    print("E3 accuracy table")
    print(" | ".join(f"{h:<18}" for h in header))
    print("-" * 150)
    for row in table_rows:
        print(" | ".join(f"{cell:<18}" for cell in row))
    print()

    path = output_dir / "e3_accuracy.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(table_rows)
    print(f"Saved {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the B3 experiments on P1-P5.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA,
                        help="folder with the JSON files (default: data/)")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_DATA,
                        help="where to save the tables (default: data/)")
    parser.add_argument("--speed-reps", type=int, default=SPEED_REPS,
                        help=f"timed recognitions per point setting (default: {SPEED_REPS})")
    parser.add_argument("--workers", type=int, default=min(5, os.cpu_count() or 1),
                        help="parallel folds for E3 (default: 5)")
    parser.add_argument("--stage", choices=["all", "e1", "e2", "e3"], default="all",
                        help="which experiment to run (default: all)")
    parser.add_argument("--points", nargs="+", type=int, default=POINTS,
                        help="point settings for E2 and E3 (default: 32 64 96)")
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    drawings = load_cleaned(args.data)
    train = [d for d in drawings if d["person"] in PEOPLE]
    if len(train) != 1637:
        raise SystemExit(f"Expected 1,637 training drawings, found {len(train)}")

    print(f"Training drawings: {len(train)} (P1-P5)")
    print()

    if args.speed_reps < 1:
        raise SystemExit("--speed-reps must be at least 1")
    if any(point not in POINTS for point in args.points):
        raise SystemExit(f"--points must be a subset of {POINTS}")
    points = sorted(args.points)

    if args.stage in ("all", "e1"):
        run_e1(train, args.output_dir)

    estimates: dict[int, float] = {}
    if args.stage in ("all", "e2"):
        estimates = run_e2(train, args.output_dir, args.speed_reps, points)
    elif args.stage == "e3":
        path = args.output_dir / "e2_speed.json"
        if not path.is_file():
            raise SystemExit(f"Run E2 first: {path} is missing")
        estimates = {int(k): v for k, v in json.loads(path.read_text(encoding="utf-8")).items()}

    if args.stage in ("all", "e3"):
        run_e3(args.data, estimates, args.output_dir, args.workers, points)


if __name__ == "__main__":
    main()
