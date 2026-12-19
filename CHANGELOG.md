# Release notes

## v0.1.0-alpha.1 — Starling House

The first alpha demonstrates a custom SVG through the Maker 3 tool prompts in
Design Space for Mac. The physical result has not been tested.

### Verified in Design Space Beta 10.17.106

- A one-inch Basic Cut square reached Prepare. Design Space packed it near
  the upper left. Dragging it on the mat aligned its top left to the one-inch
  grid lines by visual inspection. The square job was canceled.
- The [Starling House SVG](examples/starling-house/starling-house.svg) imported
  as two Basic Cut layers, displayed at 7.88 × 4.25 inches. The four-line
  layer was changed to Score and attached to the house outline and cutouts.
- Prepare showed a single 12 × 12 inch mat with mirror off, one copy and
  four aligned creases including the glue tab. For 65 lb Light Cardstock
  at Default pressure, the app requested an empty Clamp A and a Single
  Scoring Wheel in Clamp B, followed by the Fine-Point Blade.
- Testing stopped before loading or pressing Go. No score, cut, dimensional
  accuracy, assembly fit or repeatability has been verified.

### Scope

The live workflow used desktop UI automation, including visual selection and
dragging. The included JavaScript helper covers parts of the square workflow
and was tested against a mock UI. There is no unattended job runner.
The Mac's network settings stayed unchanged. SVG upload used Design Space,
and a fully offline run remains unverified.

The Python package includes SVG geometry, a pen planner in mat inches,
simulated status, experimental serial status and private diagnostic capture.
Standalone Maker 3 authentication remains unverified. No device credential
is included. The standalone client cannot send motion jobs.

### Reproduce without hardware

From the source root with Python 3.12+, Node.js and the dev extras installed:

```sh
python -m maker3 plan examples/square.svg --units-per-inch 96 --x 1 --y 1
python -m maker3 status --offline --profile maker3 --json
python -m pytest -q
node --test tools/design_space_square.test.cjs
```

The optional upstream comparison needs a separately supplied FreeKnife
JavaScript module. See [README](README.md). For the design and assembly
steps, see [Starling House](examples/starling-house/README.md).
