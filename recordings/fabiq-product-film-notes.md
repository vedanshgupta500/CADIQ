# fabiq — From approval to Fusion

The current product film is `fabiq-workflow-60s.mp4`, also retained as `fabiq-product-film-60s.mp4`. Both native windows remain visible throughout the 60-second edit. White/purple framing, pans and zooms, and the original 120 BPM electronic instrumental are retained. Synthesized mouse-click sounds and cursor cues follow the action timeline. No microphone or computer audio is included.

## Sequence

| Time | Workflow |
| --- | --- |
| 00–05 | Link to the active Fusion document; add the top cover. |
| 05–09 | Scroll through purchasing evidence; request AI explanation. |
| 09–18 | Approve the real 12-slot cover cut; Undo; approve again. |
| 18–23 | Add and approve the latch; Fusion frames the actual 4 mm bore. |
| 23–27 | Add the two fasteners; approve their contract part identity. |
| 27–33 | Add the fan; compare air freight and landed cost; approve sourcing. |
| 33–41 | Inspect BOM/spend, product-family impact and change history. |
| 41–48 | Open fabiq's native Preview; explode locally and highlight the cover. |
| 48–57 | Change to Cyan and Amber, clear the highlight, and collapse. Fusion stays assembled. |
| 57–60 | Return to the approved design and $295,824 family savings. |

## Capture and editing

`scripts/capture_workflow.py` records matched native app-window images with capture timestamps and document-bound bridge readbacks. This captures only fabiq and Fusion, regardless of other desktop windows. `Model.recordInteraction` writes click timestamps when Recording controls are enabled. Navigation/scroll markers are retained in the local take manifest.

`scripts/plan_workflow_film.py` resolves actual actions and successful bridge results into the 60-second timeline. Stable processing waits are condensed while retaining matching native before/after states. `scripts/render_workflow_film.py` composes both captured windows, pans/zooms into the relevant controls, adds synchronized cursor/click cues and mixes the original score. It does not substitute Blender geometry for the native Fusion viewport or native application Preview.

Raw captures, timelines, WAV and production intermediates are in the ignored `recordings/workflow-take/` folder. Finished video, poster and verification summary are included in Git. The earlier hardware-only Blender animation is a separate reusable asset.

## Preview implementation and checks

The bridge's `preview_mesh.py` tessellates the actual linked assembly after geometry changes and publishes an atomic, document-specific mesh snapshot. fabiq's SceneKit view displays those 66 solid bodies. Color changes affect local SceneKit materials only; explosion offsets affect local scene nodes only. The selected core component is highlighted, with other bodies neutral. Changed-part selection was also verified on the service latch.

Live testing covered Violet/Cyan/Amber, Clear highlight, Collapse, leaving/reopening Preview, and switching the selected changed part. The linked Fusion document and mesh remained unchanged during these presentation controls. Actual cover/latch volume reductions and STEP exports were read back after approval; Undo restored the original cover before repeat approval. Swift build and the 17 existing protocol/family/stage tests pass.

The CAD comes from the public OCP ORv3 PSU reference attributed in the repository README and `assets/provenance.json`. Purchasing evidence, volumes and economics are the app's synthetic scenario. The actual imported fastener quantity is two. Fan sourcing approval updates purchasing metadata and retains geometry.
