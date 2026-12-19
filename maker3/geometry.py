"""2D geometry: points, 2x3 affine matrices, and flattened polylines.

Pure math, no I/O. This is the reusable core under both the SVG importer and the job model.
A `Matrix` here matches the `PBMatrix` 2x3 affine seen in `PBMatPathData`: [[a, c, e], [b, d, f]] applied as x' = a*x + c*y + e, y' = b*x + d*y + f.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def __iter__(self):
        yield self.x
        yield self.y


@dataclass(frozen=True)
class Matrix:
    """A 2x3 affine transform, column-vector convention (same shape as PBMatrix)."""

    a: float
    b: float
    c: float
    d: float
    e: float
    f: float

    def apply(self, point: Point) -> Point:
        return Point(
            self.a * point.x + self.c * point.y + self.e,
            self.b * point.x + self.d * point.y + self.f,
        )

    def then(self, outer: Matrix) -> Matrix:
        """Return the matrix equivalent to applying self, then `outer`."""
        return Matrix(
            a=outer.a * self.a + outer.c * self.b,
            b=outer.b * self.a + outer.d * self.b,
            c=outer.a * self.c + outer.c * self.d,
            d=outer.b * self.c + outer.d * self.d,
            e=outer.a * self.e + outer.c * self.f + outer.e,
            f=outer.b * self.e + outer.d * self.f + outer.f,
        )


def identity() -> Matrix:
    return Matrix(1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def translate(dx: float, dy: float) -> Matrix:
    return Matrix(1.0, 0.0, 0.0, 1.0, dx, dy)


def scale(sx: float, sy: float | None = None) -> Matrix:
    return Matrix(sx, 0.0, 0.0, sx if sy is None else sy, 0.0, 0.0)


@dataclass
class Polyline:
    """An open or closed run of straight segments (curves already flattened)."""

    points: list[Point]
    closed: bool = False

    def transformed(self, matrix: Matrix) -> Polyline:
        return Polyline([matrix.apply(p) for p in self.points], self.closed)

    def bounds(self) -> tuple[Point, Point] | None:
        if not self.points:
            return None
        xs = [p.x for p in self.points]
        ys = [p.y for p in self.points]
        return Point(min(xs), min(ys)), Point(max(xs), max(ys))


def flatten_cubic(
    start: Point, c1: Point, c2: Point, end: Point, tolerance: float = 0.05
) -> list[Point]:
    """Adaptively flatten one cubic Bezier to points, excluding `start`, including `end`.

    `tolerance` is the max allowed flatness error, in the same units as the inputs.
    """
    out: list[Point] = []

    def recurse(p0: Point, p1: Point, p2: Point, p3: Point, depth: int) -> None:
        if depth > 18 or _cubic_is_flat(p0, p1, p2, p3, tolerance):
            out.append(p3)
            return
        p01 = _mid(p0, p1)
        p12 = _mid(p1, p2)
        p23 = _mid(p2, p3)
        p012 = _mid(p01, p12)
        p123 = _mid(p12, p23)
        mid = _mid(p012, p123)
        recurse(p0, p01, p012, mid, depth + 1)
        recurse(mid, p123, p23, p3, depth + 1)

    recurse(start, c1, c2, end, 0)
    return out


def flatten_quadratic(
    start: Point, control: Point, end: Point, tolerance: float = 0.05
) -> list[Point]:
    """Flatten a quadratic Bezier by promoting it to a cubic."""
    c1 = Point(start.x + 2 / 3 * (control.x - start.x), start.y + 2 / 3 * (control.y - start.y))
    c2 = Point(end.x + 2 / 3 * (control.x - end.x), end.y + 2 / 3 * (control.y - end.y))
    return flatten_cubic(start, c1, c2, end, tolerance)


def _mid(p: Point, q: Point) -> Point:
    return Point((p.x + q.x) / 2, (p.y + q.y) / 2)


def _cubic_is_flat(p0: Point, p1: Point, p2: Point, p3: Point, tolerance: float) -> bool:
    d1 = _point_line_distance(p1, p0, p3)
    d2 = _point_line_distance(p2, p0, p3)
    return max(d1, d2) <= tolerance


def _point_line_distance(p: Point, a: Point, b: Point) -> float:
    dx, dy = b.x - a.x, b.y - a.y
    length = math.hypot(dx, dy)
    if length == 0:
        return math.hypot(p.x - a.x, p.y - a.y)
    return abs(dy * (p.x - a.x) - dx * (p.y - a.y)) / length
