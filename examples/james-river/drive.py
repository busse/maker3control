"""Right-angle cardstock transmission for the James River bench. All lengths in mm."""
import math
import sys
from shapely import affinity, union_all, set_precision
from proof import OUT, disk, rect, sheet, shift, check_motion

PITCH = 40
DIAMETER = 5
TIP = 17.5
CLEARANCE = .35
TEETH = 10
PEGS = 20


def turn(g, a):
    return affinity.rotate(g, a, origin=(0, 0))


def peg_envelope(a):
    # In the pinion plane, u points toward the frame, v points down.
    # Ignore radial runout of the peg circle for a conservative full-width cut.
    v = PITCH * math.sin(math.radians(a))
    return rect(TIP, v - DIAMETER/2, 27 - TIP, DIAMETER)


def gear():
    # Sweep one projecting peg in pinion coordinates, then repeat each tooth space.
    sweep = union_all([turn(peg_envelope(i/10), -2*i/10) for i in range(-300, 301)])
    gap = sweep.buffer(CLEARANCE).simplify(.025)
    blank = disk(0, 0, 46) - disk(0, 0, 10)
    return blank - union_all([turn(gap, i * 360/TEETH) for i in range(TEETH)])


def crown_wheel():
    holes = [turn(disk(PITCH, 0, DIAMETER), i * 360/PEGS) for i in range(PEGS)]
    return disk(0, 0, 96) - disk(0, 0, 10) - union_all(holes)


pinion = gear()
crown = crown_wheel()


def check_gears():
    g = set_precision(pinion, .01)
    assert g.is_valid and len(g.interiors) == 1
    assert g.buffer(-1).geom_type == 'Polygon'
    minimum = 100
    for i in range(360):
        a = i / 20  # one repeating 18 degree output pitch
        tooth = turn(g, 2*a)
        # All other pegs are either beyond the tooth tips or on the opposite side.
        for b in (a - 36, a - 18, a, a + 18):
            minimum = min(minimum, tooth.distance(peg_envelope(b)))
        # At the pinion midplane use the actual circular peg chord.
        # Deliberately perturb phase in each direction to bound free play.
        sections = []
        for b in (a, a-18):
            dx = PITCH * (1 - math.cos(math.radians(b)))
            dy = math.sqrt((DIAMETER/2)**2 - dx**2)
            v = PITCH * math.sin(math.radians(b))
            sections.append(rect(TIP, v-dy, 27-TIP, 2*dy))
        for delta in (-3, 3):
            test = turn(tooth, delta)
            assert any(test.intersects(s) for s in sections), (i, delta)
    assert minimum > .30
    print(f'Minimum nominal gap {minimum:.3f} mm. Contact within ±3° input at all 360 samples.')


def layouts():
    # Four crown laminations, twelve pinion laminations, hub shims and collars.
    discs = [shift(crown, x, y) for x in (48, 147) for y in (48, 147)]
    discs += [shift(pinion, 222, 24+i*49) for i in range(5)]
    discs += [shift(pinion, 24+49*i, 220) for i in range(4)]
    discs += [disk(12+i*26, 258, 22) - disk(12+i*26, 258, 10.8) for i in range(9)]
    discs += [disk(262, 12+i*23, 20) - disk(262, 12+i*23, 10) for i in range(10)]
    yield '04-gears', '#d58934', discs
    # Pinion extras and two right-angle brackets with fold-out feet.
    parts = [shift(pinion, 24+49*i, 24) for i in range(3)]
    parts += [rect(0, 52, 140, 105)]
    parts += [rect(0, 161+i*14, 58, 11) for i in range(8)]
    parts += [rect(61, 161+i*14, 58, 11) for i in range(8)]
    parts += [rect(122, 177+i*14, 58, 11) for i in range(4)]
    parts += [rect(122, 236, 58, 22) - disk(133, 247, 5) - disk(151, 247, 5.5) - disk(169, 247, 6)]
    # Four layers per bracket, hand creased at 15 mm.
    parts += [rect(x, y, 60, 40) - disk(x+45, y+20, 10.8)
              for x in (150, 214) for y in (0, 44, 88, 132)]
    yield '05-shaft', '#258880', parts


if __name__ == '__main__':
    check_motion()
    check_gears()
    for name, color, parts in layouts():
        data = sheet(name, color, parts)
        dest = OUT / (name + '.svg')
        if '--check' in sys.argv:
            assert dest.read_text() == data
        else:
            dest.write_text(data)
