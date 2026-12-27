"""Apply the fleet binary-STL and BVH checks, then compare plate triangles."""
from pathlib import Path
import json
import struct

root = Path(__file__).resolve().parents[1]
audit = root.parent/'battleship/src/validate.py'
exec(compile(audit.read_text(),str(audit),'exec'),{'__file__':__file__})
kit = json.loads((root/'models/layout.json').read_text())


def triangles(name):
    raw = (root/name).read_bytes()
    count, = struct.unpack_from('<I',raw,80)
    assert len(raw) == 84+count*50
    return [t[3:12] for t in struct.iter_unpack('<12fH',raw[84:])]


plate = triangles(kit['plate']['file'])
index = 0
boxes = []
for part in kit['parts'].values():
    source = triangles(part['file'])
    dx,dy,dz = part['offset_mm']
    for t in source:
        target = struct.pack('<9f',*(a+b for a,b in zip(t,[dx,dy,dz]*3)))
        assert struct.unpack('<9f',target) == plate[index]
        index += 1
    l,w,h = part['dimensions_mm']
    assert all(x1+8<dx or dx+l+8<x0 or y1+8<dy-w/2 or dy+w/2+8<y0
               for x0,x1,y0,y1 in boxes)
    boxes.append((dx,dx+l,dy-w/2,dy+w/2))
assert index == len(plate)
print('All plate triangles match individual models with over 8 mm between boxes.')

# Check the combined binary directly too, including float rounding on translation.
import bpy
import bmesh
import hashlib
from mathutils.bvhtree import BVHTree

points,faces = {},[]
for t in plate:
    faces.append(tuple(points.setdefault(t[i:i+3],len(points)) for i in (0,3,6)))
mesh = bpy.data.meshes.new('Combined')
mesh.from_pydata(list(points),[],faces)
mesh.update()
bm = bmesh.new()
bm.from_mesh(mesh)
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert all(v.is_manifold for v in bm.verts)
assert all(f.calc_area()>1e-8 for f in bm.faces)
tree = BVHTree.FromBMesh(bm)
fv = [set(f.verts) for f in bm.faces]
assert not any(a<b and fv[a].isdisjoint(fv[b]) for a,b in tree.overlap(tree))
bm.free()

native = root/'models/airplanes.blend'
bpy.ops.wm.open_mainfile(filepath=str(native))
for name,part in kit['parts'].items():
    obj = bpy.context.scene.objects[name]
    assert tuple(obj.location) == tuple(part['offset_mm'])
    assert tuple(obj.scale) == (1,1,1) and not any(obj.rotation_euler)
    assert [tuple(c for i in f.vertices for c in obj.data.vertices[i].co)
            for f in obj.data.polygons] == triangles(part['file'])
    assert bpy.data.images[name+' | paint'].packed_file
result = dict(plate_sha256=hashlib.sha256((root/kit['plate']['file']).read_bytes()).hexdigest(),
              native_sha256=hashlib.sha256(native.read_bytes()).hexdigest(),
              plate_triangles=index, independent_models=len(boxes),
              plate_manifold=True, plate_nonadjacent_bvh_pairs=0, native_matches=True)
(root/'validation/plate.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
