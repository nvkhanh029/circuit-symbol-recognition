"""

/**
 * The $P Point-Cloud Recognizer (JavaScript version)
 *
 *  Radu-Daniel Vatavu, Ph.D.
 *  University Stefan cel Mare of Suceava
 *  Suceava 720229, Romania
 *  vatavu@eed.usv.ro
 *
 *  Lisa Anthony, Ph.D.
 *  UMBC
 *  Information Systems Department
 *  1000 Hilltop Circle
 *  Baltimore, MD 21250
 *  lanthony@umbc.edu
 *
 *  Jacob O. Wobbrock, Ph.D.
 *  The Information School
 *  University of Washington
 *  Seattle, WA 98195-2840
 *  wobbrock@uw.edu
 *
 * The academic publication for the $P recognizer, and what should be
 * used to cite it, is:
 *
 *     Vatavu, R.-D., Anthony, L. and Wobbrock, J.O. (2012).
 *     Gestures as point clouds: A $P recognizer for user interface
 *     prototypes. Proceedings of the ACM Int'l Conference on
 *     Multimodal Interfaces (ICMI '12). Santa Monica, California
 *     (October 22-26, 2012). New York: ACM Press, pp. 273-280.
 *     https://dl.acm.org/citation.cfm?id=2388732
 *
 * This software is distributed under the "New BSD License" agreement:
 *
 * Copyright (C) 2012, Radu-Daniel Vatavu, Lisa Anthony, and
 * Jacob O. Wobbrock. All rights reserved. Last updated July 14, 2018.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions are met:
 *    * Redistributions of source code must retain the above copyright
 *      notice, this list of conditions and the following disclaimer.
 *    * Redistributions in binary form must reproduce the above copyright
 *      notice, this list of conditions and the following disclaimer in the
 *      documentation and/or other materials provided with the distribution.
 *    * Neither the names of the University Stefan cel Mare of Suceava,
 *	University of Washington, nor UMBC, nor the names of its contributors
 *	may be used to endorse or promote products derived from this software
 *	without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS
 * IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO,
 * THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
 * PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL Radu-Daniel Vatavu OR Lisa Anthony
 * OR Jacob O. Wobbrock BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
 * EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT
 * OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
 * INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT,
 * STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY
 * OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF
 * SUCH DAMAGE.
**/
"""

# Python port of the official pdollar.js. Only the Python standard library is
# used. The algorithm and the order of the arithmetic follow the official code.

from __future__ import annotations

import math


class Point:
    """One point of a drawing: its position and the stroke it belongs to.

    ``id`` is the stroke number (1, 2, ...), as ``ID`` in the official code.
    """

    __slots__ = ("x", "y", "id")

    def __init__(self, x: float, y: float, id: int):
        self.x = x
        self.y = y
        self.id = id


class PointCloud:
    """A template: the resampled, scaled and centred points of one drawing."""

    def __init__(self, name: str, points: list[Point], num_points: int = 32):
        self.name = name
        self.points = resample(points, num_points)
        self.points = scale(self.points)
        self.points = translate_to(self.points, Point(0.0, 0.0, 0))


class Result:
    """The label chosen by the recognizer and its score (0 to 1)."""

    __slots__ = ("name", "score")

    def __init__(self, name: str, score: float):
        self.name = name
        self.score = score


class PDollarRecognizer:
    """The $P recognizer. Templates are added with ``add_gesture``.

    ``num_points`` is the number of points every drawing is resampled to
    (32 in the official code).
    """

    def __init__(self, num_points: int = 32):
        self.num_points = num_points
        self.point_clouds: list[PointCloud] = []

    def add_gesture(self, name: str, points: list[Point]) -> int:
        """Add one template and return how many templates now have this name."""
        self.point_clouds.append(PointCloud(name, points, self.num_points))
        return sum(1 for cloud in self.point_clouds if cloud.name == name)

    def recognize(self, strokes: list[list[list[float]]]) -> Result:
        """Recognize one drawing given as strokes of ``[x, y, ...]`` points."""
        return self.recognize_points(points_from_strokes(strokes))

    def recognize_points(self, points: list[Point]) -> Result:
        """Recognize one drawing given as a flat list of points."""
        points = resample(points, self.num_points)
        points = scale(points)
        points = translate_to(points, Point(0.0, 0.0, 0))

        best = math.inf
        best_index = -1
        for i, cloud in enumerate(self.point_clouds):
            d = greedy_cloud_match(points, cloud)
            if d < best:
                best = d
                best_index = i
        if best_index == -1:
            return Result("No match.", 0.0)
        name = self.point_clouds[best_index].name
        return Result(name, 1.0 / best if best > 1.0 else 1.0)


