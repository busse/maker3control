# Test 03 · Fold-up side drive

![The crown teeth fold up together, then the side crank drives the wheel and rapids](03-motion.gif)

The gold disk has sixteen integral tabs. Fold them toward the pinion instead of rolling and fitting twenty separate pegs. The side shaft turns an eight-tooth pinion. Two crank turns give one waterwheel revolution and one 32 mm out-and-back stroke. The animation shows ideal motion with supports hidden. The tabs are folded individually by hand.

## Which files to cut

Use [01–03 from the first test](README.md) and **[06 · Fold-up transmission](06-fold.svg)**. Skip 04 and 05. Leave the rear crank off the original axle and keep that axle long. For an existing glued build, use a fresh bench rather than trying to pull off the crank.

Start with smooth, uncoated cardstock near 0.30 mm thick. Measure ten sheets together and divide by ten. Use a scoring tool, Fine-Point Blade, glue and a straightedge. The transmission needs one 12 × 12 inch mat layout.

**Sheet 06 measures 275.5 × 267 mm (10.846 × 10.512 inches).** In Design Space change the open-line layer to Score and Attach it to the Basic Cut layer. Confirm 16 short crease lines at the tab roots and four across the long bearing strip. Check one mat with mirror off. Two Basic Cut layers would damage the folds.

## Assembly

1. **Crown.** Stack the two plain 78 mm disks under the tabbed disk. Use the loose axle for alignment, then remove it while the glue dries flat. Fold each tab 90° toward the exposed face against a square edge. The tabs should stand 9.5 mm high. Check them from the side for lean.
2. **Output.** Fit the waterwheel, loose washer, frame and rear washer as in test 01. Mount the crown on the rear axle with tabs facing away from the frame. Aim for the crown face 1.2 mm behind the rear frame surface. Check free rotation before gluing the crown to the axle only. Trim the excess axle. Leave off the wave slider during the first test.
3. **Pinion.** Align eight small gears on a loose temporary shaft, match all teeth and glue together flat. Aim for 2.4 mm total thickness. The digital check samples 2.2, 2.4 and 2.6 mm. Recheck the fit if the stock differs.
4. **Support.** The 145 × 36 mm strip folds into a bridge. Along its length the panels are a 10 mm foot, 40 mm wall, 45 mm roof, 40 mm wall and 10 mm foot. Glue a reinforcing ring centered over each hole on the outside of the walls. Fold both walls down and the feet outward. The shaft holes should line up 28.2 mm above the mounting surface.
5. **Shaft.** Roll the 125 × 105 mm rectangle into a straight 105 mm long tube with a 10 mm outside diameter. Check it with the gauge from 03. Thread it through the bridge before attaching the pinion or crank. Position the pinion center 9 mm from the inner end and the original crank disk 5 mm from the outer end, grip facing out.
6. **Dry-fit.** Mark the crank side while looking at the front. All offsets go toward that side from the wheel center. The shaft runs from 30 to 135 mm, level with the wheel center. Put the pinion at 39 mm, walls at 60 and 105 mm and crank at 130 mm. Tape the feet temporarily. Seat a tab between two teeth. The pinion centerline should be 27 mm above the crown face. Turn slowly, checking every handoff. Use a thin scrap shim under both feet if the pinion sits too deep.
7. **Retain.** Wrap one 76 × 7 mm strip around the shaft on each side of the outer wall with about one sheet of end play. Glue strips to the shaft only. Fix the pinion and crank to the shaft and secure the feet after testing. Add the original guides and slider once the unloaded test passes.

## Build effort

Counts come from the exterior SVG contours, including gauges and all supplied layers. Interior cutouts and scraps are excluded. These are pieces to handle, not the number of finished subassemblies.

| Transmission | Peg drive 04 + 05 | Folded 06 |
| --- | ---: | ---: |
| Crown, teeth and hub shims | 33 | 3 |
| Pinion layers | 12 | 8 |
| Supports and bearing rings | 8 | 3 |
| Side shaft and collars | 11 | 3 |
| Additional gauge | 1 | 0 |
| **Drive pieces** | **65** | **17** |
| Closed cut contours | 191 | 32 |
| **Including 48 common pieces** | **113** | **65** |

Planning estimates for one careful builder with sorted parts and an ordinary first fit. No timed physical builds yet. Excludes Design Space setup, machine time, mat unloading, glue drying, re-cuts and endurance testing.

| Hands-on work in minutes | Peg drive | Folded |
| --- | ---: | ---: |
| Crown layers, spacing and teeth | 50–75 | 10–15 |
| Align and bond pinion | 12–20 | 8–12 |
| Shaft, supports and collars | 15–25 | 7–13 |
| Fit mesh and adjust | 13–20 | 10–15 |
| **Drive subtotal** | **90–140** | **35–55** |
| Shared frame, wheel, crank and slider | 45–75 | 45–75 |
| **Whole bench** | **135–215** | **80–130** |

The main assumption is 2–3 minutes per old peg to roll, size, seat and square, versus roughly 20–30 seconds per scored fold. The new support can still twist and the tooth roots can fatigue. Keep [test 02](drive.md) as a comparison until the fold-up design survives a loaded trial.

## Check and report

Run `python fold.py --check` in the [test 01 environment](README.md). Run without the flag to regenerate 06. The generator sweeps a rectangular tab through the pinion profile. At 450 samples across a repeating pitch the minimum projected gap is 0.407 mm. With the output fixed, a 3° input shift either way meets a tab at each sample for each of the three modeled widths. This checks for gaps in engagement under nominal alignment. It does not simulate loads, glue or bending.

Design Space import and the physical build are unverified. Mark the crown. Try two turns unloaded, then add the slider and try 25 turns each way. Stop if the bracket twists or teeth crease. Record skips, root wear, stock thickness and actual hands-on minutes separately from drying on [issue #3](https://github.com/busse/maker3control/issues/3).
