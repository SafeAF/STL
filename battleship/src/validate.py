"""Fresh-process independent audit of exported STLs and assembled layout.

blender -b --factory-startup -t 8 --python battleship/src/validate.py
No generation functions are imported. Coordinates come from the saved binary STLs.
"""
import bpy,bmesh,json,struct,math,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
layout=json.loads((ROOT/'models/layout.json').read_text());rows=[]
for name,p in layout['parts'].items():
    path=ROOT/p['file'];raw=path.read_bytes();count=struct.unpack_from('<I',raw,80)[0]
    assert len(raw)==84+count*50
    vertices=[];faces=[];vertex_ids={};stored_bad_normals=0
    for i in range(count):
        nums=struct.unpack_from('<12fH',raw,84+i*50);idx=[];points=[]
        for k in [3,6,9]:
            v=tuple(round(x,5) for x in nums[k:k+3]);points.append(Vector(v))
            if v not in vertex_ids:vertex_ids[v]=len(vertices);vertices.append(v)
            idx.append(vertex_ids[v])
        faces.append(idx)
        calc=(points[1]-points[0]).cross(points[2]-points[0]).normalized()
        if calc.dot(Vector(nums[:3]))<.999:stored_bad_normals+=1
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table();bm.edges.ensure_lookup_table();bm.faces.ensure_lookup_table()
    parent=list(range(len(bm.verts)))
    def find(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for e in bm.edges:parent[find(e.verts[0].index)]=find(e.verts[1].index)
    comp=len({find(i) for i in range(len(bm.verts))})
    lo=[min(v.co[i] for v in bm.verts) for i in range(3)];hi=[max(v.co[i] for v in bm.verts) for i in range(3)]
    dims=[hi[i]-lo[i] for i in range(3)]
    tree=BVHTree.FromBMesh(bm,epsilon=0)
    fv=[{v.index for v in f.verts} for f in bm.faces]
    # Intersection candidates excluding adjacency. This is a BVH test, not an exact solid proof.
    pairs=sorted({(a,b) for a,b in tree.overlap(tree) if a<b and not fv[a].intersection(fv[b])})
    keys=[tuple(sorted(v.index for v in f.verts)) for f in bm.faces]
    row=dict(part=name,file=p['file'],sha256=hashlib.sha256(raw).hexdigest(),triangles=count,
        dimensions_mm=[round(d,5) for d in dims],min_z_mm=lo[2],connected_components=comp,
        nonmanifold_edges=sum(not e.is_manifold for e in bm.edges),
        nonmanifold_vertices=sum(not v.is_manifold for v in bm.verts),
        winding_errors=sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
        degenerate_faces=sum(f.calc_area()<1e-8 for f in bm.faces),duplicate_faces=len(keys)-len(set(keys)),
        loose_edges=sum(not e.link_faces for e in bm.edges),stored_normal_errors=stored_bad_normals,
        signed_volume_mm3=round(bm.calc_volume(signed=True),5),
        bed_contact_mm2=round(sum(f.calc_area() for f in bm.faces if all(abs(v.co.z)<.001 for v in f.verts)),4),
        downward_area_above_45deg_mm2=round(sum(f.calc_area() for f in bm.faces if f.normal.z<-.7072 and f.calc_center_median().z>1),4),
        nonadjacent_bvh_pairs=len(pairs),bvh_pair_examples=pairs[:10],
        fits_ender3v2=dims[0]<=220 and dims[1]<=220 and dims[2]<=250,
        bounds_match_manifest=all(abs(dims[i]-p['dimensions_mm'][i])<.002 for i in range(3)))
    row['passed']=all(row[k]==0 for k in ['nonmanifold_edges','nonmanifold_vertices','winding_errors','degenerate_faces','duplicate_faces','loose_edges','stored_normal_errors','nonadjacent_bvh_pairs']) and comp==1 and row['signed_volume_mm3']>0 and row['bed_contact_mm2']>0 and abs(lo[2])<.001 and row['fits_ender3v2'] and row['bounds_match_manifest']
    rows.append(row);bm.free();bpy.data.meshes.remove(mesh)
    print(name,'PASS' if row['passed'] else 'FAIL',json.dumps({k:v for k,v in row.items() if k in ['nonmanifold_edges','nonmanifold_vertices','degenerate_faces','nonadjacent_bvh_pairs','stored_normal_errors','connected_components']}),flush=True)

def half_beam(x):
    s=layout['hull']['stations'];l=layout['hull']['length'];b=layout['hull']['beam']
    t=x/l
    for (xa,wa),(xb,wb) in zip(s,s[1:]):
        if xa<=t<=xb:return (wa+(wb-wa)*(t-xa)/(xb-xa))*b/2
    return 0
clearances=[]
for mount in layout['deck_mounts']:
    x0,y0,x1,y1=mount['footprint_mm']
    clearance=min(half_beam(x)-abs(y) for x in [x0,x1] for y in [y0,y1])
    clearances.append(dict(id=mount['id'],conservative_bbox_edge_clearance_mm=round(clearance,3),passed=clearance>=0))
report=dict(method='Fresh process: independently parsed binary STL; welded at 0.00001 mm, bmesh topology + BVH. No physical print/fit proof.',
    blender=bpy.app.version_string,parts=rows,deck_bbox_clearances=clearances,
    all_stls_passed=all(r['passed'] for r in rows),all_deck_footprints_inside_reference=all(r['passed'] for r in clearances))
(ROOT/'validation/stl_integrity.json').write_text(json.dumps(report,indent=2)+'\n')
if not(report['all_stls_passed'] and report['all_deck_footprints_inside_reference']):raise RuntimeError('STL / layout audit failed; see report')
print('ALL EXPORTED STLS AND DECK FOOTPRINTS PASS',flush=True)
