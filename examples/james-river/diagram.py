"""Make a dimensionally registered assembly reference, never a cut file."""
from proof import OUT, CX, CY, board, path, rotor, shift, yoke, bridges, feet, disk, crank

out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1250" height="690" viewBox="0 0 500 276">',
       '<rect width="500" height="276" fill="#faf5e7"/>']


def label(x, y, words, size=6):
    out.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" '
               f'font-size="{size}" fill="#18324a">{words}</text>')


def part(shape, color):
    out.append(f'<path transform="scale(.01)" fill="{color}" fill-rule="evenodd" d="{path(shape)}"/>')


label(16, 20, 'JAMES RIVER    /    01     Wheel and rapids', 11)
label(16, 34, 'FRONT     •     Pin at three o’clock, slider at right limit')
out.append('<g transform="translate(16 43)">')
part(board, '#18324a')
part(shift(rotor, CX, CY), '#e5a546')
part(disk(CX, CY, 10), '#a34b30')
part(shift(yoke, 16, 0), '#f6cb75')
part(disk(CX+16, CY, 6), '#a34b30')
for b in bridges:
    part(b, '#2f9390')
for f in feet:
    part(f, '#216c70')
out.append('</g>')
label(276, 34, 'BACK     •     Crank and grip')
out.append('<g transform="translate(276 43) scale(.86)">')
part(board, '#18324a')
part(shift(crank, CX, CY), '#e5a546')
for x in (CX, CX+25):
    part(disk(x, CY, 10), '#a34b30')
out.append('</g>')
label(276, 168, 'Retaining caps omitted to show shafts.', 5.5)
label(16, 194, 'GUIDE LOCATIONS     /     mm from top left', 7)
label(16, 208, 'Each dark teal foot is a stack of seven pads.')
label(16, 220, 'Left edges at 42 and 184. Top edges at 73 and 115.')
label(16, 232, 'Bridge each pair with two laminated strips.')
label(16, 244, 'Leave the 32 mm channel free of glue.')
label(276, 194, 'AXLE STACK     /     back to front', 7)
label(276, 208, 'Crank  × 2     /     loose washer  × 1')
label(276, 220, 'Frame  × 2     /     loose washer  × 1')
label(276, 232, 'Wheel  × 2     /     axle ends flush')
label(276, 244, 'Slide the slotted arm onto the offset pin.')
label(16, 265, 'Assembly reference only    •    Use the numbered SVG files for cutting.    •    Physical fit untested.', 5.4)
(OUT / 'assembly.svg').write_text('\n'.join(out + ['</svg>\n']))
