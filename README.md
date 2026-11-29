# CADIQ

Native macOS companion for reviewing BOM-to-spend opportunities and applying approved changes to a real Open Compute Project PSU STEP assembly in Autodesk Fusion.

## Run

Clone this repository, then double-click `build.command` to build and open `fabiq.app`. macOS 14+, Swift command-line tools, and Python 3 are required. No Node server or API key is required for the built-in suggestions.

Run `install-bridge.command` to install the local Python bridge. In Fusion, press **Shift+S**, search for **ThreadlineBridge**, and enable its Run switch. After changing bridge source, turn it off and on. The internal name and `~/Library/Application Support/Threadline` IPC directory are retained for installation compatibility.

## Staged PSU build

The default workflow builds the real 3 kW PSU in five stages: enclosure, top cover, latch, fasteners, and fan. **Next stage** reveals the corresponding Fusion components and unlocks that stage's recommendation. Previously approved suggestions remain visible. The cost card starts at the $160.76 mechanical build baseline; the three manufacturing approvals total $288,000 annually across 12,000 family builds.

Each recommendation names the earlier 5.5 kW PSU (Mexico, 6,000/year) and BBU (Malaysia, 4,000/year) BOM matches. The new 3 kW PSU is assigned to Texas (2,000/year). Prices and savings remain synthetic and are labeled in the interface. The real STEP contains two mapped M3×9 fasteners; the staged build does not fabricate six screws. Fan options retain the arithmetic-consistent landed costs of $22.472 sea and $27.348 air at 25% tariff, for total annual opportunities of $354,336 and $295,824 respectively.

**Preview → Explode** opens an interactive SceneKit assembly inside CADIQ using read-only tessellations of the linked Fusion solids. Choose an approved component and a Violet, Cyan or Amber highlight; only that core component changes color. **Clear highlight**, **Collapse**, or leaving Preview restores the neutral presentation. These temporary controls send no Fusion command and never change CAD materials, geometry, or assembly positions. Drag to orbit, scroll to zoom, or use **Reset view**. Use **Use active** after installing the updated bridge to load the linked geometry initially. Stage and approval state remain attached to the Fusion document; the local Preview presentation is temporary.

**Reset changes** removes approved cuts and sourcing attributes and returns to Stage 1. Latch approval also frames the actual service bore in Fusion for inspection.

For the earlier one-shot view, use **CAD workspace → Legacy one-shot review**, or launch with `FABIQ_LEGACY_VIEW=1`.

## Link to a Fusion document

The **Fusion document** selector lists open Fusion designs. The actual linked document name and green linked state are shown in the workspace. Select the OCP PSU and press **Link**. **Use active** links the current supported design; **Follow active** follows switches without automatically approving changes.

If the PSU is not open, use **CAD workspace → Open original PSU STEP**. The source is `assets/ocp-original/Mechanical/PSU, V3, 200-277V IN, 48-50V OUT, 3KW.stp`.

Approvals are bound to the linked document's Fusion creation ID. Switching to another tab does not silently redirect a queued approval. The bridge activates the explicitly linked target before editing. Unmapped documents and stale/missing document IDs are rejected. If a linked document closes, select and link another open supported document.

## What approvals do

These are actual changes to imported OCP solids, rather than the earlier simplified shelf assembly:

| Opportunity | Real CAD operation | Resulting part ID | Illustrative savings / PSU |
| --- | --- | --- | ---: |
| Portfolio vent pattern | Twelve large rectangular slots across two-thirds of the cover cut through `FB_V3_PSU_COVER_` | `FAB-PSU-CVR-V12` | $14.40 |
| Standard latch access | 4 mm diameter bore cut through `FB_V3_PSU_LATCH_` | `FAB-PSU-LATCH-D4` | $9.00 |
| Fastener contract | Both real M3×9 occurrences mapped to a contract part identity; supplier attributes updated; geometry retained | `FST-M3-9-CONTRACT` | $0.60 |
| Fan sourcing | Stores the selected freight/tariff sourcing plan on the linked design; fan geometry is unchanged | Purchasing plan | $5.528 sea / $0.652 air |

Each geometric edit checks that the target remains a positive-volume solid and that its volume decreases. Features and sketches are tagged for reset. STEP export failure triggers rollback of that operation. **Reset changes** removes CADIQ's tagged cuts and restores original part numbers and sourcing attributes; it does not reconstruct a fake assembly.

The app's CAD image is rendered by Fusion from the linked model and refreshed on link, focus and approval. **Show in Fusion / Inspect in Fusion** activates and frames that document. The bridge reads actual CAD part identities and quantities (72 component instances in the reference assembly, including two M3×9 screws); the BOM tab presents the product-family purchasing scenario described below.

## Revised STEP output

Before the first change the bridge exports `exports/<document-id>/PSU-original-baseline.step`. Each successful approval then writes `exports/<document-id>/PSU-fabiq-reviewed.step` from the modified Fusion assembly. Use **Reveal STEP** to locate it, or **CAD workspace → Export reviewed STEP** to export again.

The downloaded source STEP and archive are preserved. The imported document itself is edited; the reviewed STEP is a new output file. Save the Fusion document manually if you want to preserve feature history and CADIQ approval attributes across Fusion sessions. STEP preserves the resulting geometry but not Fusion's full feature history or app metadata.

Geometry verification records are written next to the reviewed STEP as `verification-vent.json` and `verification-latch.json`.

## Recorded demo (60 seconds)

