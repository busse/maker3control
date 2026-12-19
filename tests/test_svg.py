import math

import pytest

from maker3.geometry import Point
from maker3.svg import parse_path_d, parse_svg_paths


def test_absolute_line_square():
    polys = parse_path_d("M 0 0 L 10 0 L 10 10 L 0 10 Z")
    assert len(polys) == 1
    poly = polys[0]
    assert poly.closed is True
    assert poly.points[0] == Point(0, 0)
    assert poly.points[-1] == Point(0, 0)  # Z returns to start
    assert Point(10, 10) in poly.points


def test_relative_commands():
    polys = parse_path_d("m 1 1 l 2 0 l 0 2 z")
    poly = polys[0]
    assert poly.points[0] == Point(1, 1)
    assert poly.points[1] == Point(3, 1)
    assert poly.points[2] == Point(3, 3)


def test_horizontal_vertical():
    polys = parse_path_d("M 0 0 H 5 V 5 H 0 Z")
    pts = polys[0].points
    assert Point(5, 0) in pts and Point(5, 5) in pts and Point(0, 5) in pts


def test_implicit_lineto_after_moveto():
    # A second coordinate pair after M is an implicit L.
    polys = parse_path_d("M 0 0 1 1 2 2")
    assert polys[0].points == [Point(0, 0), Point(1, 1), Point(2, 2)]


def test_multiple_subpaths_split():
    polys = parse_path_d("M 0 0 L 1 0 M 5 5 L 6 5")
    assert len(polys) == 2
    assert polys[0].points[0] == Point(0, 0)
    assert polys[1].points[0] == Point(5, 5)


def test_cubic_curve_flattens_to_endpoint():
    polys = parse_path_d("M 0 0 C 0 10 10 10 10 0")
    end = polys[0].points[-1]
    assert math.isclose(end.x, 10.0) and math.isclose(end.y, 0.0)
    assert len(polys[0].points) > 3


def test_smooth_cubic_reflects_control():
    # Straight S after a straight C stays on the x-axis.
    polys = parse_path_d("M 0 0 C 1 0 2 0 3 0 S 5 0 6 0")
    assert all(math.isclose(p.y, 0.0) for p in polys[0].points)
    assert math.isclose(polys[0].points[-1].x, 6.0)


def test_parse_many():
    polys = parse_svg_paths(["M 0 0 L 1 1", "M 2 2 L 3 3"])
    assert len(polys) == 2


def test_arc_not_supported():
    with pytest.raises(NotImplementedError):
        parse_path_d("M 0 0 A 5 5 0 0 1 10 10")
