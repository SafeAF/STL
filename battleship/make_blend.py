"""Import the generated OBJ and save a native metric Blender scene."""
from pathlib import Path
import bpy
from mathutils import Vector
root = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
# OBJ importer uses Y-up conventions by default; preserve the authored Z-up axes.
if hasattr(bpy.ops.wm, "obj_import"):
    bpy.ops.wm.obj_import(filepath=str(root / "battleship.obj"), forward_axis='NEGATIVE_Y', up_axis='Z')
else:
    bpy.ops.import_scene.obj(filepath=str(root / "battleship.obj"), axis_forward='-Y', axis_up='Z')
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'MILLIMETERS'
scene.unit_settings.scale_length = 0.001
# One Blender unit = one mm, as in the source geometry.
for obj in scene.objects:
    obj.select_set(False)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            r = area.spaces.active.region_3d
            r.view_location = Vector((355.6, 0, 15))
            r.view_distance = 920
            r.view_rotation = Vector((0.6, -1, 0.7)).to_track_quat('Z','Y')
            r.view_perspective = 'ORTHO'
            area.spaces.active.clip_end = 10000
            area.spaces.active.shading.color_type = 'MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(root / "battleship.blend"))
