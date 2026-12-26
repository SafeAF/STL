"""Run the existing independent STL reader against this kit, then audit integration."""
import bpy
import bmesh
import json
import hashlib
import struct
from pathlib import Path
from math import degrees
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
source = ROOT.parent / 'src/validate.py'
# The base validator derives its output root from __file__. Keep its receipts separate.
exec(compile(source.read_text(),str(source),'exec'),{'__file__':__file__})
layout = json.loads((ROOT / 'models/layout.json').read_text())
base = json.loads((ROOT.parent / 'models/layout.json').read_text())
native = ROOT / 'models/refit.blend'
bpy.ops.wm.open_mainfile(filepath=str(native))
scene = bpy.context.scene
by_name = {o.name:o for o in scene.objects}
rows = layout['instances']
new = [by_name[r['id']] for r in rows]
existing = [by_name[r['id']] for r in base['instances']]
existing += [o for o in scene.objects if any(c.name.startswith('FABRICATED') for c in o.users_collection)]
for r in rows + base['instances']:
    o = by_name[r['id']]
    assert o['part'] == r['part'] and list(o.scale) == [1,1,1]
    assert max(abs(v-w) for v,w in zip(o.location,r['position_mm'])) < .001
    assert max(abs(degrees(v)-w) for v,w in zip(o.rotation_euler,r['rotation_deg'])) < .001
for name,p in layout['parts'].items():
    objs = [o for o in new if o['part']==name]
    assert len(objs)==p['quantity']>0
    mesh = bpy.data.objects['REFIT master '+name].data
    assert all(o.data == mesh for o in objs)
    raw = (ROOT/p['file']).read_bytes()
    assert [tuple(c for i in f.vertices for c in mesh.vertices[i].co) for f in mesh.polygons] == [
        v[3:12] for v in struct.iter_unpack('<12fH',raw[84:])]
bounds = {}
for ob in new+existing:
    pts = [ob.matrix_world @ Vector(p) for p in ob.bound_box]
    bounds[ob.name] = [(min(p[i] for p in pts),max(p[i] for p in pts)) for i in range(3)]
pairs = []
for idx,a in enumerate(new):
    for b in new[idx+1:]+existing:
        if any(min(h,j)-max(l,k)<=.001 for (l,h),(k,j) in zip(bounds[a.name],bounds[b.name])):
            continue
        test = a.copy()
        test.data = a.data.copy()
        scene.collection.objects.link(test)
        bpy.context.view_layer.objects.active = test
        mod = test.modifiers.new('Clash','BOOLEAN')
        mod.operation = 'INTERSECT'
        mod.solver = 'EXACT'
        mod.object = b
        assert 'FINISHED' in bpy.ops.object.modifier_apply(modifier=mod.name)
        bm = bmesh.new()
        bm.from_mesh(test.data)
        volume = abs(bm.calc_volume(signed=True))
        bm.free()
        bpy.data.objects.remove(test,do_unlink=True)
        pairs.append(dict(a=a.name,b=b.name,volume_mm3=round(volume,6),passed=volume<.001))
        print(pairs[-1])
report = dict(refit_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),
    new_instances=len(new), existing_parts_and_fabrication=len(existing), poses_and_new_stl_match=True,
    method='New against new and existing prints and fabricated items, shown pose only. World bounds overlap above 0.001 mm on all axes, exact Boolean volume below 0.001 cubic mm allowed.',
    pairs=pairs, passed=all(p['passed'] for p in pairs))
(ROOT/'validation/assembly.json').write_text(json.dumps(report,indent=2)+'\n')
assert report['passed']
