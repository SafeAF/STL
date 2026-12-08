import bpy, json, sys
from pathlib import Path
result = {'blender': bpy.app.version_string, 'python':sys.version,
 'object_voxel_remesh':hasattr(bpy.ops.object,'voxel_remesh'),
 'legacy_stl_export':hasattr(bpy.ops.export_mesh,'stl'),
 'legacy_stl_import':hasattr(bpy.ops.import_mesh,'stl'),
 'boolean_solver_values':[x.identifier for x in bpy.types.BooleanModifier.bl_rna.properties['solver'].enum_items],
 'remesh_properties':[x.identifier for x in bpy.types.RemeshModifier.bl_rna.properties]}
Path(__file__).with_name('verification').joinpath('blender_api.json').write_text(json.dumps(result,indent=2))
print(result)
