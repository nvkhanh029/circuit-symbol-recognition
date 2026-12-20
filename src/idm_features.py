"""IDM feature images for the SVM (task S1 of the trained classifier brief).

Method: Ouyang and Davis, "A Visual Approach to Sketched Symbol Recognition",
IJCAI 2009, sections 2.1 to 2.3. The details the paper does not give are
fixed in section 4 of the brief; each one is named in a comment below.

Steps written so far:
1. Resample every stroke: one point every 1 canvas pixel along the ink.
2. Give every point four orientation values (0, 45, 90 and 135 degrees),
   from the direction of the ink at that point.

Input used: x and y of each point and the stroke it belongs to. Time and
device are not used.
"""

from __future__ import annotations

import math

RESAMPLE_STEP = 1.0  # canvas pixels between resampled points
REFERENCE_ANGLES = (0.0, 45.0, 90.0, 135.0)  # degrees
ANGLE_FALLOFF = 45.0  # degrees at which an orientation value reaches 0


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
