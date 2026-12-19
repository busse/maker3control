"""The job model: tool-paths placed on a mat, independent of any wire protocol.

This mirrors the shape of `PBMatCutExecutionPlan` / `PBMatPathData`
at the level we can build cleanly today: a set of tool-paths, each a list of polylines in mat
coordinates, with a tool and optional pressure. It stops short of emitting the on-wire
`DrawVector` opcode stream, because that lives inside the encrypted session (out of scope here).

Units
-----
Mat coordinates here are in **inches**, origin at the mat's top-left, x right, y down — the
natural frame for placing SVG content on a mat. The conversion from mat inches to the machine's
own float units (`DrawVectorFloat`) is **not yet known** and
is intentionally not applied here. `to_machine_units` is left as a documented stub.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from maker3.geometry import Matrix, Point, Polyline, identity


class Tool(Enum):
    """Physical tool. Only the pen is intended for the first live tests."""

    PEN = "pen"
    FINE_POINT_BLADE = "fine_point_blade"


@dataclass(frozen=True)
class MatSize:
    """A standard Cricut mat, in inches. The usable cut area is inset from the mat edge."""

    width_in: float
    height_in: float
    name: str = ""


MAT_12X12 = MatSize(12.0, 12.0, "12x12")
MAT_12X24 = MatSize(12.0, 24.0, "12x24")


@dataclass
class ToolPath:
    tool: Tool
    polylines: list[Polyline]
    custom_pressure: int | None = None  # None = use the tool/material default

    def transformed(self, matrix: Matrix) -> ToolPath:
        return ToolPath(
            self.tool,
            [p.transformed(matrix) for p in self.polylines],
            self.custom_pressure,
        )


@dataclass
class Job:
    """A full job: tool-paths on a mat, in mat inches."""

    mat: MatSize
    tool_paths: list[ToolPath] = field(default_factory=list)

    def bounds(self) -> tuple[Point, Point] | None:
        corners: list[Point] = []
        for tp in self.tool_paths:
            for poly in tp.polylines:
                b = poly.bounds()
                if b is not None:
                    corners.extend(b)
        if not corners:
            return None
        xs = [p.x for p in corners]
        ys = [p.y for p in corners]
        return Point(min(xs), min(ys)), Point(max(xs), max(ys))

    def fits_mat(self) -> bool:
        b = self.bounds()
        if b is None:
            return True
        lo, hi = b
        return lo.x >= 0 and lo.y >= 0 and hi.x <= self.mat.width_in and hi.y <= self.mat.height_in

    def segment_count(self) -> int:
        return sum(
            max(len(poly.points) - 1, 0)
            for tp in self.tool_paths
            for poly in tp.polylines
        )


def job_from_polylines(
    polylines: list[Polyline],
    tool: Tool,
    mat: MatSize = MAT_12X12,
    placement: Matrix | None = None,
) -> Job:
    """Build a single-tool job from polylines, optionally placing them with a transform."""
    matrix = placement or identity()
    path = ToolPath(tool, [p.transformed(matrix) for p in polylines])
    return Job(mat=mat, tool_paths=[path])


def to_machine_units(job: Job) -> None:
    """Convert mat inches to the machine's DrawVectorFloat units.

    BLOCKED: the machine-unit scale and origin are not yet recovered from capture (steps vs mm,
    and where the machine's zero sits relative to the mat). Do not guess and send motion — that
    would require calibrated hardware support.
    """
    raise NotImplementedError(
        "machine-unit conversion is unknown until DrawVectorFloat units are captured"
    )
