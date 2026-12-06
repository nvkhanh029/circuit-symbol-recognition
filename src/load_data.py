"""Load and clean the drawings of the main collection.

Reads the JSON files downloaded from the collection page (one file per person
and round, for example ``P3_main_r1_2026-11-20.json``) and returns the cleaned
drawings. The raw files are never changed.

Cleaning rules (the same for training and test people, and for rounds 1 and 2):
1. Repeated points: a point that is an exact copy of the point just before it
   (same x, y and time) is removed. Points with the same x and y but a later
   time are kept, because they show a pause.
2. Removed by id: drawings listed in ``REMOVED_IDS`` (wrong label, or ink that
   is clearly not only the symbol) are skipped as whole drawings.
3. Tiny marks: a drawing whose ink fits in a box smaller than
   ``TINY_MARK_SIZE`` pixels (on its longest side) is skipped. It is a tap or a
   tiny mark, not a real try at the symbol.

Usage, from the repository folder (the JSON files are in ``data/``, which Git
ignores; another folder can be given as an argument):
    python src/load_data.py
    python src/load_data.py --draw P3_r1_0053

Only the standard library is needed, except ``--draw``, which needs matplotlib.
``--draw`` saves the picture in the data folder, which Git ignores.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

# Drawings removed as a whole, with the reason. Raw files are not edited.
REMOVED_IDS: dict[str, str] = {
    # Round 1
    # The drawing shows the symbol of the previous drawing, not its own label.
    "P1_r1_0140": "wrong label",
    "P1_r1_0141": "wrong label",
    "P3_r1_0099": "wrong label",
    "P3_r1_0109": "wrong label",
    "P5_r1_0107": "wrong label",
    "P5_r1_0109": "wrong label",
    # The ink is not only the symbol.
    "P5_r1_0010": "stray stroke",
    # Round 2
    # The drawing shows the symbol of the previous drawing, not its own label.
    "P3_r2_0070": "wrong label",
    "P3_r2_0135": "wrong label",
    # The ink is not only the symbol: a small dot far from the symbol.
    "P4_r2_0004": "stray stroke",
    "P7_r2_0113": "stray stroke",
    "P7_r2_0161": "stray stroke",
    # The ink is not only the symbol: extra ink drawn over it.
    "P5_r2_0151": "extra ink over the symbol",
    # Not the symbol: the line between the dots is missing.
    "P3_r2_0097": "not the symbol",
    # Not the symbol: unfinished (one slanted line and part of a dot, no wires, 37 px).
    "P3_r2_0078": "not the symbol (unfinished)",
}

# Longest side of the ink box, in canvas pixels. Drawings below it are removed.
TINY_MARK_SIZE = 10

# Candidate sizes listed by ``list_small_drawings`` before the size is fixed.
CANDIDATE_SIZES = (5, 10, 20, 30, 40)

FILE_PATTERN = "*_main_r*.json"

# Default data folder: ``data/`` in the repository folder (ignored by Git).
DEFAULT_DATA_FOLDER = Path(__file__).resolve().parent.parent / "data"


def remove_repeated_points(points: list[list[float]]) -> tuple[list[list[float]], int]:
    """Remove points that are exact copies of the point just before them.

    Returns the cleaned points and the number of points removed.
    """
    cleaned: list[list[float]] = []
    for point in points:
        if cleaned and point == cleaned[-1]:
            continue
        cleaned.append(point)
    return cleaned, len(points) - len(cleaned)


def ink_size(drawing: dict) -> float:
    """Longest side of the box around all points of the drawing, in pixels."""
    xs = [p[0] for s in drawing["strokes"] for p in s["points"]]
    ys = [p[1] for s in drawing["strokes"] for p in s["points"]]
    if not xs:
        return 0.0
    return max(max(xs) - min(xs), max(ys) - min(ys))


def read_files(folder: str | Path = DEFAULT_DATA_FOLDER) -> list[dict]:
    """Read every main-mode JSON file in the folder. Returns raw drawings."""
    paths = sorted(Path(folder).glob(FILE_PATTERN))
    if not paths:
        raise FileNotFoundError(f"No files matching {FILE_PATTERN} in {folder}")
    drawings: list[dict] = []
    seen_ids: set[str] = set()
    for path in paths:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if data.get("mode") != "main":
            raise ValueError(f"{path.name}: mode is not 'main'")
        for drawing in data["drawings"]:
            if drawing["id"] in seen_ids:
                raise ValueError(f"{path.name}: id {drawing['id']} appears twice")
            seen_ids.add(drawing["id"])
            drawings.append(drawing)
    return drawings


def clean(
    raw_drawings: list[dict],
    tiny_mark_size: float = TINY_MARK_SIZE,
    keep_image: bool = False,
) -> tuple[list[dict], list[tuple[str, str]], int]:
    """Apply the cleaning rules.

    Returns (kept drawings, removed drawings as (id, reason), number of
    repeated points removed). The picture (``image``) is dropped unless
    ``keep_image`` is True, to save memory.
    """
    kept: list[dict] = []
    removed: list[tuple[str, str]] = []
    repeated = 0

    missing = set(REMOVED_IDS) - {d["id"] for d in raw_drawings}
    loaded = {(d["person"], d["round"]) for d in raw_drawings}
    for drawing_id in sorted(missing):
        # Only warn when the file that should hold this id was loaded.
        person, round_part, _ = drawing_id.split("_")
        if (person, int(round_part[1:])) in loaded:
            print(f"Warning: removed id {drawing_id} was not found in the data")

    for raw in raw_drawings:
        if raw["id"] in REMOVED_IDS:
            removed.append((raw["id"], REMOVED_IDS[raw["id"]]))
            continue

        drawing = {k: v for k, v in raw.items() if k != "image" or keep_image}
        strokes = []
        for stroke in raw["strokes"]:
            points, n = remove_repeated_points(stroke["points"])
            repeated += n
            strokes.append({"device": stroke["device"], "points": points})
        drawing["strokes"] = strokes

        if ink_size(drawing) < tiny_mark_size:
            removed.append((raw["id"], "tiny mark"))
            continue
        kept.append(drawing)

    return kept, removed, repeated


def load_dataset(
    folder: str | Path = DEFAULT_DATA_FOLDER,
    tiny_mark_size: float = TINY_MARK_SIZE,
    keep_image: bool = False,
) -> list[dict]:
    """Read and clean all drawings in the folder. Main entry point."""
    kept, _, _ = clean(read_files(folder), tiny_mark_size, keep_image)
    return kept


def list_small_drawings(drawings: list[dict], sizes=CANDIDATE_SIZES) -> None:
    """Print the drawings whose ink is below each candidate size."""
    for size in sizes:
        small = [d for d in drawings if ink_size(d) < size]
        names = ", ".join(f"{d['id']} ({ink_size(d):.0f} px)" for d in small)
        print(f"  below {size:>3} px: {len(small):>3}  {names}")


def draw(drawing: dict, out_path: str | Path) -> None:
    """Save a picture of one drawing; each stroke is numbered and coloured by device."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colours = {"stylus": "tab:red", "finger": "tab:blue", "mouse": "tab:green", "unknown": "grey"}
    width, height = drawing["canvas"]["width"], drawing["canvas"]["height"]
    fig, ax = plt.subplots(figsize=(8, 8 * height / width))
    for i, stroke in enumerate(drawing["strokes"], start=1):
        xs = [p[0] for p in stroke["points"]]
        ys = [p[1] for p in stroke["points"]]
        colour = colours.get(stroke["device"], "grey")
        ax.plot(xs, ys, color=colour, linewidth=2, marker="." if len(xs) < 3 else None)
        ax.annotate(f"{i} {stroke['device']}", (xs[0], ys[0]), color=colour, fontsize=9,
                    xytext=(4, -8), textcoords="offset points")
    ax.set_xlim(0, width)
    ax.set_ylim(height, 0)  # y goes down on the canvas
    ax.set_aspect("equal")
    ax.set_title(f"{drawing['id']}  label={drawing['label']}  pair={drawing['device_pair']}")
    fig.savefig(out_path, dpi=100, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Load and clean the main collection data.")
    parser.add_argument("folder", nargs="?", default=DEFAULT_DATA_FOLDER,
                        help="folder that holds the downloaded JSON files (default: data/)")
    parser.add_argument("--draw", metavar="ID",
                        help="save a picture of one drawing as ID.png in the data folder")
    args = parser.parse_args()

    raw = read_files(args.folder)

    if args.draw:
        matches = [d for d in raw if d["id"] == args.draw]
        if not matches:
            raise SystemExit(f"Id {args.draw} not found")
        # Removed drawings can be drawn too, so only the repeated points are cleaned here.
        target = dict(matches[0])
        target["strokes"] = [
            {"device": s["device"], "points": remove_repeated_points(s["points"])[0]}
            for s in matches[0]["strokes"]
        ]
        for i, s in enumerate(target["strokes"], start=1):
            print(f"stroke {i}: {s['device']}, {len(s['points'])} points")
        # Saved in the data folder, which Git ignores, so it never goes in the public repository.
        out_path = Path(args.folder) / f"{args.draw}.png"
        draw(target, out_path)
        print(f"Saved {out_path}")
        return

    kept, removed, repeated = clean(raw)
    n_points = sum(len(s["points"]) for d in raw for s in d["strokes"])
    print(f"Drawings read: {len(raw)}")
    print(f"Repeated points removed: {repeated} of {n_points} ({100 * repeated / n_points:.1f}%)")
    print(f"Drawings removed: {len(removed)}")
    for drawing_id, reason in removed:
        print(f"  {drawing_id}: {reason}")
    print(f"Drawings kept: {len(kept)}")
    print(f"Tiny-mark size: {TINY_MARK_SIZE} px. Drawings below the candidate sizes:")
    list_small_drawings([d for d in raw if d["id"] not in REMOVED_IDS])


if __name__ == "__main__":
    main()