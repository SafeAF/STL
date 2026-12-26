"""Run the inherited independent binary reader with a carrier-specific output root."""
from pathlib import Path
source = Path(__file__).resolve().parents[2]/'src/validate.py'
exec(compile(source.read_text(),str(source),'exec'),{'__file__':__file__})

# Verify that the saved Blender poses and linked triangles reproduce the checked STLs.
import bpy
import json
import struct
import hashlib
from math import degrees

root = Path(__file__).resolve().parents[1]
layout = json.loads((root/'models/layout.json').read_text())
native = root/'models/carrier.blend'
bpy.ops.wm.open_mainfile(filepath=str(native))
scene = bpy.context.scene
assert len([ob for ob in scene.objects if 'part' in ob]) == len(layout['instances'])
for row in layout['instances']:
    ob = scene.objects[row['id']]
    assert ob.data==scene.objects['PRINT | '+row['part']].data
    assert ob['part']==row['part'] and list(ob.scale)==[1,1,1]
    assert max(abs(v-w) for v,w in zip(ob.location,row['position_mm']))<.001
    assert max(abs(degrees(v)-w) for v,w in zip(ob.rotation_euler,row['rotation_deg']))<.001
for name,part in layout['parts'].items():
    raw = (root/part['file']).read_bytes()
    data = scene.objects['PRINT | '+name].data
    assert [tuple(c for i in f.vertices for c in data.vertices[i].co) for f in data.polygons]==[
        t[3:12] for t in struct.iter_unpack('<12fH',raw[84:])]
wood = json.loads((root/'models/wood.json').read_text())['solids']
for key,(points,z,h) in wood.items():
    ob = scene.objects['WOOD | '+key]
    vs = [ob.matrix_world@v.co for v in ob.data.vertices]
    assert abs(min(v.z for v in vs)-z)<.001 and abs(max(v.z for v in vs)-z-h)<.001
    assert all(any(abs(v.x-x)<.001 and abs(v.y-y)<.001 for v in vs) for x,y in points)
result = dict(sha256=hashlib.sha256(native.read_bytes()).hexdigest(),poses=len(layout['instances']),
              meshes=len(layout['parts']),wood=list(wood),passed=True)
(root/'validation/native.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