[Watch the current 60-second workflow film](recordings/fabiq-workflow-60s.mp4): CADIQ and Autodesk Fusion stay side by side throughout. Actual user actions show linking, BOM evidence, AI explanation, cover approval, Undo and repeat approval, latch inspection, contract pricing, fan freight choices, BOM/spend, Portfolio, Activity, and the app-only exploded Preview with temporary highlight colors. Cursor cues and mouse-click sounds are synchronized to the interaction timeline. The upbeat 120 BPM music and white/purple design language are retained. [Production and verification notes](recordings/fabiq-product-film-notes.md). `fabiq-product-film-60s.mp4` is an identical canonical copy.

The earlier [editable Blender hardware animation](recordings/fabiq-hardware-animation.blend) remains available as a separate hardware asset. The current workflow film uses the native CADIQ and Fusion windows.

[Watch the 60-second demo](recordings/fabiq-demo-60s.mp4) — 1080p, with Fusion and CADIQ side by side for the entire 60 seconds, captions and original instrumental music only. No microphone audio, original screen audio, or narration is included. The staged walkthrough shows the enclosure, cover, latch, fasteners, fan choice, exploded Preview and final $295,824 annual savings.

Sequence: family purchasing evidence → cover review → real 12-slot CAD cut and STEP export → $172,800 family saving → fan sea/air and tariff sensitivity → Portfolio. Cover volume changes from 55.9375 to 44.7862 cm³; Undo restores the original volume exactly.

The current film is assembled by `scripts/render_staged_demo.py` from matched native app-window captures. The original recording helpers remain in `scripts/render_demo.py` and `scripts/score_demo.py`. Raw takes, capture intermediates, local STEP exports and app binaries are excluded from Git; the finished 60-second video is included.

## Data and engineering scope

The public OCP CAD and CAD quantities are real. Prices, supplier/portfolio evidence, production volume and savings are synthetic hackathon fixtures. The costed mechanical subset is cover $54 + latch $17 + two fasteners at $0.48 + $88.80 of other mechanical parts = $160.76. Power electronics are outside this cost scope.

The two geometry operations demonstrate the approval-to-CAD mechanism. They have not been structurally, thermally, electrically or EMI qualified, and are not asserted to be production-ready OCP modifications. This version maps the named OCP PSU reference components; it does not automatically infer safe edits for arbitrary STEP files.

## Local explanations

**Why this part?** opens the purchasing justification. The fan explanation recalculates locally when freight or tariff changes. No network call or AI loading spinner is required. The optional developer CLI `scripts/codex_suggest.py` remains available separately; it is not part of the recorded app flow.

## Public source and provenance

Archive: https://drive.google.com/file/d/1v29mj4MlykyFwuU8bjU54QWVJsUwUB3S/view

OCP listing: https://ocpstagingweb2.opencompute.org/wiki/Open_Rack/SpecsAndDesigns

Project: https://www.opencompute.org/projects/rack-and-power/

The source archive contains PSU, PMI, IEC shelf and NEMA shelf STEP files plus mechanical drawings. Reference files and the archive checksum are retained in `assets/ocp-original` and `assets/provenance.json`; the duplicate ZIP is excluded from Git. Preserve attribution and review applicable OCP contribution terms for redistribution or production use.

## Architecture

`SwiftUI → document-bound command.json → Fusion polling thread → main-thread custom event → mapped PSU edit → STEP export + status + confirmation → SwiftUI`

Fusion API access stays on the main thread. `fusion-state.json` publishes open documents, the active document, explicit link, per-document approvals and preview/export paths. `psu-bom.json` and `psu-inspection.json` hold readbacks of the actual linked assembly. Requests are single-flight in the app and request IDs are idempotent.

## Checks

```
swift build
python3 -m unittest discover -s tests -v
python3 -m py_compile fusion/ThreadlineBridge/*.py scripts/codex_suggest.py
```

Runtime validation uses the installed Fusion: link the original PSU, apply cover/latch cuts and sourcing update, confirm reduced solid volumes and successful STEP export, and reset the original geometry. Protocol tests cover wrong-document/missing-link rejection and arbitrary-operation rejection.

**Undo last approval** removes the most recent approved edit on the linked document, restores its original part number, and refreshes the CAD snapshot, BOM, savings and reviewed STEP. Approve again to replay the change.

## Product family and recording

`data/product-family.json` is a deterministic synthetic scenario, generated with `python3 scripts/generate_family.py`. It contains 3 products (annual volumes 2,000 / 6,000 / 4,000), 432 purchase lines across Texas, Mexico and Malaysia, four supplier records, shared-part BOMs and service reserves. All costs cover mechanical enclosure and cooling, excluding electronics and battery cells. The original 3 kW build scope remains $160.76; spares $4.20 and warranty $3.60 make true cost $168.56 before approvals. Family savings are rollout estimates; Fusion edits only the linked real 3 kW assembly.

Cover / latch / fastener savings remain $14.40 / $9.00 / $0.60 per assembly. With 12,000 family builds these total $288,000 annually. The fan scenario adds `(28 − (16 × (1 + tariff/100) + freight) × 1.06) × 12000`: $66,336 via sea at 25% tariff, or $7,824 via air. Total waterfall: $354,336 sea / $295,824 air. Sea misses day-35 build; air arrives day 21. This is a scenario comparison, not a supplier quote or validated qualification.

Recording menu → Recording controls reveals Reset demo. Command–Shift–0 resets the linked geometry and all four approvals. Command–Shift–1 through 6: cover, approve, family impact, fan explanation, toggle air, Portfolio. Export operations run asynchronously without a blocking spinner; the final recording cuts export waits. Undo restores geometry, BOM and STEP, and can replay an approval.
