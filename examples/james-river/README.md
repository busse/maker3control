# James River Automaton · Demo 04

![Richmond skyline and industrial riverfront above a cutaway paper drive](concept.jpg)

**Design target.** This AI-generated rendering combines several eras of Richmond. The apparent gear train is illustrative. The skyline, train, boat and finished enclosure are future work tracked in [issue #3](https://github.com/busse/maker3control/issues/3).

**[Bench test 03 · Fold-up transmission](fold.md)** is the lower-part-count side drive. Use sheets 01–03 and 06. Skip 04 and 05. Choose your drive before trimming the axle.

**[Bench test 02 · Side crank and transmission](drive.md)** adds two cut sheets, a side-mounted crank and a 2:1 reduction. Choose the drive before gluing the rear disk or trimming the axle.

## Bench test 01 · One turn, two motions

![Rear crank, offset pin and front wheel in sync](01-motion.gif)

The animation shows ideal motion. The same shaft looks clockwise from one end and counterclockwise from the other.

![Front and rear assembly views with guide placement](assembly.svg)

The rear crank turns a 98 mm wheel directly. A pin 16 mm off center moves in a vertical slot. The slot absorbs vertical motion while the horizontal component moves the rapids. This is a Scotch yoke. One revolution should give one wheel turn and one out-and-back cycle with **32 mm nominal travel**. Clearance can reduce measured travel. The rear crank isolates the sliding load before we try the right-angle drive needed for the side handle.

This is a handheld mechanism, 240 × 130 mm. **Physical fit and Design Space import have not been tested.** The drawings above are references. Only the three numbered files go to the cutter.

## Cut list

Try three 12 × 12 inch sheets of the same smooth cardstock, initially 65 lb cover (about 176 gsm), a suitable mat, Fine-Point Blade, thin paper glue and a ruler. Measure a stack of ten sheets and divide by ten for thickness. Match thickness across colors. A round pencil or other smooth temporary form helps roll tubes. No hardware stays in the assembly.

| Basic Cut file | Overall mm | Parts to keep |
| --- | --- | --- |
| [01 · Frame](01-frame.svg) | 240 × 264 | Two identical backplates |
| [02 · Drive](02-drive.svg) | 277 × 270 | Two each of wheel, crank disk and slotted slider |
| [03 · Fit](03-fit.svg) | 250 × 115 | 28 pads, four bridges, two washers, two caps, three tube blanks and one gauge |

1. Download the raw SVG files. Import each separately. Check the overall bounding sizes before making any changes. Each file is one compound Basic Cut path. No scores, pens or mirror. Keep the original scale.
2. Review Prepare for a 12 × 12 inch mat. Check that the spoke windows, shaft holes and long yoke slots remain open cuts. Stop if any inner cuts disappear or the layout is resized. Start with 03 to assess the holes and rolled stock before spending the other sheets.
3. Keep the two solid caps from 03, 16 and 20 mm across. Discard washer centers. The gauge is the long rectangle with six holes. From the small end the diameters are **6, 6.5, 7, 10, 10.4 and 10.8 mm**.

## Assemble

All distances are millimetres. Work flat, use glue sparingly, dry under light weight and keep moving faces clean. Dry-fit each step. Orient the backplate with the center hole 58 from the top and 120 from the left.

1. **Laminate.** Pair matching backplates, wheels, crank disks and sliders. Align holes exactly. Make four stacks of seven small pads and two double-thickness bridges. Leave the two ring washers separate.
2. **Roll and gauge.** Roll each 120 mm length around a removable form, keeping the short dimension as tube height. Adjust the overlap or trim the long end to fit. The 15 mm blank makes the main axle, the 24 mm blank makes the grip (both 10 mm outside diameter), and the 6 mm blank makes the eccentric pin (6 mm outside diameter). Glue the overlaps and remove the forms. The axle should fit snugly in the 10 hole and spin freely in 10.8. The pin should fit snugly in 6 and slide freely in 7. Remake loose or oval tubes before proceeding.
3. **Prepare the wheel.** Glue the pin into the small offset hole, flush at the back, projecting toward the viewer. Glue the axle in the center, flush at the front, projecting backward. Keep glue off the bearing surfaces. Let both cure.
4. **Fit the crank.** Put a loose washer, the frame, another loose washer and the crank disk onto the axle in that order. The wheel and crank rotate together. Leave about one sheet thickness of total axial play so they do not squeeze the board. Mark and trim the excess axle at the back. Glue the crank to the shaft only. Fit the grip in the outer crank hole projecting backward, flush on the frame side. Glue the 20 mm cap to the free end of the grip. Check rotation before fitting the slider.
5. **Locate guides.** From the front, mark the top left corners of the four stacks at (42, 73), (184, 73), (42, 115) and (184, 115). Each footprint is 14 wide by 10 high. Glue stacks onto the frame. This leaves a 32 high channel for the 30 high bar. The wheel face sits three sheet thicknesses above the frame plus axial play. Check that the slider can pass over it without rubbing the bridges. Add equal scrap shims to all four stacks if necessary.
6. **Install rapids.** Point the pin right. Put the slot over it with the wave bar running from x = 36 to 236 and y = 84 to 114. Lay each bridge across its pair of pads, spanning y = 73 to 125. Test with bridges held in place, then glue their ends to the pads only. Trim the pin so it protrudes about 0.5 mm beyond the slider at its running height. Glue the 16 mm cap only to the pin end, leaving the slot free.
7. **Test upright.** Hold the frame by its side edges. Turn slowly from the rear, stopping at resistance. If the wheel alone binds, check axle squareness and washer clearance. If resistance starts after adding the slider, check for skewed guides, proud glue and rubbing at the cap. Avoid forcing the grip.

## What to report on issue #3

Try 25 slow turns in each direction. Record stock and measured thickness, material setting, hole fit, shims, actual stroke and the first snag or sign of wear. A useful first result is 50 turns without a jam, tear or slipping hub, with about 31–32 mm of travel. Compare wheel-only and loaded effort. A short side view helps diagnose rubbing. This is a proposed physical test, not a completed result.

## Reproduce the geometry

Use Python 3.12 and Shapely 2.1.2 in an isolated environment. From this directory run:

```sh
python -m pip install shapely==2.1.2
python proof.py --check
```

Run `python proof.py` to regenerate cut sheets and `python diagram.py` to redraw the assembly view for the default dimensions. The reference labels describe the original build. Recheck them after changing dimensions.

The generator samples one-degree steps and checks nominal pin containment, ±1 mm vertical slider shift, guide clearance, slider travel and mat extents. It checks quantized part polygons and compares regenerated cut files with the committed SVGs. Different GEOS versions may order polygon vertices differently. These tests do not simulate friction, deflection, angular skew, adhesive or cutting tolerances.
