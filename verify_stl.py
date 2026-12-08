"""Independent STL round-trip integrity audit, run inside headless Blender.
blender -b --factory-startup -t 8 --python verify_stl.py
"""
import bpy, bmesh, json, math, struct
from pathlib import Path
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
path=ROOT/'grinning_dog.stl'
bpy.ops.import_mesh.stl(filepath=str(path),use_scene_unit=False)
ob=bpy.context.selected_objects[0]
bm=bmesh.new();bm.from_mesh(ob.data)
bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table();bm.faces.ensure_lookup_table()
parent=list(range(len(bm.verts)))
def find(x):
    while parent[x]!=x:
        parent[x]=parent[parent[x]];x=parent[x]
    return x
for e in bm.edges:
    a,b=(find(v.index) for v in e.verts)
    parent[b]=a
components={}
for v in bm.verts:components.setdefault(find(v.index),[]).append(v.index)
lo=[min(v.co[i] for v in bm.verts) for i in range(3)]
hi=[max(v.co[i] for v in bm.verts) for i in range(3)]
zero=[f for f in bm.faces if f.calc_area()<1e-10]
face_keys=set();dups=0
for f in bm.faces:
    key=tuple(sorted(v.index for v in f.verts))
    dups+=key in face_keys;face_keys.add(key)
bed=[f for f in bm.faces if max(abs(v.co.z) for v in f.verts)<.0001]
over=[f for f in bm.faces if f.normal.z < -math.cos(math.radians(45)) and f.calc_center_median().z>5]
tree=BVHTree.FromBMesh(bm,epsilon=0)
overlap=tree.overlap(tree)
# Blender's BVH face overlap test; exclude normal neighboring triangle contacts.
candidates=set()
fv=[set(v.index for v in f.verts) for f in bm.faces]
for a,b in overlap:
    if a<b and not fv[a].intersection(fv[b]):candidates.add((a,b))
report=dict(
    source='Fresh factory-startup Blender process; imported exported binary STL only',
    blender_version=bpy.app.version_string,
    bytes=path.stat().st_size,
    vertices=len(bm.verts),edges=len(bm.edges),triangles=len(bm.faces),
    bounding_box_min_mm=lo,bounding_box_max_mm=hi,
    dimensions_mm=[hi[i]-lo[i] for i in range(3)],
    connected_components=len(components),component_vertex_counts=sorted([len(x) for x in components.values()],reverse=True),
    boundary_edges=sum(e.is_boundary for e in bm.edges),
    nonmanifold_edges=sum(not e.is_manifold for e in bm.edges),
    nonmanifold_vertices=sum(not v.is_manifold for v in bm.verts),
    loose_vertices=sum(not v.link_edges for v in bm.verts),
    loose_edges=sum(not e.link_faces for e in bm.edges),
    inconsistent_winding_edges=sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
    degenerate_faces=len(zero),duplicate_faces=dups,
    signed_volume_mm3=bm.calc_volume(signed=True),surface_area_mm2=sum(f.calc_area() for f in bm.faces),
    euler_characteristic=len(bm.verts)-len(bm.edges)+len(bm.faces),
    planar_bed_contact_area_mm2=sum(f.calc_area() for f in bed),
    downward_over_45deg_area_mm2_above_base=sum(f.calc_area() for f in over),
    nonadjacent_bvh_intersection_pairs=len(candidates),
    intersection_pair_examples=list(sorted(candidates))[:20]
)
report['passed']=all([len(components)==1,report['nonmanifold_edges']==0,report['nonmanifold_vertices']==0,
    report['loose_vertices']==0,report['loose_edges']==0,report['inconsistent_winding_edges']==0,
    report['degenerate_faces']==0,dups==0,report['signed_volume_mm3']>0,
    abs(report['dimensions_mm'][2]-90)<.001,report['nonadjacent_bvh_intersection_pairs']==0,
    report['planar_bed_contact_area_mm2']>100])
(ROOT/'verification'/'stl_integrity.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2),flush=True)
bm.free()
if not report['passed']:raise RuntimeError('Independent exported STL integrity audit failed')
