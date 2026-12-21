# Kestrel K–01 • Exploration corvette

![Assembled study with pod extended](kestrel.png)

Original paper spacecraft · 254 mm long × 212 mm span × approximately 47 mm tall. Fixed swept wing, two outboard drives and a removable crosswise freight pod. Design Space import and four mat previews verified. Physical cutting and assembly remain untested.

## Four sheets

Use two ivory, one charcoal and one orange 12-inch square sheets of smooth 65 lb cardstock. Have thin paper glue, a ruler, tweezers and a flat weight ready. Only upload the four numbered SVGs. The reference folder contains illustrations.

| File | Size in mm | Pieces | Score segments |
|---|---|---:|---:|
| [01 Hull](01-hull.svg) | 272 × 197 | 2 | 11 |
| [02 Drives and bridge](02-drives.svg) | 235 × 258 | 3 | 36 |
| [03 Wings and windows](03-wings.svg) | 250 × 250 | 9 | 0 |
| [04 Freight and stripes](04-freight.svg) | 192 × 153 | 11 | 12 |

![Pattern key](layout.png)

Check each overall size before ungrouping. On 01, 02 and 04 set the open line layer to Score and Attach it to its own Basic Cut layer. Leave 03 as Basic Cut only. Keep mirror off. Check both rectangular openings on 01 and confirm no fold appears as a cut. Use the machine prompts for your stock. The red dashes in the diagram represent continuous scores.

## Design Space mat previews

These screenshots show one copy on 12 × 12 inch mats with Mirror off. Match the shapes to the SVG names before loading. Design Space assigned a different order from the filenames. Dashed lines mark scores.

| Mat 1 · Charcoal · Basic Cut | Mat 2 · Ivory · Score + Basic Cut |
| --- | --- |
| [![Two wing panels and seven window and intake pieces](mats/01-wings.png)](mats/01-wings.png) | [![Two drives and the smaller bridge with attached score lines](mats/02-drives.png)](mats/02-drives.png) |
| **03-wings.svg** · No score lines | **02-drives.svg** · Check folds on all three pieces |
| **Mat 3 · Ivory · Score + Basic Cut** | **Mat 4 · Orange · Score + Basic Cut** |
| [![Hull with two rectangular cargo openings and separate roof](mats/03-hull.png)](mats/03-hull.png) | [![Scored pod with ten cut-only trim pieces](mats/04-freight.png)](mats/04-freight.png) |
| **01-hull.svg** · Both openings are cuts | **04-freight.svg** · Only the pod is scored |

## Assemble

1. **Build the orange pod first.** Fold the four long panels into a rectangular tube, glue the narrow seam inside, then fold in the three short flaps at each end and glue the broad end over them. Keep it square while drying. Target 60 × 52 × 22 mm. Use the same method for both ivory drives (96 × 30 × 30) and the bridge (44 × 38 × 14).
2. **Test the bay.** With the hull floor flat and its tapered nose to the left, fold both long walls upright. Raise the rear panel and glue its two tabs inside the walls. Slide the pod through both openings with 60 mm across the ship and 52 mm along it. It should project about 2 mm each side when centered. If tight, check the end flaps for excess glue and trim the openings a fraction at a time. Remove the pod.
3. **Close the hull.** The lid’s short panel forms the sloped windshield. Bend it down about 39° from the long roof. Fold the side tabs inward and the rear flap down. Dry-fit with the shallow tab sections above the two cargo openings. Glue the tabs inside the walls and rear, then glue the nose edge to the floor. Keep the bay clear. Once dry, repeat the slide test. The pod has no latch, so remove it for transport.
4. **Laminate the wing.** Align both charcoal silhouettes exactly, glue and press flat. The long straight edge is aft. Center the hull on top with the rear wall flush to that edge. The narrow forward edge of the wing runs under the hull just behind the cargo openings. Glue the hull down.
5. **Mount the drives.** Run them parallel to the hull, 4 mm in from each wingtip with 14 mm projecting behind the trailing edge. Glue only where the undersides contact the wing. Center one charcoal 26 mm square and one orange 17 mm square on each forward end. Put a 40 × 8 mm orange stripe on each drive roof and two 12 × 4 mm bars behind it, crosswise.
6. **Glaze the bridge.** Center the bridge on the roof with its front 110 mm aft of the nose tip and its 44 mm dimension running fore to aft. Use the 34 × 9 mm pane on its front, the 36 × 8 mm panes on the sides and the two 18 × 4 mm orange marks on top. Center the two 20 × 18 mm panes side by side on the sloping nose with a 4 mm gap.

## Kestrel pod dimensions · provisional

Both openings measure 54 × 24 mm, beginning 60 mm behind the nose and 4 mm above the floor. Keep the finished sliding section within 52 × 22 mm for nominal 1 mm clearance per edge. Keep raised details off this section. Actual clearance depends on folds and glue. A replacement pod can use the same orange net. The 60 mm pod spans a 56 mm hull. A wider ship could bury the ends even with identical openings. The wings, drives and bridge are glued in place.

### Before claiming compatibility between ships

Choose the intended ship sizes first. For each bay, specify the distance between the outer faces, insertion path, clearance for fingers, and how the pod stays put. This prototype has no retention mechanism. Test two distinct pods in both Kestrel and a second hull using the same stock. Check insertion, removal, retention and repeated swaps without trimming. Record which combinations pass before treating these dimensions as a standard.

Run `python3 build.py` then `python3 preview.py` to rebuild the cut SVGs and reference SVGs. PNG previews are separate exports.
