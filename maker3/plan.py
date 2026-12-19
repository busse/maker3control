"""Offline, absolute pen moves in mat inches. No serial or machine commands."""
import json
from math import dist, isfinite
import sys
import xml.etree.ElementTree as ET

from .geometry import scale, translate
from .job import MatSize, Tool, job_from_polylines
from .svg import parse_svg_paths


def pen_plan(svg, mat: MatSize, units_per_inch: float, x: float, y: float) -> dict:
    if not all(map(isfinite, (units_per_inch, x, y))) or units_per_inch <= 0:
        raise ValueError("provide a positive finite scale and finite offsets")
    root = ET.parse(svg).getroot()
    if root.tag.rsplit("}", 1)[-1] != "svg":
        raise ValueError("expected SVG root")
    paths = []
    for node in root.iter():
        tag = node.tag.rsplit("}", 1)[-1]
        if tag in ("title", "desc"):
            continue
        if node is not root and tag not in ("g", "path"):
            raise ValueError(f"unsupported element {tag}, convert artwork to plain paths")
        if any(k in node.attrib for k in ("transform", "clip-path", "mask", "style", "display", "visibility")):
            raise ValueError("flatten transformed, styled or hidden geometry first")
        if tag == "path":
            paths.append(node.get("d", ""))
    lines = parse_svg_paths(paths, tolerance=0.002 * units_per_inch)
    matrix = scale(1 / units_per_inch).then(translate(x, y))
    job = job_from_polylines(lines, Tool.PEN, mat, matrix)
    moves = []
    length = 0.0
    for line in job.tool_paths[0].polylines:
        points = []
        for p in line.points:
            if not (0 <= p.x <= mat.width_in and 0 <= p.y <= mat.height_in):
                raise ValueError("path outside nominal mat bounds")
            if not points or points[-1] != p:
                points.append(p)
        if len(points) < 2:
            continue
        moves.append(["move", *points[0]])
        for a, b in zip(points, points[1:]):
            moves.append(["draw", *b])
            length += dist(tuple(a), tuple(b))
        moves.append(["lift"])
    if not moves:
        raise ValueError("no drawable paths")
    return {"offline": True, "tool": "pen", "mat": mat.name, "units": "in",
            "drawLength": length, "moves": moves}


def run_plan(args, mat):
    try:
        plan = pen_plan(args.svg, mat, args.units_per_inch, args.x, args.y)
        print(json.dumps(plan, allow_nan=False))
    except (OSError, ET.ParseError, ValueError, NotImplementedError, OverflowError) as exc:
        print(f"Plan failed: {exc}", file=sys.stderr)
        return 1
    return 0
