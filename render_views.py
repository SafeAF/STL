"""Render views from a saved project without rebuilding the solid.
blender -b grinning_dog.blend -t 8 --python render_views.py -- --directory renders
"""
import bpy, argparse, sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--directory',default='renders')
p.add_argument('--views',nargs='+',default=['front','reference_angle','three_quarter','side'])
p.add_argument('--resolution',type=int,default=1000);p.add_argument('--samples',type=int,default=64)
p.add_argument('--old-camera',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
views={'front':((0,-200,82),(0,-2,45)),
       'reference_angle':((58,-195,112),(0,-3,47)),
       'three_quarter':((-140,-180,105),(0,0,45)),
       'side':((220,0,83),(0,0,45))}
if a.old_camera:
    views['reference_angle']=((-65,-190,108),(0,-3,47))
    views['three_quarter']=((140,-180,105),(0,0,45))
s=bpy.context.scene;s.cycles.device='CPU';s.cycles.use_denoising=False;s.cycles.samples=a.samples
s.render.threads_mode='FIXED';s.render.threads=8
s.render.resolution_x=a.resolution;s.render.resolution_y=a.resolution
out=ROOT/a.directory;out.mkdir(parents=True,exist_ok=True)
for name in a.views:
    loc,target=views[name];s.camera.location=loc
    s.camera.rotation_euler=(Vector(target)-s.camera.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
