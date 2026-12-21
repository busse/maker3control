"""Kestrel K-01. Dimensions in mm. Run with Python 3.10+."""
from math import hypot
from pathlib import Path
from itertools import combinations

ROOT = Path(__file__).resolve().parent
white, dark, orange = '#e5e6de','#283948','#ef6025'
slope = hypot(40,32)
cuts, scores = [], []

def poly(*p):
    cuts.append(p)

def rect(x,y,w,h):
    poly((x,y),(x+w,y),(x+w,y+h),(x,y+h))

def fold(x,y,u,v):
    scores.append(((x,y),(u,v)))

def line(p):
    return 'M'+' L'.join(f'{x:.5f} {y:.5f}' for x,y in p)

def save(name,color,holes=0):
    xs,ys=zip(*(p for c in cuts for p in c))
    w,h=max(xs),max(ys)
    assert min(xs)==min(ys)==0 and max(w,h)<285
    # Disjoint part boxes except the two deliberately nested hatch cuts.
    boxes=[]
    for c in cuts:
        x,y=zip(*c)
        boxes.append((min(x),min(y),max(x),max(y)))
    for a,b in combinations([boxes[0]]+boxes[holes+1:],2):
        assert max(a[0]-b[2],b[0]-a[2],a[1]-b[3],b[1]-a[3])>=2,(a,b)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w/25.4:.7f}in" height="{h/25.4:.7f}in" viewBox="0 0 {w:.6f} {h:.6f}">\n'
    svg+=f'<path id="CUT" fill="{color}" fill-rule="evenodd" d="'+' '.join(line(c)+' Z' for c in cuts)+'"/>\n'
    if scores:
        svg+='<path id="SCORE" fill="none" stroke="#cf3842" stroke-width=".1" d="'+' '.join(map(line,scores))+'"/>\n'
    (ROOT/(name+'.svg')).write_text(svg+'</svg>\n')
    print(name,round(w,3),h,len(cuts)-holes,len(scores))
    cuts.clear()
    scores.clear()

def carton(x,y,l,w,h,t=6):
    # Four long panels. End caps on panel two. Three dust flaps each end.
    edge=[]
    for a,b in [(0,h),(h,h+w),(h+w,2*h+w),(2*h+w,2*h+2*w)]:
        d=h if a==h else t
        bevel=.5 if a==h else 2
        edge.extend([(0,a),(-d,a+bevel),(-d,b-bevel)])
        for u in (x+h,x+h+l):
            fold(u,y+a+.5,u,y+b-.5)
        fold(x+h+.5,y+b,x+h+l-.5,y+b)
    k=2*(w+h)
    edge.append((0,k))
    outline=edge+[(2,k+t),(l-2,k+t)]+[(l-u,v) for u,v in reversed(edge)]
    poly(*[(x+h+u,y+v) for u,v in outline])

def build():
    poly((0,32),(40,0),(240,0),(240,32),(244,25),(269,25),(272,32),(272,88),(269,95),(244,95),(240,88),(240,120),(40,120),(0,88))
    # Opposite winding for the openings.
    for y in [4,92]:
        poly((60,y),(60,y+24),(114,y+24),(114,y))
    for y in [32,88]: fold(.5,y,239.5,y)
    fold(240,32.5,240,87.5)
    for y in (32,88): fold(240.5,y,271.5,y)
    # Lid with glue flanges. The acute nose requires tapered tabs.
    s=slope
    top=[(0,134),(12,127),(s-4,127),(s,134),(s+4,127),(s+14,127),(s+17,131),(s+77,131),(s+80,127),(s+196,127),(s+200,134)]
    poly(*top,(s+207,138),(s+207,186),*[(x,324-y) for x,y in reversed(top)])
    for y in [134,190]:
        fold(.5,y,s-.5,y)
        fold(s+.5,y,s+199.5,y)
    for x in [s,s+200]: fold(x,134.5,x,189.5)
    save('01-hull',white,2)
    carton(0,0,96,30,30)
    carton(0,132,96,30,30)
    carton(163,0,44,38,14,5)
    save('02-drives',white)
    for x in (0,128):
        poly((x,78),(x+62,0),(x+122,0),(x+122,212),(x+62,212),
             (x,134))
    for x in [0,30]:rect(x,224,26,26)
    rect(60,224,34,9)
    for x in [100,140]:rect(x,224,36,8)
    for x in [180,204]:rect(x,224,20,18)
    save('03-wings',dark)
    carton(0,0,60,52,22,5)
    for x in [108,152]:rect(x,0,40,8)
    for x in [108,130]:rect(x,14,17,17)
    for x in [108,131]:rect(x,38,18,4)
    for x in [108,124,140,156]:rect(x,49,12,4)
    save('04-freight',orange)

if __name__=='__main__':
    build()
