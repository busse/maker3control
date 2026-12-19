import pytest

from maker3.geometry import Point, Polyline, scale, translate
from maker3.job import (
    MAT_12X12,
    MAT_12X24,
    Job,
    Tool,
    ToolPath,
    job_from_polylines,
    to_machine_units,
)


def _unit_square() -> Polyline:
    return Polyline([Point(0, 0), Point(1, 0), Point(1, 1), Point(0, 1), Point(0, 0)], closed=True)


def test_job_from_polylines_single_tool():
    job = job_from_polylines([_unit_square()], Tool.PEN)
    assert job.mat is MAT_12X12
    assert len(job.tool_paths) == 1
    assert job.tool_paths[0].tool is Tool.PEN


def test_bounds_and_segment_count():
    job = job_from_polylines([_unit_square()], Tool.PEN)
    lo, hi = job.bounds()
    assert (lo, hi) == (Point(0, 0), Point(1, 1))
    assert job.segment_count() == 4  # 5 points, closed square = 4 segments


def test_fits_mat_true_and_false():
    inside = job_from_polylines([_unit_square()], Tool.PEN, MAT_12X12)
    assert inside.fits_mat() is True

    off = job_from_polylines([_unit_square()], Tool.PEN, MAT_12X12, placement=translate(11.5, 0))
    assert off.fits_mat() is False  # extends to x=12.5 > 12


def test_placement_transform_applied():
    job = job_from_polylines([_unit_square()], Tool.PEN, placement=scale(2.0))
    lo, hi = job.bounds()
    assert hi == Point(2, 2)


def test_toolpath_transformed():
    tp = ToolPath(Tool.PEN, [_unit_square()])
    moved = tp.transformed(translate(1, 1))
    assert moved.polylines[0].points[0] == Point(1, 1)
    assert moved.tool is Tool.PEN


def test_empty_job_bounds_and_fit():
    job = Job(mat=MAT_12X24)
    assert job.bounds() is None
    assert job.fits_mat() is True
    assert job.segment_count() == 0


def test_to_machine_units_is_blocked():
    job = job_from_polylines([_unit_square()], Tool.PEN)
    with pytest.raises(NotImplementedError):
        to_machine_units(job)
