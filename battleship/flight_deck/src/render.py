"""Photograph the saved geometry, using the base kit's Cycles studio."""
import bpy
import sys
from mathutils import Vector
from pathlib import Path

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root / 'models/refit.blend'))
scene = bpy.context.scene
cam = scene.camera
views = {
    'aviation': ((786,-290,209),(563,-6,29),175,1.65),
    'ship': ((980,-1090,660),(355,0,26),728,2.32),
    'amidships': ((564,-279,230),(387,0,31),210,1.65),
    'bow': ((-78,-200,235),(78,0,9),142,1.65),
    'launch': ((372,260,165),(521,22,16),123,1.65),
}
args = sys.argv[sys.argv.index('--')+1:]
scene.render.resolution_x = int(args[0])
scene.cycles.samples = int(args[1])
scene.cycles.max_bounces = 4
for name in args[2:]:
    pos,target,width,ratio = views[name]
    cam.location = pos
    cam.rotation_euler = (Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = width
    scene.render.resolution_y = round(scene.render.resolution_x / ratio)
    scene.render.filepath = str(root / 'renders' / (name+'.png'))
    bpy.ops.render.render(write_still=True)
