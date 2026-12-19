# Bench test 02 · Side crank and right-angle transmission

![Two crank turns drive one wheel revolution and one full wave cycle](02-motion.gif)

Watch the red grip on the side. Two turns of the turquoise 10-tooth pinion advance 20 pegs on the gold wheel. The waterwheel turns once and the rapids travel out and back. The upper view looks at the back, so the right-hand crank appears on the left. Supports are hidden. The lower view looks at the front.

This is a **digital prototype** for [#3](https://github.com/busse/maker3control/issues/3). The animation uses the generated gear profiles and ideal shaft angles. It omits play, supports, friction and paper flex. The 32 mm stroke is the distance between limits. The full round trip covers 64 mm.

## Choose the drive before assembly

Build the [original three sheets](README.md) through step 3, keeping the rear crank disk and grip separate. Keep the original axle long until you fit the new hub. If you already glued a rear crank in place, make a second bench assembly rather than prying apart a finished wheel.

Add two sheets of matching cardstock on 12 × 12 inch mats. Use **Basic Cut** only, mirror off. Check dimensions and all inner cuts in Prepare. Crease the brackets by hand.

| Sheet | Overall size | Inventory |
| --- | --- | --- |
| [04 · Gears](04-gears.svg) | 272 × 269 mm | Four 96 mm peg disks, nine pinions, nine 22 mm shims and ten 20 mm collars |
| [05 · Shaft](05-shaft.svg) | 274 × 270 mm | Three more pinions, eight bearing blanks, one shaft blank, twenty peg strips and one gauge |

![Top view of shafts and supports](drive-plan.svg)

## Build and dry-fit

All measurements are in mm. Measure x from the wheel center toward the viewer’s right when looking at the **front**. Work on the rear face with the crank end marked first. Depth is measured from that face toward the back. Use the actual laminated thickness to select layers.

1. **Peg wheel.** Laminate the four large disks, aligning every hole. Roll each 58 × 11 strip into an 11 long tube. The gauge holes are 5, 5.5 and 6. Aim for a snug 5 outside diameter. Seat all twenty tubes squarely with **9.5 projecting** from the exposed disk face. Trim any tails flush on the frame side. A paper spacer cut to 9.5 helps match heights.
2. **Output axle.** Install the wheel, loose front washer and frame as in test 01. Use the loose rear washer and enough 22 mm shims to put the peg disk’s exposed face **3 behind the frame**, pegs pointing away from it. Cut extra shims from scrap if needed. Fix the disk to the axle only, leaving a small free gap at the bearing. The peg tips should sit 12.5 behind the frame. Check that the disk runs flat before trimming the axle. Do not fit the wave slider yet.
3. **Input shaft.** Roll the 140 × 105 blank to a 105 long shaft, 10 outside diameter. Check against the original gauge. Laminate the pinions with their tooth gaps aligned to a target thickness of 2.5–3. Use the extra three from 05 as needed. Keep the bore square. The shaft extends from x = 30 to 135. Fix the pinion centered 10 from its inner end, at x = 40.
4. **Bearings.** Each 60 × 40 blank has a hole near one end. Crease across its width 15 from the opposite end. Fold the short foot 90°. Nest four per bearing with the holes aligned. Keep all feet pointing toward the crank. Trim uneven feet if needed. Dry-fit the upright walls at x = 60 and 105 with the shaft level, 58 below the top edge and 30 behind the rear face. Keep the feet clear of the peg wheel.
5. **Retain the shaft.** Thread the inner bearing onto the shaft, then a stack of five 20 mm collars, the outer bearing and the second stack of five. The stacks flank the outer bearing. Leave them loose during adjustment. Center a tooth gap over the nearest peg. Use temporary tape on the feet and turn the shaft gently. Keep the pinion clear of the disk face. Adjust the bracket alignment until it turns in both directions.
6. **Side crank.** Mount the test 01 crank disk on the side shaft at x = 130, 10 beyond the frame edge. Fit its capped grip pointing outward. Glue the feet to the frame and collars to the shaft only, leaving about one sheet of end play on each side of the outer bearing. Recheck free rotation after drying.
7. **Add load.** Turn the unloaded assembly first. If it runs freely, install the guides and wave bar per steps 5–7 of test 01. Compare the force required before and after. Stop if pegs buckle, bearings lean or the shaft slips.

## Verification

Run `python drive.py --check` in the [test 01 environment](README.md). Run without the flag to regenerate 04 and 05. The pinion is cut from a simulated sweep of the pegs, repeated ten times. Changing the ratio requires redesigning the sweep and mounts.

- At 360 samples over one repeating 18° output pitch, the minimum projected clearance was 0.326 mm. The test uses the full peg width as a conservative envelope and the pinion rounded to the cut grid.
- At each sample an input phase shift of 3° in either direction produced interference at the midplane with a nearby peg. This bounds ideal free movement at a fixed output angle. It does not demonstrate smooth force transfer or specify a manufacturing tolerance.
- The paired shafts, folded supports and glue joints still need physical trials. Run 25 slow input turns each way, recording skips, tight spots, peg lean, axial drift and actual wave travel on [#3](https://github.com/busse/maker3control/issues/3). Mark the output wheel and check it returns to its mark after every two input turns.
