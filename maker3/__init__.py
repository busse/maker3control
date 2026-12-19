"""Maker 3 geometry, offline planning and experimental serial status.

The package does not transmit jobs. Serial setup can change machine state.
"""

from maker3.geometry import Matrix, Point, Polyline, identity, scale, translate
from maker3.job import Job, MatSize, Tool, ToolPath
from maker3.svg import parse_svg_paths

__all__ = [
    "Matrix",
    "Point",
    "Polyline",
    "identity",
    "scale",
    "translate",
    "Job",
    "MatSize",
    "Tool",
    "ToolPath",
    "parse_svg_paths",
]

__version__ = "0.1.0a1"
