![maker3control — From SVG to a score-and-cut mat. Illustrated Starling House lantern.](docs/images/hero.png)

# maker3control

[![Build status](https://github.com/busse/maker3control/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/busse/maker3control/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/github/license/busse/maker3control)](LICENSE)
[![Latest release including prereleases](https://img.shields.io/github/v/release/busse/maker3control?include_prereleases)](https://github.com/busse/maker3control/releases)

**[Alpha 1](CHANGELOG.md) · [MIT](LICENSE) · [Astra walkthrough](docs/ASTRA.md) · [Download the SVG](https://raw.githubusercontent.com/busse/maker3control/main/examples/starling-house/starling-house.svg)**

Turn a custom SVG into a mat you can review in Cricut Design Space. The example is **Starling House**, a four-sided paper lantern with arched windows, star cutouts and a single glue tab. The illustration above shows the intended result. The physical build is still untested.

Designed for **GPT-6.3 Astra** with desktop control on macOS. **YMMV with other models and app versions.** You can also follow the steps yourself. The Python tools run locally without a model or an API key.

## [Kestrel K–01 · Exploration corvette](examples/kestrel/README.md)

[![Paper Kestrel with swept wings, twin drives and an orange cargo pod extended from the hull](examples/kestrel/kestrel.png)](examples/kestrel/README.md)

Build a 10-inch paper spacecraft from four sheets of cardstock. The cargo pod is designed to slide out from either side. Start with the [four cut files](examples/kestrel/README.md#four-sheets), compare your layout with the [Design Space screenshots](examples/kestrel/README.md#design-space-mat-previews), then follow the [assembly guide](examples/kestrel/README.md#assemble).

We verified all four mat previews. Cutting, physical fit and compatibility with other ships remain untested.

## Demo 02 · [The Observatory](examples/observatory/README.md)

[![Two illustrated positions of a rotating shutter inside an octagonal paper observatory](examples/observatory/observatory.png)](examples/observatory/README.md)

Turn a paper sleeve 45° to switch between sunbursts and star trails. The [three SVGs and assembly guide](examples/observatory/README.md) include a removable faceted dome and a cut-only sleeve. This prototype has passed digital geometry checks. We verified all three mat previews and Maker 3 tool prompts in Design Space. Physical fit is untested.

## Try the lantern

![Flat pattern with dashed orange folds and the four Design Space steps](docs/images/workflow.png)

1. Download [starling-house.svg](examples/starling-house/starling-house.svg) using GitHub’s **Download raw file** button. Upload that SVG to a blank Design Space Canvas. New uploads require internet access.
2. Check the overall size before ungrouping. Design Space displayed **7.88 × 4.25 in**. Select only the layer whose thumbnail shows four vertical lines. Change its operation from **Basic Cut** to **Score**.
3. Leave the house on **Basic Cut**. Select both layers and choose **Attach** so the folds stay aligned with the walls.
4. Choose **Make** to review **Prepare**. Expect one 12 × 12 inch mat, one copy, mirror off, both operations and four dashed lines. The rightmost crease belongs at the glue tab. Stop here for a preview-only test.

**Two Basic Cut layers would slice the house apart.** If you see two mats or a missing crease, return to Canvas before proceeding. [Assembly guide and tool notes](examples/starling-house/README.md) · [Cricut’s Attach guide](https://help.cricut.com/hc/en-us/articles/360009380514-How-to-use-Attach-in-Design-Space)

## With GPT-6.3 Astra

Open this repository in a desktop session with access to the Design Space window. Try this prompt:

> Use a new blank project in Cricut Design Space for Maker 3. You may upload only examples/starling-house/starling-house.svg. Verify the size, change only the four vertical fold lines to Score, leave the house on Basic Cut, and attach both layers. Show me the single mat preview and verify the glue-tab crease. Stop before Continue. Leave existing projects and network settings alone.

The [operator guide](docs/ASTRA.md) covers common surprises, including duplicate layer names. The agent uses the visible app. There is no bundled model, unattended cutter or one-command Design Space integration.

## What we verified

| Workflow | Alpha result |
| --- | --- |
| Design Space Beta 10.17.106 on macOS | Imported Starling House, attached both operations and reached the Maker 3 tool prompts. |
| 65 lb Light Cardstock | Design Space requested the Single Scoring Wheel first and the Fine-Point Blade next. Testing stopped before loading. |
| Square placement | Canvas position changed on Prepare. A separate drag aligned the square visually with the one-inch mat grid. |
| Local Python tools | SVG geometry, pen plans in inches, and status simulations using dummy credentials. |
| Still open | Physical scoring, cutting, fit, a fully offline Design Space run and standalone Maker 3 authentication. |

## Try the planner without a machine

From a checkout with Python 3.12 or later, run the following commands. Both use the standard library.

```sh
python3 -m maker3 plan examples/square.svg --units-per-inch 96 --x 1 --y 1
python3 -m maker3 plan examples/starling-house/starling-house.svg --units-per-inch 200 --x 1 --y 1
```

The square starts at (1, 1) inches, traces four inches and lifts. The planner treats **every path as pen geometry**, including the lantern folds. It ignores SVG viewport scaling and uses the supplied units per inch. It checks nominal mat bounds only. Use Design Space for the actual Score and Basic Cut operations.

## Develop and test

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m maker3 status --offline --profile maker3 --json
python -m pytest -q
node --test tools/design_space_square.test.cjs
```

Use Node.js 22+ for the JavaScript tests. GitHub Actions runs both suites on Linux (Python 3.12) and macOS (Python 3.14) for pushes and pull requests. CI downloads and verifies a pinned FreeKnife module. Local runs skip the upstream comparisons unless you supply it separately. See [status and test notes](docs/STATUS.md) and the [square rehearsal](DESIGN_SPACE.md).

**Hardware boundary.** The standalone CLI cannot transmit a motion job. Experimental serial status can reset session state and clear machine errors. The CLI examples above run offline. Keep credentials, device identifiers and raw logs out of issues.

## License and attribution

[MIT](LICENSE) covers the original project code, documentation and artwork. [FreeKnife](https://github.com/OddPig/FreeKnife) informed the interoperability work. Its JavaScript is an optional external test reference and retains its own license. No Design Space binaries or device credentials are included.

Independent community project. No affiliation with or endorsement by Cricut or OpenAI.
