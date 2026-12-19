"""Check the published geometry without a cutter, network or design application."""
from math import atan, pi
from xml.etree import ElementTree as ET

import pytest

from maker3.svg import parse_path_d
from tools.observatory import (BAND, CIRC, COLLAR, HEIGHT, INNER, K, LAP, PARTS,
                               ROOT, SIDE, levels, motifs, sleeve, svg)


@pytest.mark.parametrize("part,counts", list(zip(PARTS, [(135, 8), (17, 56), (9, 0)])))
def test_export(part, counts):
    name, color, build = part
    source = (ROOT / (name + ".svg")).read_text()
    assert source == svg(name, color, build())
    root = ET.fromstring(source)
    assert len(root) == (2 if counts[1] else 1)
    w, h = map(float, root.get("viewBox").split()[2:])
    assert 0 < w <= 11500 and 0 < h <= 11500
    for dim, size in zip(("width", "height"), (w, h)):
        assert float(root.get(dim).removesuffix("in")) == pytest.approx(size / 1000)
    for i, layer in enumerate(root):
        assert layer.get("id").startswith(("CUT-", "SCORE-")[i])
        paths = parse_path_d(layer.get("d"))
        assert len(paths) == counts[i]
        for line in paths:
            assert line.closed == (i == 0)
            assert len(line.points) >= 4 if i == 0 else len(line.points) == 2
            assert all(a != b for a, b in zip(line.points, line.points[1:]))
            assert all(0 <= p.x <= w and 0 <= p.y <= h for p in line.points)


def test_fit_and_seams():
    assert .07 < SIDE/(2*K) - CIRC/(2*pi) < .09
    assert .04 < (COLLAR-SIDE)/(2*K) < .06
    assert 0 < HEIGHT-INNER < BAND
    assert list(levels())[-1][0] > .19
    cuts, scores = sleeve()
    assert not scores
    assert all(LAP < x < CIRC for window in cuts[1:] for x,y in window)


def test_shutter_alignment():
    # Radial sight lines in plan view. Both parts stand on the same surface.
    windows = sleeve()[0][1:]
    for i, window in enumerate(windows):
        mid = (min(x for x,y in window) + max(x for x,y in window))/2
        assert mid == pytest.approx((i+.5)*CIRC/8+.05)
        top, bottom = [fn(y for x,y in window) + HEIGHT-INNER for fn in (min,max)]
        for j, poly in enumerate(list(motifs(i))[:7]):
            for x,y in poly:
                dx = CIRC/(2*pi)*atan(x/(SIDE/(2*K)))
                # All target points lie within the straight sides of the slot.
                assert abs(dx) < .40-.12
                assert (top < y < bottom) == ((j < 5) == (i%2 == 0))
