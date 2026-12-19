"""Generate the Observatory from inch dimensions. Run from the repo root."""
from math import cos, sin, tan, pi, hypot, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "examples/observatory"
SIDE, HEIGHT, COLLAR, BAND = 1.32, 4.5, 1.36, .46
CIRC, INNER, LAP = 9.5, 4.32, .21
K = tan(pi / 8)
# Each pair gives the reduction in apothem and the vertical rise.
TIERS = [(.26, .80), (.56, .54), (.58, .18)]


def levels():
    w, y, z = COLLAR, BAND, 0
    yield w, y, z
    for dr, rise in TIERS:
        w -= 2 * dr * K
        y += hypot(dr, rise)
        z += rise
        yield w, y, z


def star(x, y, r, n=4):
    return [(x + r * sin(i*pi/n) * (.39 if i % 2 else 1),
             y - r * cos(i*pi/n) * (.39 if i % 2 else 1)) for i in range(n*2)]


def slot(x, y, width, height, radius):
    a, b = width/2-radius, height/2-radius
    return [(x+dx+radius*cos((q+i/6)*pi/2), y+dy+radius*sin((q+i/6)*pi/2))
            for q, (dx, dy) in enumerate([(a,b),(-a,b),(-a,-b),(a,-b)])
            for i in range(7) if i or (a if q % 2 else b) > 0]


def motifs(i):
    # Local coordinates relative to the middle of a wall, measured from its top.
    sign = 1 if i % 2 == 0 else -1
    for x,y,r in [(-.20,.89,.080),(.14,1.12,.105),(-.18,1.53,.092),
                  (.20,1.90,.074),(-.08,2.15,.075)]:
        yield star(x*sign,y,r)
    yield star(0,2.99,.27,8)
    yield star(0,3.45,.078)
    for side in [-1,1]:
        if i == 0 and side == -1:
            continue
        for x,y,h in [(.48,1.56,1.64),(.36,1.56,1.24),(.48,3,.99)]:
            yield slot(x*side,y,.06,h,.03)
        yield star(.48*side,3.73,.067)
    if i not in (1,5):
        for x in [-.19,0,.19]:
            yield slot(x,4.09,.076,.18,.038)


def body():
    w = 8*SIDE
    edge = [(0,0),(w,0),(w+.32,.14),(w+.32,HEIGHT-.14),(w,HEIGHT)]
    for i in [5,1]:
        c = SIDE*(i+.5)
        edge += [(c+.46,HEIGHT),(c+.46,4.25)]
        edge += [(c+.46*cos(j*pi/24),4.25-.40*sin(j*pi/24)) for j in range(1,25)]
        edge.append((c-.46,HEIGHT))
    edge.append((0,HEIGHT))
    holes = [[(x+(i+.5)*SIDE,y) for x,y in poly] for i in range(8) for poly in motifs(i)]
    return [edge]+holes, [[(i*SIDE,.04),(i*SIDE,HEIGHT-.04)] for i in range(1,9)]


def sleeve():
    edge = [(0,0),(CIRC,0),(CIRC+LAP,.10),(CIRC+LAP,INNER-.10),(CIRC,INNER),(0,INNER)]
    # Top is .18 in below the tower rim when both rest on the table.
    holes = [slot((i+.5)*CIRC/8+.05, (1.51 if i%2==0 else 3.12)-(HEIGHT-INNER),
                  .80, 1.78 if i%2==0 else 1.18, .12) for i in range(8)]
    return [edge]+holes, []


def roof():
    edge, folds, holes = [(0,0)], [], []
    rows = list(levels())
    for i in range(8):
        c = (i+.5)*COLLAR
        edge.extend((c-w/2,y) for w,y,z in rows[1 if i else 0:])
        edge.append((c+rows[-1][0]/2,rows[-1][1]))
        for j in [2,1,0]:
            w,y,_ = rows[j]
            v,t,_ = rows[j+1]
            x,u = c+w/2,c+v/2
            # One beveled tab per facet. Leave the narrow valley free at the base.
            a,b,d = [(.50,.91,.105),(.14,.84,.14),(.15,.77,.11)][j]
            def pt(f, offset=0):
                return x+(u-x)*f+offset, y+(t-y)*f
            edge.extend([pt(b),pt(b-.10,d),pt(a+.10,d),pt(a),(x,y)])
            folds.append([pt(a+.015),pt(b-.015)])
            folds.append([(c-w/2+.035,y),(c+w/2-.035,y)])
        if i<7:
            folds.append([((i+1)*COLLAR,.035),((i+1)*COLLAR,BAND-.035)])
        holes.append(star(c,BAND+.42,.125))
        holes.append(star(c,.23,.084))
    w=8*COLLAR
    edge.extend([(w+.32,BAND-.075),(w+.32,.075),(w,0)])
    folds.append([(w,.035),(w,BAND-.035)])
    # Invert Y so the open crown points up in Design Space.
    return [[(x,rows[-1][1]-y) for x,y in line] for line in [edge]+holes], [
        [(x,rows[-1][1]-y) for x,y in line] for line in folds]


def path(line, closed=True):
    return 'M'+' L'.join(f'{x*1000:.3f} {y*1000:.3f}' for x,y in line)+(' Z' if closed else '')


def svg(name, color, parts):
    cuts, scores = parts
    w,h = [max(p[i] for p in cuts[0]) for i in [0,1]]
    data = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.6f}in" height="{h:.6f}in" viewBox="0 0 {1000*w:.3f} {1000*h:.3f}">',
            f'  <path id="CUT-{name}" fill="{color}" fill-rule="evenodd" d="{" ".join(map(path,cuts))}"/>']
    if scores:
        data.append(f'  <path id="SCORE-{name}" fill="none" stroke="#ed6546" stroke-width="2" d="{" ".join(path(p,False) for p in scores)}"/>')
    return '\n'.join(data+['</svg>',''])


PARTS = [('01-tower','#193957',body),('02-dome','#ba6440',roof),('03-sleeve','#74578a',sleeve)]
if __name__ == '__main__':
    for name, color, build in PARTS:
        (ROOT/(name+'.svg')).write_text(svg(name,color,build()))
