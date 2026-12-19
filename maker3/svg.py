"""Minimal SVG `path` importer: a path's `d` attribute -> flattened polylines.

Supports the common path commands (M/m, L/l, H/h, V/v, C/c, S/s, Q/q, T/t, Z/z). Arcs
(A/a) are not yet supported and raise. This is pure parsing + the geometry module's curve
flattening; it reads no files and talks to no device.

Coordinates come out in whatever units the SVG uses (typically px/user units). Mapping those
to mat coordinates, and mat coordinates to machine units, is the job layer's concern — and the
machine-unit scale is still an open capture question (see job.py).
"""

from __future__ import annotations

from math import isfinite
import re

from maker3.geometry import Point, Polyline, flatten_cubic, flatten_quadratic

_TOKEN = re.compile(r"[MmLlHhVvCcSsQqTtZzAa]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_CURVE_COMMANDS = set("CcSsQqTt")


def parse_svg_paths(d_attributes: list[str], tolerance: float = 0.05) -> list[Polyline]:
    """Parse several path `d` strings, returning all their polylines in order."""
    polylines: list[Polyline] = []
    for d in d_attributes:
        polylines.extend(parse_path_d(d, tolerance))
    return polylines


def parse_path_d(d: str, tolerance: float = 0.05) -> list[Polyline]:
    if _TOKEN.sub("", d).replace(",", "").strip():
        raise ValueError("unsupported SVG path syntax")
    tokens = _TOKEN.findall(d)
    if tokens and tokens[0] not in ("M", "m"):
        raise ValueError("path must begin with a move")
    reader = _Reader(tokens)

    polylines: list[Polyline] = []
    current: list[Point] = []
    start_point = Point(0.0, 0.0)
    cursor = Point(0.0, 0.0)
    # Reflection control point from the previous curve, for S/T smooth commands.
    last_cubic_control: Point | None = None
    last_quad_control: Point | None = None
    command = ""

    def flush(closed: bool) -> None:
        nonlocal current
        if len(current) >= 2:
            polylines.append(Polyline(current, closed))
        current = []

    while reader.has_command():
        command = reader.read_command()
        upper = command.upper()
        relative = command.islower()

        if upper == "M":
            flush(closed=False)
            cursor = reader.point(cursor if relative else None)
            start_point = cursor
            current = [cursor]
            last_cubic_control = last_quad_control = None
            # Subsequent implicit coordinate pairs after M are treated as L.
            while reader.peek_is_number():
                cursor = reader.point(cursor if relative else None)
                current.append(cursor)
            continue

        if upper == "Z":
            if current:
                current.append(start_point)
                flush(closed=True)
            cursor = start_point
            last_cubic_control = last_quad_control = None
            continue

        if not reader.peek_is_number():
            raise ValueError("missing path coordinates")
        if not current:
            current = [cursor]
            start_point = cursor
        while reader.peek_is_number():
            if upper == "L":
                cursor = reader.point(cursor if relative else None)
                current.append(cursor)
            elif upper == "H":
                x = reader.number() + (cursor.x if relative else 0.0)
                cursor = Point(x, cursor.y)
                current.append(cursor)
            elif upper == "V":
                y = reader.number() + (cursor.y if relative else 0.0)
                cursor = Point(cursor.x, y)
                current.append(cursor)
            elif upper == "C":
                c1 = reader.point(cursor if relative else None)
                c2 = reader.point(cursor if relative else None)
                end = reader.point(cursor if relative else None)
                current.extend(flatten_cubic(cursor, c1, c2, end, tolerance))
                cursor, last_cubic_control = end, c2
            elif upper == "S":
                c1 = _reflect(last_cubic_control, cursor)
                c2 = reader.point(cursor if relative else None)
                end = reader.point(cursor if relative else None)
                current.extend(flatten_cubic(cursor, c1, c2, end, tolerance))
                cursor, last_cubic_control = end, c2
            elif upper == "Q":
                control = reader.point(cursor if relative else None)
                end = reader.point(cursor if relative else None)
                current.extend(flatten_quadratic(cursor, control, end, tolerance))
                cursor, last_quad_control = end, control
            elif upper == "T":
                control = _reflect(last_quad_control, cursor)
                end = reader.point(cursor if relative else None)
                current.extend(flatten_quadratic(cursor, control, end, tolerance))
                cursor, last_quad_control = end, control
            elif upper == "A":
                raise NotImplementedError("SVG elliptical arc (A/a) is not supported yet")
            else:
                raise ValueError(f"unexpected path command {command!r}")

            if upper not in ("C", "S"):
                last_cubic_control = None
            if upper not in ("Q", "T"):
                last_quad_control = None

    flush(closed=False)
    return polylines


def _reflect(control: Point | None, cursor: Point) -> Point:
    if control is None:
        return cursor
    return Point(2 * cursor.x - control.x, 2 * cursor.y - control.y)


class _Reader:
    def __init__(self, tokens: list[str]):
        self._tokens = tokens
        self._i = 0

    def has_command(self) -> bool:
        return self._i < len(self._tokens)

    def read_command(self) -> str:
        token = self._tokens[self._i]
        if not token[0].isalpha():
            raise ValueError(f"expected a path command, got {token!r}")
        self._i += 1
        return token

    def peek_is_number(self) -> bool:
        return self._i < len(self._tokens) and not self._tokens[self._i][0].isalpha()

    def number(self) -> float:
        if not self.has_command():
            raise ValueError("incomplete path coordinates")
        token = self._tokens[self._i]
        if token[0].isalpha():
            raise ValueError(f"expected a number, got command {token!r}")
        self._i += 1
        value = float(token)
        if not isfinite(value):
            raise ValueError("nonfinite path coordinate")
        return value

    def point(self, relative_to: Point | None) -> Point:
        x = self.number()
        y = self.number()
        if relative_to is not None:
            return Point(relative_to.x + x, relative_to.y + y)
        return Point(x, y)
