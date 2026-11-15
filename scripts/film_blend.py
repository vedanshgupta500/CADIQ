"""Save an editable Blender project with baked hardware camera/part animation."""
import runpy,sys
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.argv=['film_scene.py','--','preview']
namespace=runpy.run_path(str(ROOT/'scripts/film_scene.py'))
scene=namespace['s'];camera=namespace['cam'];parts=namespace['parts'];setup=namespace['setup']
scene.render.fps=30;scene.frame_start=1;scene.frame_end=1800
frames=set(range(0,1800,30))|{1799}
for cut in [8,16,22,25,30,34,38,42,45,54,57]:frames.update([cut*30-1,cut*30])
for f in sorted(frames):
 scene.frame_set(f+1);setup(f/30)
 for prop in ['location','rotation_euler']:camera.keyframe_insert(data_path=prop,frame=f+1)
 camera.data.keyframe_insert(data_path='ortho_scale',frame=f+1)
 for obj,variant,group in parts:
  obj.hide_viewport=obj.hide_render
  for prop in ['location','color','hide_render','hide_viewport']:obj.keyframe_insert(data_path=prop,frame=f+1)
scene.frame_set(1)
scene.render.filepath=str(ROOT/'recordings/launch-film/editable-render/')
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'recordings/fabiq-hardware-animation.blend'),compress=True)
print('Saved editable hardware animation',flush=True)
