"""Millimetre solids and per-triangle paint codes for the editable scene."""
from pathlib import Path
import struct
import json
import numpy as np
from manifold3d import Manifold as M, CrossSection, OpType

ROOT = Path(__file__).resolve().parents[1]
COLORS = dict(navy='234969', sea='487998', ice='b7cdd1', yellow='f1b739', rust='b63825',
              black='212d38', glass='102333', white='fcf2d8', deck='576c79', gray='889aa2',
              edge='adbabc', dark='435664', wood='ad7350', teal='387675')
paints, parts, poses, solids = {}, {}, [], {}
TRI = struct.Struct('<12fH')


def paint(m, color):
    assert color in COLORS
    m = m.as_original()
    paints[m.original_id()] = color
    return m


def box(x,y,z,l,w,h,color='gray',bevel=0):
    if bevel:
        a,b = l/2,w/2
        c = bevel
        return prism([(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),
                      (-a,b-c),(-a,-b+c)],z,h,color).translate((x,y,0))
    return paint(M.cube((l,w,h)).translate((x-l/2,y-w/2,z)),color)


def prism(points,z,h,color):
    area = sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1]))
    cross = CrossSection(points if area>0 else points[::-1])
    return paint(M.extrude(cross,h).translate((0,0,z)),color)


def profile(points,y,w,color):
    return prism(points,-w/2,w,color).rotate((90,0,0)).translate((0,y,0))


def disc(x,y,z,d,h,color='gray',top=None,n=32):
    return paint(M.cylinder(h,d/2,(top if top is not None else d)/2,n).translate((x,y,z)),color)


def axle(x,y,z,d,length,color,axis='Y'):
    rot = (90,0,0) if axis=='Y' else (0,90,0)
    return disc(0,0,-length/2,d,length,color).rotate(rot).translate((x,y,z))


def join(*items):
    return M.batch_boolean(items,OpType.Add)


def save(name,model,group):
    m = model.simplify(.001)
    assert len(m.decompose())==1 and m.volume()>0, (name,m.status(),len(m.decompose()))
    mesh = m.to_mesh()
    vs = np.array(mesh.vert_properties[:,:3],dtype='<f4')
    vs[np.abs(vs)<1e-6] = 0
    low = vs.min(axis=0)
    assert abs(low[2])<1e-5,(name,low)
    dims = (vs.max(axis=0)-low).round(4).tolist()
    path = ROOT / 'parts' / (name+'.stl')
    faces = vs[mesh.tri_verts]
    normals = np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
    normals /= np.linalg.norm(normals,axis=1)[:,None]
    with path.open('wb') as f:
        f.write(('Chooch CV-28 / mm / '+name).encode().ljust(80,b' '))
        f.write(struct.pack('<I',len(faces)))
        for norm,face in zip(normals,faces):
            f.write(TRI.pack(*norm,*face.ravel(),0))
    runs = [[int(s//3),int(e//3),paints[int(i)]] for s,e,i in
            zip(mesh.run_index,mesh.run_index[1:],mesh.run_original_id) if e>s]
    parts[name] = dict(file='parts/'+path.name, dimensions_mm=[round(v,4) for v in dims],
                       group=group, quantity=0, materials=runs)
    solids[name] = m
    print(name,parts[name]['dimensions_mm'])


def place(name,x,y,z,angles=(0,0,0)):
    parts[name]['quantity']+=1
    poses.append(dict(id=f"{name} {parts[name]['quantity']:02}",part=name,
                      position_mm=[x,y,z],rotation_deg=list(angles)))


def layout():
    wood = json.loads((ROOT/'models/wood.json').read_text())['solids']
    # The inherited flat-deck audit reads "hull" for the support outline at Z=0.
    # Here it is the flight deck, stationed from the lower hull's bow.
    length = max(x for x,y in wood['hull'][0])
    width = 2*max(y for x,y in wood['deck'][0])
    hull = dict(length=length,beam=width,reference='Flight deck at Z=0, X measured from lower hull bow',
                stations=[[x/length,2*y/width] for x,y in wood['deck'][0] if y>0])
    mounts = []
    for row in poses:
        x,y,z = row['position_mm']
        if y < -90 or row['part'] not in ('tractor','gear','fuel_cart','rescue_truck'):
            continue
        ob = solids[row['part']].rotate(row['rotation_deg']).translate((x,y,z))
        a,b,c,d,e,f = ob.bounding_box()
        assert abs(c)<.00001
        mounts.append(dict(id=row['id'],footprint_mm=[a,b,d,e]))
    data = dict(units='mm',scale_denominator=608*12/28,hull=hull,wood='models/wood.json',
                parts=parts,instances=poses,deck_mounts=mounts,palette=COLORS)
    (ROOT/'models/layout.json').write_text(json.dumps(data,indent=1)+'\n')
