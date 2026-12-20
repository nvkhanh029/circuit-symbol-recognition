"""IDM feature images for the SVM (task S1 of the trained classifier brief).

Method: Ouyang and Davis, "A Visual Approach to Sketched Symbol Recognition",
IJCAI 2009, sections 2.1 to 2.3. The details the paper does not give are
fixed in section 4 of the brief; each one is named in a comment below.

Step written so far:
1. Resample every stroke: one point every 1 canvas pixel along the ink.

Input used: x and y of each point and the stroke it belongs to. Time and
device are not used.
"""

from __future__ import annotations

import math

RESAMPLE_STEP = 1.0  # canvas pixels between resampled points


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
