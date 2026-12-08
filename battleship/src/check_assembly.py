"""Independent interference check on assembled printed components, from saved .blend.

Broad phase uses world bounds; exact Boolean intersections measure overlapping solids.
Touching glue faces are allowed. Metal stock is excluded from the solid interference audit.
"""
import bpy,bmesh,json,hashlib,struct
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'models/battleship.blend'))
objects=[o for o in bpy.context.scene.objects if o.type=='MESH' and 'part' in o]
manifest=json.loads((ROOT/'models/layout.json').read_text())
assert len(objects)==len(manifest['instances'])
by_name={ob.name:ob for ob in objects}
for row in manifest['instances']:
    ob=by_name[row['id']]
    assert ob['part']==row['part']
    assert all(abs(ob.location[i]-row['position_mm'][i])<.001 for i in range(3))
    assert all(abs(__import__('math').degrees(ob.rotation_euler[i])-row['rotation_deg'][i])<.001 for i in range(3))
geometry_matches=[]
for name,p in manifest['parts'].items():
    ob=bpy.data.objects['MASTER '+name]
    key=lambda coords:tuple(sorted(tuple(round(c,5) for c in v) for v in coords))
    native={key([ob.data.vertices[i].co for i in f.vertices]) for f in ob.data.polygons}
    raw=(ROOT/p['file']).read_bytes();n=struct.unpack_from('<I',raw,80)[0];stl=set()
    for i in range(n):
        nums=struct.unpack_from('<12fH',raw,84+i*50)
        stl.add(key([nums[3:6],nums[6:9],nums[9:12]]))
    assert native==stl,name+' native triangles differ from exported STL'
    geometry_matches.append(name)
bounds={}
for ob in objects:
    pts=[ob.matrix_world@Vector(p) for p in ob.bound_box]
    bounds[ob.name]=([min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)])
rows=[];checked=0
for idx,a in enumerate(objects):
    for b in objects[idx+1:]:
        la,ha=bounds[a.name];lb,hb=bounds[b.name]
        if any(min(ha[i],hb[i])-max(la[i],lb[i])<=.005 for i in range(3)):continue
        checked+=1
        test=a.copy();test.data=a.data.copy();bpy.context.scene.collection.objects.link(test)
        bpy.context.view_layer.objects.active=test
        mod=test.modifiers.new('Independent intersection','BOOLEAN');mod.operation='INTERSECT';mod.solver='EXACT';mod.object=b
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bm=bmesh.new();bm.from_mesh(test.data);volume=abs(bm.calc_volume(signed=True));bm.free()
        rows.append(dict(a=a.name,b=b.name,intersection_volume_mm3=round(volume,5),passed=volume<.05))
        bpy.data.objects.remove(test,do_unlink=True)
bad=[r for r in rows if not r['passed']]
report=dict(method='Exact Blender Boolean intersection on world-transformed assembled printed solids. Volume tolerance 0.05 mm3. Coplanar mating faces allowed.',
    native_blend_sha256=hashlib.sha256((ROOT/'models/battleship.blend').read_bytes()).hexdigest(),
    native_meshes_match_exported_stl=geometry_matches,native_poses_match_manifest=True,
    exclusions=['Brass/wire/chain references','Wooden hull (all deck contacts checked against Z=0 separately)'],
    objects=len(objects),broadphase_candidate_pairs=checked,pairs=rows,unexpected_interferences=bad,passed=not bad)
(ROOT/'validation/assembly_interference.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2),flush=True)
if bad:raise RuntimeError('Assembled printed parts interfere')
