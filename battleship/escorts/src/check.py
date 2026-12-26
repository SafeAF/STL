"""Run the fleet's independent BMesh and binary STL audit on this inventory."""
from pathlib import Path
source = Path(__file__).resolve().parents[2]/'src/validate.py'
exec(compile(source.read_text(),str(source),'exec'),{'__file__':__file__})

import bpy
import struct
import json
import hashlib
from math import degrees

root = Path(__file__).resolve().parents[1]
kit = json.loads((root/'models/layout.json').read_text())
native = root/'models/escorts.blend'
bpy.ops.wm.open_mainfile(filepath=str(native))
scene = bpy.context.scene
assert abs(scene.unit_settings.scale_length-.001)<1e-7
assert len([o for o in scene.objects if 'part' in o])==len(kit['instances'])
for row in kit['instances']:
    ob = scene.objects[row['id']]
    assert ob.data==scene.objects['PRINT | '+row['part']].data
    assert ob['part']==row['part'] and list(ob.scale)==[1,1,1]
    assert max(abs(v-w) for v,w in zip(ob.location,row['position_mm']))<.001
    assert max(abs(degrees(v)-w) for v,w in zip(ob.rotation_euler,row['rotation_deg']))<.001
for name,part in kit['parts'].items():
    data = scene.objects['PRINT | '+name].data
    raw = (root/part['file']).read_bytes()
    assert [tuple(c for i in f.vertices for c in data.vertices[i].co) for f in data.polygons]==[
        t[3:12] for t in struct.iter_unpack('<12fH',raw[84:])]
result = dict(sha256=hashlib.sha256(native.read_bytes()).hexdigest(),poses=len(kit['instances']),
              meshes=len(kit['parts']),passed=True)
(root/'validation/native.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
