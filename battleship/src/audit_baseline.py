"""Open the preserved working scene without modifying its source file."""
import bpy, sys, json, hashlib
from pathlib import Path
from mathutils import Vector, Matrix
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from studio import setup, render_views, material, wood
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'battleship.blend'))
rows = []
for ob in bpy.context.scene.objects:
    if ob.type == 'MESH':
        points = [ob.matrix_world@Vector(p) for p in ob.bound_box]
        rows.append(dict(name=ob.name, vertices=len(ob.data.vertices),
            min_mm=[min(p[i] for p in points) for i in range(3)],
            max_mm=[max(p[i] for p in points) for i in range(3)]))
report = dict(blender=bpy.app.version_string, objects=rows,
    presentation_transform='Rotate Z by 180 degrees to align the imported negative-X scene with positive-X layout.json. Source is not saved.',
    preserved_files={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
                     for n in ['battleship.blend','battleship.blend1','battleship.obj','generate.cjs']})
(ROOT/'validation'/'baseline_scene.json').write_text(json.dumps(report,indent=2)+'\n')
gray=material('Baseline naval gray',(.34,.39,.43)); timber=wood()
for ob in bpy.context.scene.objects:
    if ob.type=='MESH':
        ob.matrix_world = Matrix.Rotation(3.141592653589793, 4, 'Z') @ ob.matrix_world
        ob.data.materials.clear(); ob.data.materials.append(timber if 'hull' in ob.name else gray)
setup()
render_views(ROOT/'renders'/'baseline', ['bow_three_quarter','stern_three_quarter','port_elevation','overhead'])