def points_from_strokes(strokes: list[list[list[float]]]) -> list[Point]:
    """Turn strokes of ``[x, y, ...]`` points into one flat point list.

    The stroke number starts at 1, as in the official code. Extra values in a
    point (for example the time) are ignored.
    """
    points: list[Point] = []
    for stroke_id, stroke in enumerate(strokes, start=1):
        for point in stroke:
            points.append(Point(float(point[0]), float(point[1]), stroke_id))
    return points


def greedy_cloud_match(points: list[Point], cloud: PointCloud) -> float:
    """Smallest cloud distance over several starting points, both directions."""
    e = 0.50
    step = math.floor(math.pow(len(points), 1.0 - e))
    best = math.inf
    for i in range(0, len(points), step):
        d1 = cloud_distance(points, cloud.points, i)
        d2 = cloud_distance(cloud.points, points, i)
        best = min(best, min(d1, d2))
    return best


def cloud_distance(pts1: list[Point], pts2: list[Point], start: int) -> float:
    """Sum of weighted distances from each point of ``pts1`` to its nearest
    still unused point of ``pts2``, starting at ``start``."""
    matched = [False] * len(pts1)
    total = 0.0
    i = start
    while True:
        index = -1
        smallest = math.inf
        for j in range(len(matched)):
            if not matched[j]:
                d = distance(pts1[i], pts2[j])
                if d < smallest:
                    smallest = d
                    index = j
        matched[index] = True
        weight = 1.0 - ((i - start + len(pts1)) % len(pts1)) / len(pts1)
        total += weight * smallest
        i = (i + 1) % len(pts1)
        if i == start:
            break
    return total


def resample(points: list[Point], n: int) -> list[Point]:
    """Resample a drawing to exactly ``n`` points, evenly spaced along the ink.

    Distance is only measured between points of the same stroke, so a pen lift
    is not treated as ink. Points are inserted into the list as in the
    official code.
    """
    points = list(points)
    interval = path_length(points) / (n - 1)
    accumulated = 0.0
    new_points = [points[0]]
    i = 1
    while i < len(points):  # len(points) grows when a point is inserted
        if points[i].id == points[i - 1].id:
            d = distance(points[i - 1], points[i])
            if accumulated + d >= interval:
                qx = points[i - 1].x + ((interval - accumulated) / d) * (points[i].x - points[i - 1].x)
                qy = points[i - 1].y + ((interval - accumulated) / d) * (points[i].y - points[i - 1].y)
                q = Point(qx, qy, points[i].id)
                new_points.append(q)
                points.insert(i, q)
                accumulated = 0.0
            else:
                accumulated += d
        i += 1
    if len(new_points) == n - 1:
        last = points[-1]
        new_points.append(Point(last.x, last.y, last.id))
    return new_points


def scale(points: list[Point]) -> list[Point]:
    """Scale the points so that the longer side of their box is 1."""
    min_x = math.inf
    max_x = -math.inf
    min_y = math.inf
    max_y = -math.inf
    for point in points:
        min_x = min(min_x, point.x)
        min_y = min(min_y, point.y)
        max_x = max(max_x, point.x)
        max_y = max(max_y, point.y)

    size = max(max_x - min_x, max_y - min_y)
    new_points: list[Point] = []
    for point in points:
        qx = (point.x - min_x) / size
        qy = (point.y - min_y) / size
        new_points.append(Point(qx, qy, point.id))
    return new_points


def translate_to(points: list[Point], target: Point) -> list[Point]:
    """Move the points so that their centroid is at ``target``."""
    c = centroid(points)
    new_points: list[Point] = []
    for point in points:
        qx = point.x + target.x - c.x
        qy = point.y + target.y - c.y
        new_points.append(Point(qx, qy, point.id))
    return new_points


def centroid(points: list[Point]) -> Point:
    """Average position of the points."""
    x = 0.0
    y = 0.0
    for point in points:
        x += point.x
        y += point.y
    x /= len(points)
    y /= len(points)
    return Point(x, y, 0)


def path_length(points: list[Point]) -> float:
    """Length of the ink: only distances between points of the same stroke."""
    total = 0.0
    for i in range(1, len(points)):
        if points[i].id == points[i - 1].id:
            total += distance(points[i - 1], points[i])
    return total


def distance(p1: Point, p2: Point) -> float:
    """Euclidean distance between two points."""
    dx = p2.x - p1.x
    dy = p2.y - p1.y
    return math.sqrt(dx * dx + dy * dy)
