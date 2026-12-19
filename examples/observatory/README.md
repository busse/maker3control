# The Observatory

![Illustrated model of the Observatory before and after rotating the purple inner sleeve by 45 degrees](observatory.png)

**Demo 02 · rotating paper lantern · intermediate/advanced**

Hold the blue tower still and roll the purple sleeve through either thumb opening. A turn of about 45° swaps the sunburst and the star trail. The copper dome lifts off for adjustment. The assembly is open underneath and rests on a flat tabletop.

This is a design study. The drawings show the intended effect. We verified import, alignment in all three mat previews and the Maker 3 tool prompts. We stopped before loading. Scoring, cutting, physical fit and light output remain untested. Use **a cool battery LED only**. Never use a flame.

## Download the three SVGs

Use **Download raw file** on each link. Keep the PNGs for reference only.

| Part | Width × height (inches) | Design Space operations |
| --- | --- | --- |
| [01 · Tower](01-tower.svg) | 10.880 × 4.500 | Basic Cut + 8 vertical scores |
| [02 · Dome](02-dome.svg) | 11.200 × 2.686 | Basic Cut + 56 score segments |
| [03 · Sleeve](03-sleeve.svg) | 9.710 × 4.320 | Basic Cut only |

![Three flat patterns with crease positions and a top view of the nested pieces](parts.png)

### Supplies

- Three sheets of 12 × 12 in smooth, uncoated light cardstock, one per color. Try 65 lb / 176 gsm for the first prototype. An opaque sleeve improves contrast.
- Single Scoring Wheel (01) and QuickSwap housing, Fine-Point Blade, suitable mat, thin paper glue, tweezers and a round form about 3 inches across.
- A small battery tea light or diffused LED puck. Use a light under 2 inches wide and check that nothing touches the rotating paper. The light sits on the table.

### Prepare in Design Space

1. Upload each SVG individually. Verify the overall size **before** ungrouping. Do not resize the parts independently or fit them to letter paper.
2. For the tower and dome, select the open line layer only. It may import as Basic Cut, with the same name as the outline. Change it to **Score**. Leave all solid shapes and openings as **Basic Cut**. The dashed coral marks above are an illustration. The files contain continuous crease segments.
3. Select the two layers of **one part** and choose **Attach**. Repeat separately for the other scored part. Leave the sleeve as a single cut layer. Do not attach all three pieces together.
4. On Prepare, check three color mats, mirror off, one copy. The tower and dome each need both operations. The sleeve needs eight alternating openings and **no score lines**. Stop if the creases appear as cuts or the dome tips are clipped. The dome needs at least 11.2 inches of usable width.
5. Test fine details on scrap before committing good stock. Follow the app's material and tool prompts. The dome has small glue tabs. Lift the mat away from the paper gently to avoid tearing them.

### Verified Maker 3 setup

With Light Cardstock (65 lb / 176 gsm), default pressure and mirroring off, Design Space showed the following order. Leave Clamp A empty on all three mats. The mat order differs from the SVG filenames.

| Mat | Part | Clamp B prompt |
| --- | --- | --- |
| 1 | Navy tower | Single Scoring Wheel (01), then Fine-Point Blade |
| 2 | Purple sleeve | Fine-Point Blade only |
| 3 | Copper dome | Single Scoring Wheel (01), then Fine-Point Blade |

## Assembly

**1 · Close the tower.** Place the two thumb arches at the bottom. Pre-fold all eight vertical creases in the same direction, about 45° from flat. Seven form the wall corners and the eighth bends the right seam tab. Glue that tab behind the plain left margin of the first panel. Line up the bottom edges. Shape a regular octagon with opposite faces parallel, about 3.19 inches apart. Let it dry.

**2 · Roll the shutter.** Keep the tall windows toward the top. Gently curve the sleeve around the form, with the window columns vertical. Do not crease it. The sloped ends of the narrow right tab mark the seam. Overlap by 0.21 inch, gluing the tab behind the left edge. Keep glue clear of the first window. Aim for a 9.50 inch circumference, about 3.02 inches in diameter. Let it dry off the form.

**3 · Check the rotation before making the roof.** Place the sleeve inside the tower with both bottom edges flush on the table. It should end 0.18 inch below the top. Leave it completely unglued to the tower. Center a short window behind the sunburst directly over a thumb arch. Roll the sleeve sideways about 1.19 inches at its edge to align the next tall window. Use both opposite openings if the sleeve shifts. There are no mechanical stops. If it binds, check for an oval sleeve, glue squeeze-out or a distorted tower before adjusting the seam.

**4 · Form the dome.** The uninterrupted strip along the bottom is a collar. Pre-fold its eight vertical corners like the tower and dry-fit it around the outside of the tower. The collar should be slightly loose. Glue only its end tab to the opposite end of the collar, then lift it off. Never glue it to the tower.

**5 · Close the petals.** Each petal has three facets and three small right-hand tabs. Bend each successive tier farther inward toward the center. The three faces sit roughly 18°, 46° and 73° from vertical. Fold the little tabs underneath the next petal. Work around the entire lowest tier first, joining matching edges, then close the middle tier, then the tips. Use tiny dots of glue and hold with tweezers. The small octagonal opening at the crown is intentional. Leave it open.

**6 · Light it.** Place the LED in the center, surround it with the sleeve and tower, then lower the dry dome over the rim. The tapered roof seats against the top of the tower. Hold the tower near the base and rotate only the sleeve. A diffuse light helps the upper stars shine. The finished height is roughly 5.9 inches, depending on how the dome seats.

## Design notes

The eight wall faces are 1.32 inches wide. The nominal gap between a centered sleeve and a flat wall is about 0.08 inch per side before accounting for paper thickness. The dome collar adds about 0.048 inch per side. The shutter has four high and four low windows. The pattern repeats every 90°.

Regenerate the three SVGs from the repository root with `python3 tools/observatory.py`. All vector coordinates use 1,000 units per inch. The illustrations are separate concept artwork. Run `python3 -m pytest tests/test_observatory.py` to check the dimensions, fold counts and shutter registration.
