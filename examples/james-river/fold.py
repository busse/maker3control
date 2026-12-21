"""Test 03. Fold-up crown and one-piece side-shaft support. Millimetres."""
import math
import sys
from shapely import union_all, set_precision
from drive import turn
from proof import OUT, rect, disk, shift, sheet, check_motion

N = 16
STEP = 360/N
R = 40
W = 6
H = 9.5
FACE = 27
X = 39
T = .30


def envelope(a):
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    half = abs(c)*W/2 + abs(s)*T/2
    return rect(FACE-H, R*s-half, H, 2*half)


def gear():
    swept = union_all([turn(envelope(i/10), -2*i/10) for i in range(-360, 361)])
    gap = swept.buffer(.42).simplify(.015)
    return disk(0, 0, 46) - disk(0, 0, 10) - union_all(
        [turn(gap, 2*i*STEP) for i in range(N//2)])


pinion = gear()
crown = disk(0, 0, 80) - disk(0, 0, 10)
tab = rect(R-T/2, -W/2, T, W)


def check_mesh():
    g = set_precision(pinion, .01)
    assert g.is_valid and len(g.interiors) == 1
    assert g.buffer(-1).geom_type == 'Polygon'
    minimum = 100
    for i in range(450):
        a = i/20
        tooth = turn(g, 2*a)
        for b in (a-2*STEP, a-STEP, a, a+STEP):
            minimum = min(minimum, tooth.distance(envelope(b)))
        for width in (2.2, 2.4, 2.6):
            # Finite input face clips the tangential span of each upright tab.
            band = rect(X-width/2, -50, width, 100)
            active = []
            for b in (a-STEP, a):
                q = turn(tab, b) & band
                if not q.is_empty:
                    _, lo, _, hi = q.bounds
                    active.append(rect(FACE-H, lo, H, hi-lo))
            for delta in (-3, 3):
                test = turn(tooth, delta)
                assert any(test.intersects(s) for s in active), (a, width, delta)
    assert minimum > .35
    print(f'450 phase samples. Minimum nominal projected clearance {minimum:.3f} mm.')



def layout():
    # Folds form a 45 mm bridge with 40 mm walls and two 10 mm feet.
    cuts, scores = [], []
    wings = [turn(rect(39, -3, 10.5, 6), i*STEP) for i in range(N)]
    cuts.append(shift(crown | union_all(wings), 50, 49.5))
    for i in range(N):
        a = math.radians(i*STEP)
        scores.append([(50+40*math.cos(a)-y*math.sin(a),
                        49.5+40*math.sin(a)+y*math.cos(a)) for y in (-2.8, 2.8)])
    cuts += [disk(x, 40, 78)-disk(x, 40, 10) for x in (142, 223)]
    cuts += [rect(0, 103, 125, 105)]
    cuts += [shift(pinion, x, y) for x in (151, 200, 249) for y in (126, 175)]
    cuts += [shift(pinion, x, 233) for x in (175, 224)]
    cuts += [rect(0, 212, 145, 36)-disk(38.2, 230, 10.6)-disk(106.8, 230, 10.6)]
    scores += [[(x, 212.4), (x, 247.6)] for x in (10, 50, 95, 135)]
    cuts += [disk(266, y, 19)-disk(266, y, 10.6) for y in (220, 244)]
    cuts += [rect(x, 260, 76, 7) for x in (0, 80)]
    return cuts, scores


def make():
    cuts, lines = layout()
    assert len(lines) == 20 and len(cuts) == 17
    from shapely.geometry import LineString
    for i, line in enumerate(lines):
        assert cuts[0 if i < N else 12].contains(LineString(line))
    data = sheet('06-fold', '#ce8532', cuts)
    marks = ' '.join(f'M{round(x*100)} {round(y*100)} L{round(u*100)} {round(v*100)}'
                     for (x, y), (u, v) in lines)
    score = f'  <path id="SCORE-06" d="{marks}" stroke="#ed6546" stroke-width="2" fill="none"/>'
    return data.replace('</svg>', score + '\n</svg>')


if __name__ == '__main__':
    check_motion()
    check_mesh()
    svg = make()
    dest = OUT / '06-fold.svg'
    if '--check' in sys.argv:
        assert dest.read_text() == svg
    else:
        dest.write_text(svg)
