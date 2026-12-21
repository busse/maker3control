from build import ROOT, dark, orange
from xml.etree import ElementTree as ET
a=[]
put=a.append
def label(x,y,t,size=18,c=dark,b=400):
    put(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{b}" fill="{c}" font-family="Arial">{t}</text>')
def start(h):
    a.clear()
    put(f'<svg width="1440" height="{h}" xmlns="http://www.w3.org/2000/svg"><rect width="1440" height="{h}" fill="#e8e8e1"/>')
def finish(file):
    (ROOT/"reference"/file).write_text(''.join(a)+'</svg>')

def p(x,y,z):
    return f'{415+3.22*x+2.08*y:.2f},{594-1.53*x+1.94*y-2.96*z:.2f}'
def face(color,*pts):
    put(f'<polygon points="{" ".join(p(*pt) for pt in pts)}" fill="{color}" stroke="#263446" stroke-width="1.5" stroke-linejoin="round"/>')
def deck(x,y,z,l,w,c):
    face(c,(x,y,z),(x+l,y,z),(x+l,y+w,z),(x,y+w,z))
def box(x,y,z,l,w,h,top='#fffef5',side='#a9b6bb',end='#cbd2d0'):
    face(side,(x,y+w,z),(x+l,y+w,z),(x+l,y+w,z+h),(x,y+w,z+h))
    face(end,(x,y,z),(x,y+w,z),(x,y+w,z+h),(x,y,z+h))
    deck(x,y,z+h,l,w,top)
def drive(y):
    box(158,y,0,96,30,30)
    box(157.8,y+2,2,.2,26,26,dark,dark,dark)
    box(157.5,y+6.5,6.5,.3,17,17,orange,orange,orange)
    deck(181,y+11,30,40,8,orange)
    for x in (228,235):deck(x,y+9,30,4,12,orange)
start(850)
label(58,62,'K–01     /     EXPLORATION CORVETTE',19,dark,700)
label(55,159,'KESTREL',90,dark,700)
label(60,201,'01     PAPER FLIGHT SERIES',19,'#bd491d',700)
put('<path d="M58 756H1382" stroke="#734289"/><ellipse cx="849" cy="543" rx="479" ry="111" fill="#273342" opacity=".09" transform="rotate(-14 849 543)"/>')
put('<g transform="translate(69 115) scale(.84)">')
face('#374958',*[(x,y,0) for x,y in [(118,-28),(180,-106),(240,-106),(240,106),(180,106),(118,28)]])
drive(-102)
face('#afbec3',(0,28,0),(240,28,0),(240,28,32),(40,28,32))
face('#d4dcda',(0,-28,0),(0,28,0),(40,28,32),(40,-28,32))
deck(40,-28,32,200,56,'#fffef5')
for y in [-22,2]:
    face(dark,(15,y,12),(15,y+20,12),(29.056,y+20,23.245),(29.056,y,23.245))
box(60,28,4,54,.2,24,dark,dark,dark)
box(61,28,5,52,20,22,'#ff8a44','#ea571f','#bd421e')
box(110,-19,32,44,38,14)
box(109.8,-17,34.5,.2,34,9,dark,dark,dark)
box(114,19,35,36,.1,8,dark,dark,dark)
for y in [-15,11]:deck(120,y,46,18,4,orange)
drive(72)
put('</g>')
label(58,452,'SLIDE-THROUGH',18,dark,700)
label(58,478,'CARGO POD',18,dark,700)
put('<path d="M58 498H248L340 666H689L729 542" stroke="#b64418" stroke-width="2" fill="none"/><circle cx="729" cy="542" r="5" fill="#b64418"/>')
label(58,803,'254 MM LENGTH     /     212 MM SPAN     /     4 SHEETS',21,dark,700)
label(1025,803,'PROTOTYPE     •     POD EXTENDED',17,dark,700)
finish('kestrel.svg')
start(470)
for i,f in enumerate(sorted(ROOT.glob('0*.svg'))):
    x=25+354*i
    root=ET.parse(f).getroot()
    label(x,50,f.stem.upper(),21,dark,700)
    put(f'<g transform="translate({x} 85) scale(1.18)">')
    for path in root:
        stroke='#c52e31' if path.get('id')=='SCORE' else '#20313b'
        dash='3 2' if path.get('id')=='SCORE' else 'none'
        put(f'<path fill="{path.get("fill")}" fill-rule="evenodd" stroke="{stroke}" stroke-dasharray="{dash}" stroke-width=".85" d="{path.get("d")}"/>')
    put('</g>')
label(25,445,'REFERENCE ONLY     /     RED DASHES = SCORE     /     SOLID OUTLINES = CUT',17,dark,700)
finish('layout.svg')
