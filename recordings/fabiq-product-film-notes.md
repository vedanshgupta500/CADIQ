# fabiq — Bring your knowledge with you

60-second, 1920 × 1080 product film with an original 120 BPM electronic instrumental. No computer audio, microphone recording, or voiceover.

## Storyboard

| Time | Story |
| --- | --- |
| 00–08 | New PSU design: full-assembly camera move beside fabiq. |
| 08–16 | Historical Mexico and Malaysia BOMs connect to the new Texas product. |
| 16–22 | Pan into the actual shared-cover recommendation and purchasing evidence. |
| 22–30 | Animated approval treatment; original cover changes to the reviewed 12-slot STEP geometry on the beat. |
| 30–34 | Real latch close-up and shared-service-part savings. |
| 34–38 | Real M3×9 fasteners and portfolio contract pricing. |
| 38–42 | Real fan assembly and the air-freight sourcing choice. |
| 42–54 | Explode the reviewed assembly and count up the family savings. |
| 54–60 | Reassemble; close on “Bring your knowledge with you.” |

## Assets

- Hardware: 66 solid bodies tessellated from original and reviewed OCP ORv3 PSU STEP exports. Source attribution is retained in the README and `assets/provenance.json`.
- Camera movement, isolation, explosion and reassembly: Blender renders of actual STEP-derived meshes, rather than recordings of Fusion camera movement.
- Interface: native fabiq captures, plus animated BOM and approval graphic treatments. This is an edited product narrative, not a continuous screen recording.
- Economics: the app's synthetic purchasing scenario; not verified supplier quotations or an SAP integration.
- Soundtrack: original electronic composition and synthesis for this film. 120 BPM, 30 bars, syncopated bass, electric-keyboard stabs, a repeating lead motif, drums and approval accents. No third-party music or system audio.

## Rebuild

Production intermediates in `recordings/launch-film/` are excluded from Git. Included scripts:

1. `scripts/film_geometry.py`: FreeCAD Python with its `lib` directory on `PYTHONPATH`. Requires original/reviewed STEP exports and linked assembly inspection JSON created by fabiq.
2. `scripts/film_scene.py`: run in Blender background mode to render component cameras and the exploded sequence.
3. `scripts/film_score.py`: Python with NumPy and SciPy, producing an original stereo WAV.
4. `scripts/film_edit.py`: Python with Pillow and NumPy; FFmpeg composites and masters the film. Requires native UI captures in `recordings/v2-take/`.
5. `scripts/film_blend.py`: run in Blender background mode to bake an editable 30 fps camera and hardware animation into `recordings/fabiq-hardware-animation.blend`.

Pass `-- preview` after Blender's `--python scripts/film_scene.py` argument for geometry stills. `film_edit.py --preview` produces layout stills. Finished MP4 and poster are retained; raw captures, STEP intermediates, rendered frames and WAV are local production assets.
