# Design Space as a local backend for the one-inch square

## Alpha rehearsal on macOS

Desktop UI automation reached the tool prompts in Design Space Beta 10.17.106.
See the [release record](CHANGELOG.md). We used the visible Mac controls,
without injecting the JavaScript helper. Two tiles shared the Square label,
so the sharp-cornered one was selected visually. The Position menu was
unavailable in this layout. We used the Canvas grid, then separately dragged
the square on Prepare. The native SVG upload for Starling House succeeded.
The rehearsal left networking unchanged.

## Offline options

Cricut requires internet access for [new artwork uploads](https://help.cricut.com/hc/en-us/articles/360009556313-How-to-upload-images-into-Design-Space).
Do not upload user artwork without permission. For the exact [sample SVG](examples/square.svg),
use an already uploaded and downloaded copy if available. Otherwise use the free
Basic Shapes square to reproduce the same outline locally. This substitutes
geometry and does not test SVG import. Cricut's [offline guide](https://help.cricut.com/hc/en-us/articles/360033894014-Design-Space-Offline-Feature)
requires prior setup and sign-in. Free shapes have a seven-day offline window.
Stay signed in. Cache availability on this Mac is unknown.

## Evidence and limits

Static inspection of the installed macOS 10.17.106 renderer found data-test-id
markers for Upload-Image-Button, SidebarLeft-BasicShapes-Anchor, dynamic
BasicShapes-Shape-Div@ tiles, numeric toolbar fields, CanvasToolbarOperationType-CutBasic-Button,
Canvas-MakeIt-Button and MatPreview-FooterCancel-Button. These are internal
UI labels and can change between releases. The numeric controls have form
and blur handlers. The mock tests do not exercise the live app or offline cache. The helper is a renderer DOM prototype tested on a mock document. It neither launches the app nor attaches to it.

Run the mock tests from the repository root with
`node --test tools/design_space_square.test.cjs`.

## Future Canvas-only rehearsal

Use an isolated scratch project with the cutter powered off and disconnected.
Keep internet disconnected during the offline rehearsal. If the app requires
sign-in or content renewal, stop. Do not change an existing project.
The [helper](tools/design_space_square.js) defines a function for a Canvas
renderer console if available. It needs the Canvas document, not Home or Tabs.
Load its function definition once. Invoke each stage separately and inspect
the result before continuing. Do not run the fixture tests in the app.

1. Confirm inch units, a blank Canvas and the intended Maker 3 profile.
   Run `await prepareSquare(document, 'inspect')` for visible control counts.
2. Insert the cached SVG manually or call
   `await prepareSquare(document, 'insert-basic-square')` once.
   If the English tile label is missing or ambiguous, select Square manually.
   Verify exactly one square is selected. The helper cannot verify selection
   count, shape identity or units from the numeric fields.
3. Verify Basic Cut manually. Run
   `await prepareSquare(document, 'size-selected-square-inches')` and then
   `await prepareSquare(document, 'position-selected-square-inches')`.
   Check width, height, X and Y are all 1 inch after reselecting the object.
   The helper checks field readback only. Edits can be partial on failure.
4. The helper stops here. For a future manual preview, choose Make and
   On Mat if prompted. Verify one copy, 12 × 12 inch mat, mirror off,
   one square and no extra contours. Stop at [Prepare](https://help.cricut.com/hc/en-us/articles/26762475430167-Prepare-screen-Design-Space-Guide).
   Do not choose Continue or proceed to connection, loading or execution.
   If the app asks to connect sooner, cancel.

Design Space [packs artwork to save material](https://help.cricut.com/hc/en-us/articles/360009380514-How-to-use-Attach-in-Design-Space).
The planner's square spans (1, 1) to (2, 2) inches, but Canvas X/Y do not
guarantee that physical placement. Check the mat preview separately.
Attach preserves relative spacing and cannot anchor a single square to the mat.
