"""Render actual STEP-derived PSU meshes with choreographed 3D cameras."""
import bpy,json,math,sys,time
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'recordings/launch-film'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=1180;s.render.resolution_y=820;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
s.render.fps=15
sh=s.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.45;sh.color_type='OBJECT'
sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.3;sh.curvature_valley_factor=1.15
sh.show_specular_highlight=True;sh.show_object_outline=False;sh.background_type='WORLD'
s.display.render_aa='16';s.world.color=(.9,.9,.9)
s.view_settings.view_transform='Standard'
parts=[]
for variant in ['baseline','reviewed']:
 for i,d in enumerate(json.loads((OUT/'geometry'/(variant+'.json')).read_text())):
  name=d['name'];mesh=bpy.data.meshes.new(name);mesh.from_pydata(d['vertices'],[],d['faces']);mesh.update()
  ob=bpy.data.objects.new(variant+'-'+name,mesh);s.collection.objects.link(ob)
  if 'COVER' in name:group='cover';color=(.52,.43,.87,1)
  elif 'LATCH' in name:group='latch';color=(.47,.36,.82,1)
  elif '90236A120' in name:group='fastener';color=(.59,.48,.9,1)
  elif 'IMPELLER' in name or '410210' in name:group='fan';color=(.12,.14,.19,1)
  elif 'BASE_' in name:group='base';color=(.63,.67,.75,1)
  elif 'PCB_' in name:group='pcb';color=(.06,.31,.24,1)
  else:group='other';color=(.45,.49,.56,1)
  ob.color=color;parts.append((ob,variant,group))
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.lens=48
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def setup(t):
 # Smooth, deliberate movement; actual 3D camera motion and mesh translations.
 angle=-.88 + .18*math.sin(t*.14)
 target=Vector((0,0,.18));scale=6.15
 explosion=0;isolated=None;reviewed=t>=25
 if t<8:
  angle=-1.05+t*.047;scale=5.55+ease(t/8)*.6
 elif t<22:
  angle=-.72+(t-8)*.018;scale=6.2
 elif t<30:
  isolated='cover';angle=-1.1+(t-22)*.07;scale=5.8-.3*ease((t-22)/8)
 elif t<34:
  isolated='latch';target=Vector((2.44,-.365,.2));angle=-1.1+(t-30)*.14;scale=.95
 elif t<38:
  isolated='fastener';target=Vector((2.605,.105,.2));angle=-1.05+(t-34)*.12;scale=1.05
 elif t<42:
  isolated='fan';target=Vector((2.43,.10,.20));angle=1.5+(t-38)*.12;scale=1.1
 elif t<54:
  explosion=ease((t-42)/3.0);angle=-1.05+(t-42)*.06;scale=7.4;target=Vector((.35,0,.52))
 elif t<57:
  explosion=1-ease((t-54)/2.5);angle=-.33;scale=7.4;target=Vector((.35,0,.52))
 else:
  scale=6.6;angle=-.33+(t-57)*.025
 for ob,variant,group in parts:
  ob.hide_render=(variant!=('reviewed' if reviewed else 'baseline')) or (isolated is not None and group!=isolated)
  off={'cover':(0,0,1.25),'latch':(.4,-1.15,.55),'fastener':(.25,.3,1.8),'fan':(1.1,.1,.5),'base':(0,0,-.4),'pcb':(0,0,.25)}.get(group,(0,0,.25 if explosion else 0))
  ob.location=Vector(off)*explosion
  if group=='cover' and t<25:ob.color=(.68,.72,.79,1)
  elif group=='cover':ob.color=(.52,.43,.87,1)
 cam.location=target+Vector((math.sin(angle)*6,math.cos(angle)*-6,5.5))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if args and args[0]=='preview':
 for t in [2,24,27,32,36,40,48]:
  setup(t);s.render.filepath=str(OUT/f'preview-{t:02}.png');bpy.ops.render.render(write_still=True)
else:
 start=int(args[0]) if args else 0;end=int(args[1]) if len(args)>1 else 900
 for f in range(start,end):
  path=OUT/'frames'/f'{f:04}.png'
  if path.exists():continue
  setup(f/15);s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
  if f%30==0:print('PROGRESS',f,'of 900',flush=True)
