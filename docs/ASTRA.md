# Running the demo with GPT-6.3 Astra

GPT-6.3 Astra is the intended desktop workflow for this release. Model identity alone does not provide control of a Mac. Use a session that can view and operate the Design Space app and read the local SVG. No model SDK or API key is part of the repository. Other models, operating systems, app versions and languages may behave differently. YMMV.

## Before the rehearsal

- Use Design Space for Mac with the Maker 3 profile. Sign in yourself. Keep other work saved and start with a blank project. Leave the cutter off for a preview-only run.
- The [upload step](https://help.cricut.com/hc/en-us/articles/360009556313-How-to-upload-images-into-Design-Space) sends artwork to Cricut. Only authorize the intended SVG. For an existing offline project, use an already downloaded copy and check [offline availability](https://help.cricut.com/hc/en-us/articles/360033894014-Design-Space-Offline-Feature).
- Use the prompt in the [README](../README.md#with-gpt-63-astra). The agent should pause for login, unexpected purchases, firmware prompts, or a request to replace unrelated work.

## Checkpoints

| Screen | What the operator should see |
| --- | --- |
| Upload | The file name is starling-house.svg. The guide artwork stays local. |
| Canvas | Four roofs, arched windows, star openings and a narrow right tab. Width 7.875 inches, height 4.25 inches. |
| Layers | Both names may appear as starling-house. Ungroup once if needed. The four-line thumbnail measures about 5.63 × 3.15 inches when selected. Change only this layer to Score. |
| Attached group | Select both rows, then Attach. Detach becomes available. |
| Prepare | One mat with Score and Basic Cut. Check all four crease positions and mirror off. Do not assume Canvas coordinates survive automatic packing. |

If the window layout differs, use the visible operation names and layer thumbnails. Avoid replaying saved screen coordinates. If the shape or operation is ambiguous, stop and ask for a visual check. The included JavaScript helper only rehearses the square on a mock interface.

## Beyond the preview

In a separate, supervised check we advanced to the tool prompts. For **Light Cardstock, 65 lb (176 gsm)** at Default pressure the app requested Clamp A empty, Single Scoring Wheel in B, then a Fine-Point Blade. [Cricut identifies the single wheel as 01 and the double wheel as 02](https://help.cricut.com/hc/en-us/articles/360009518113-Cricut-Scoring-Wheel-Tools). Tool choice depends on the actual material.

Keep loading, tool changes and Go under direct human control. The alpha stops short of validating any physical operation. Use a battery LED only in the paper lantern.
