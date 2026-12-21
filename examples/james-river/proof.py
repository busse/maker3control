"""Generate and check the James River bench proof. Python 3.12 + Shapely 2."""
from math import cos, sin, radians
from pathlib import Path

from shapely import affinity, set_precision
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

OUT = Path(__file__).parent
THROW = 16  # millimetres, centre to crank pin
PIN = 6
AXLE = 10
PLAY = 1  # total slot clearance
CX, CY = 120, 58
R = 49


def rect(x, y, w, h):
    return box(x, y, x + w, y + h)


def disk(x, y, d):
    return Point(x, y).buffer(d / 2, quad_segs=24)


def shift(g, x, y):
    return affinity.translate(g, x, y)


def wheel():
    w = disk(0, 0, 2 * R) - disk(0, 0, AXLE) - disk(THROW, 0, PIN)
    for i in range(12):
        def polar(r, a):
            t = radians(30 * i + a)
            return r * cos(t), r * sin(t)
        window = Polygon([polar(23, 5), polar(23, 25)] +
                         [polar(41, a) for a in range(27, 2, -2)])
        w -= window
    return w


def slider():
    half = (PIN + PLAY) / 2
    slot = LineString([(CX, CY - THROW - 2), (CX, CY + THROW + 2)]).buffer(half)
    s = (rect(20, 84, 200, 30) | rect(110, 32, 20, 54)) - slot
    for y, start in [(93, 30), (105, 40)]:
        for x in range(start, 196, 30):
            points = [(x + k, y + 2 * sin(radians(k * 18))) for k in range(21)]
            s -= LineString(points).buffer(1.6, quad_segs=6)
    return s


board = rect(0, 0, 240, 130) - disk(CX, CY, AXLE + .8)
rotor = wheel()
yoke = slider()
crank = disk(0, 0, 72) - disk(0, 0, AXLE) - disk(25, 0, 10)
feet = [rect(x, y, 14, 10) for x in (42, 184) for y in (73, 115)]
bridges = [rect(x, 73, 14, 52) for x in (42, 184)]


def check_motion():
    # 2D projection. Only compare parts which share a depth plane.
    for degree in range(360):
        a = radians(degree)
        dx, dy = THROW * cos(a), THROW * sin(a)
        moving = shift(yoke, dx, 0)
        pin = disk(CX + dx, CY + dy, PIN)
        assert moving.distance(pin) > .48
        assert any(Polygon(h).contains(pin) for h in moving.interiors)
        for drift in (-1, 1):
            assert any(Polygon(h).contains(shift(pin, 0, drift)) for h in moving.interiors)
        assert rect(0, 0, 240, 130).contains(moving)
        for foot in feet:
            assert moving.distance(foot) >= .99
            assert Point(CX, CY).distance(foot) > R
        for bridge in bridges:
            assert moving.bounds[0] < bridge.bounds[0] < bridge.bounds[2] < moving.bounds[2]
    print('360 positions checked, stroke', 2 * THROW, 'mm')


def path(g):
    def loop(ring):
        pts = [f'{round(x*100)} {round(y*100)}' for x, y in ring.coords[:-1]]
        return 'M' + ' L'.join(pts) + ' Z'
    g = orient(g)
    return ' '.join(loop(r) for r in [g.exterior, *g.interiors])


def sheet(name, color, parts):
    shapes = [set_precision(p, .01) for p in parts]
    for i, p in enumerate(shapes):
        assert p.is_valid and p.geom_type == 'Polygon' and not p.is_empty
        assert p.buffer(-.95).geom_type == 'Polygon' and not p.buffer(-.95).is_empty
        assert all(p.distance(q) >= 2 for q in shapes[:i])
    w, h = (max(p.bounds[i] for p in shapes) for i in (2, 3))
    assert all(rect(0, 0, 280, 280).covers(p) for p in shapes)
    d = ' '.join(path(p) for p in shapes)
    print(name, len(parts), 'parts', w, h, 'mm')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w/25.4:.6f}in" '
            f'height="{h/25.4:.6f}in" viewBox="0 0 {round(w*100)} {round(h*100)}">\n'
            f'  <path id="CUT-{name}" fill="{color}" fill-rule="evenodd" d="{d}"/>\n</svg>\n')


def sheets():
    yield '01-frame', '#17324a', [board, shift(board, 0, 134)]
    yield '02-drive', '#ca8130', [
        shift(rotor, 49, 49), shift(rotor, 151, 49),
        shift(yoke, -20, 70), shift(yoke, -20, 156),
        shift(crank, 241, 36), shift(crank, 241, 112)]
    pieces = [rect(18 * i, 14 * j, 14, 10) for i in range(7) for j in range(4)]
    pieces += [rect(126 + 18 * i, 0, 14, 52) for i in range(4)]
    pieces += [disk(x, 12, 24) - disk(x, 12, AXLE + .8) for x in (210, 238)]
    pieces += [disk(210, 40, 16), disk(238, 40, 20)]
    pieces += [rect(0, 60, 120, 15), rect(0, 80, 120, 6), rect(0, 91, 120, 24)]
    coupon = rect(130, 60, 120, 30)
    for x, d in zip((142, 161, 180, 199, 218, 237), (6, 6.5, 7, 10, 10.4, 10.8)):
        coupon -= disk(x, 75, d)
    yield '03-fit', '#267c79', pieces + [coupon]


if __name__ == '__main__':
    import sys
    check_motion()
    for name, color, parts in sheets():
        svg = sheet(name, color, parts)
        dest = OUT / (name + '.svg')
        if '--check' in sys.argv:
            assert dest.read_text() == svg, name
        else:
            dest.write_text(svg)
