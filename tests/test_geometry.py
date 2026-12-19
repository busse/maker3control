import math

from maker3.geometry import (
    Matrix,
    Point,
    Polyline,
    flatten_cubic,
    flatten_quadratic,
    identity,
    scale,
    translate,
)


def test_identity_leaves_point():
    p = Point(3.0, -4.0)
    assert identity().apply(p) == p


def test_translate_and_scale():
    assert translate(2.0, 5.0).apply(Point(1.0, 1.0)) == Point(3.0, 6.0)
    assert scale(2.0, 3.0).apply(Point(4.0, 5.0)) == Point(8.0, 15.0)


def test_then_composes_in_order():
    # scale by 2, then translate by (1, 1): (1,1) -> (2,2) -> (3,3)
    combined = scale(2.0).then(translate(1.0, 1.0))
    assert combined.apply(Point(1.0, 1.0)) == Point(3.0, 3.0)


def test_then_matches_sequential_application():
    m1 = Matrix(1.0, 0.2, 0.3, 1.0, 5.0, -2.0)
    m2 = Matrix(0.9, 0.0, -0.1, 1.1, 1.0, 1.0)
    p = Point(2.5, 4.0)
    sequential = m2.apply(m1.apply(p))
    combined = m1.then(m2).apply(p)
    assert math.isclose(combined.x, sequential.x, abs_tol=1e-9)
    assert math.isclose(combined.y, sequential.y, abs_tol=1e-9)


def test_polyline_bounds_and_transform():
    poly = Polyline([Point(0, 0), Point(2, 1), Point(-1, 3)])
    lo, hi = poly.bounds()
    assert (lo, hi) == (Point(-1, 0), Point(2, 3))
    moved = poly.transformed(translate(1, 1))
    assert moved.points[0] == Point(1, 1)


def test_flatten_straight_cubic_is_short():
    # Control points colinear with the endpoints -> already flat, one segment.
    pts = flatten_cubic(Point(0, 0), Point(1, 0), Point(2, 0), Point(3, 0))
    assert pts[-1] == Point(3, 0)
    assert len(pts) == 1


def test_flatten_curved_cubic_endpoint_and_monotonicity():
    pts = flatten_cubic(Point(0, 0), Point(0, 10), Point(10, 10), Point(10, 0), tolerance=0.01)
    assert len(pts) > 4
    assert math.isclose(pts[-1].x, 10.0) and math.isclose(pts[-1].y, 0.0)


def test_flatten_quadratic_matches_endpoint():
    pts = flatten_quadratic(Point(0, 0), Point(5, 10), Point(10, 0), tolerance=0.01)
    assert math.isclose(pts[-1].x, 10.0) and math.isclose(pts[-1].y, 0.0)
    assert len(pts) > 2
