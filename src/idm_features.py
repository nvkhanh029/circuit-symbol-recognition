"""IDM feature images for the SVM (task S1 of the trained classifier brief).

Method: Ouyang and Davis, "A Visual Approach to Sketched Symbol Recognition",
IJCAI 2009, sections 2.1 to 2.3. The details the paper does not give are
fixed in section 4 of the brief; each one is named in a comment below.

One drawing becomes 720 numbers between 0 and 1:
1. Resample every stroke: one point every 1 canvas pixel along the ink.
2. Normalize: centre of mass to (0, 0), x divided by the standard deviation
   of x, y by the standard deviation of y.
3. Give every point five values: four orientation values (0, 45, 90 and 135
   degrees) and one endpoint value.
4. Draw each value onto its own 24 x 24 grid covering -2.5 to +2.5 standard
   deviations. A cell keeps the largest value that falls in it.
5. Blur each grid with a Gaussian, then keep the largest value of each 2 x 2
   block, giving 12 x 12.
6. Read the five 12 x 12 images row by row, in the order 0, 45, 90, 135
   degrees, endpoint: 5 x 144 = 720 values.

Input used: x and y of each point and the stroke it belongs to. Time and
device are not used.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.ndimage import gaussian_filter

RESAMPLE_STEP = 1.0  # canvas pixels between resampled points
MIN_STD = 1.0  # pixels; replaces a standard deviation of 0
ZERO_STD = 1e-6  # pixels; at or below this a standard deviation is 0 plus rounding error
GRID_SIZE = 24  # cells per side before the 2 x 2 reduction
GRID_RANGE = 2.5  # standard deviations on each side of the centre
REFERENCE_ANGLES = (0.0, 45.0, 90.0, 135.0)  # degrees
ANGLE_FALLOFF = 45.0  # degrees at which an orientation value reaches 0
N_FEATURES = 5 * (GRID_SIZE // 2) ** 2  # 720


def resample_stroke(points: list[list[float]], step: float = RESAMPLE_STEP) -> list[tuple[float, float]]:
    """Return points spaced ``step`` pixels apart along the ink of one stroke.

    The first and the last point of the stroke are always kept. A stroke whose
    points are all at one place (a tap) gives a single point.
    """
    xy = [(p[0], p[1]) for p in points]
    resampled = [xy[0]]
    next_at = step  # distance from the start of the current segment to the next new point
    for (x0, y0), (x1, y1) in zip(xy, xy[1:]):
        length = math.hypot(x1 - x0, y1 - y0)
        position = next_at
        while position <= length:
            f = position / length
            resampled.append((x0 + f * (x1 - x0), y0 + f * (y1 - y0)))
            position += step
        next_at = position - length
    if resampled[-1] != xy[-1]:
        resampled.append(xy[-1])
    return resampled


def resampled_strokes(drawing: dict) -> list[list[tuple[float, float]]]:
    """Resample every stroke of a drawing separately."""
    return [resample_stroke(stroke["points"]) for stroke in drawing["strokes"]]


def point_directions(stroke: list[tuple[float, float]]) -> list[float | None]:
    """Direction of the ink at every point, in degrees between 0 and 180.

    Brief, section 4: the angle of the line from the point to the next point of
    the same stroke; for the last point, from the point before. Angles use the
    stored canvas x and y (y grows downwards) and are taken modulo 180, so the
    direction the stroke was drawn in does not matter. A single-point stroke
    has no direction (None).
    """
    if len(stroke) == 1:
        return [None]
    directions = []
    for i in range(len(stroke)):
        (xa, ya), (xb, yb) = (stroke[i], stroke[i + 1]) if i + 1 < len(stroke) else (stroke[i - 1], stroke[i])
        directions.append(math.degrees(math.atan2(yb - ya, xb - xa)) % 180.0)
    return directions


def orientation_value(angle: float, reference: float) -> float:
    """1 when the angle equals the reference, falling linearly to 0 at 45 degrees."""
    d = abs(angle - reference) % 180.0
    d = min(d, 180.0 - d)  # 170 and 0 degrees differ by 10, not 170
    return max(0.0, 1.0 - d / ANGLE_FALLOFF)


def grid_cell(v: float) -> int | None:
    """Grid cell of a normalized coordinate, or None when it lies outside -2.5 to +2.5."""
    cell = math.floor((v + GRID_RANGE) / (2 * GRID_RANGE) * GRID_SIZE)
    return cell if 0 <= cell < GRID_SIZE else None


def idm_features(drawing: dict, sigma: float, std_limit: float = 0.0) -> np.ndarray:
    """Return the 720 IDM feature values of one cleaned drawing.

    ``sigma`` is the width of the Gaussian blur, in cells of the 24 x 24 grid.
    ``std_limit`` is the lower limit for the standard deviation of x and of y, in
    canvas pixels: a smaller value is replaced by the limit. 0 means no limit.
    """
    strokes = resampled_strokes(drawing)

    # Normalize: centre of mass of all resampled points to (0, 0), each axis
    # divided by its own standard deviation (0 is replaced by 1 pixel).
    all_points = np.array([p for stroke in strokes for p in stroke])
    mean_x, mean_y = all_points.mean(axis=0)
    std_x, std_y = all_points.std(axis=0)
    # On a flat axis the mean has a rounding error too, which could move the ink
    # to the next cell, so the coordinate of the first point is used as the centre.
    if std_x <= ZERO_STD:
        mean_x, std_x = all_points[0, 0], MIN_STD
    if std_y <= ZERO_STD:
        mean_y, std_y = all_points[0, 1], MIN_STD
    std_x, std_y = max(std_x, std_limit), max(std_y, std_limit)

    # Five 24 x 24 grids: 0, 45, 90, 135 degrees, endpoint.
    # Rows follow y (row 0 at the top of the canvas), columns follow x.
    grids = np.zeros((5, GRID_SIZE, GRID_SIZE))
    for stroke in strokes:
        directions = point_directions(stroke)
        last = len(stroke) - 1
        for i, ((x, y), angle) in enumerate(zip(stroke, directions)):
            col = grid_cell((x - mean_x) / std_x)
            row = grid_cell((y - mean_y) / std_y)
            if col is None or row is None:
                continue  # brief, section 4: points outside the grid are left out
            # A single-point stroke (a tap) has orientation values 0.
            values = [0.0] * 4 if angle is None else [orientation_value(angle, r) for r in REFERENCE_ANGLES]
            values.append(1.0 if i == 0 or i == last else 0.0)  # endpoint value
            for k, value in enumerate(values):
                grids[k, row, col] = max(grids[k, row, col], value)

    # Blur, then keep the largest value of each 2 x 2 block.
    # mode="constant": outside the grid counts as empty (no ink), not as a mirror
    # of the grid. The brief does not name the edge mode; see the pull request.
    half = GRID_SIZE // 2
    images = []
    for grid in grids:
        blurred = gaussian_filter(grid, sigma=sigma, mode="constant", cval=0.0)
        images.append(blurred.reshape(half, 2, half, 2).max(axis=(1, 3)))

    # Read each 12 x 12 image row by row, in the order 0, 45, 90, 135, endpoint.
    return np.concatenate([image.ravel() for image in images])
