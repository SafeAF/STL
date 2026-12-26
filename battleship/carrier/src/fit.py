"""Reconstruct every installed component directly from STL and check static contacts."""
from itertools import combinations
import json
import struct
import numpy as np
from manifold3d import Mesh, Manifold as M
from solids import ROOT, prism, disc


def read(path):
    points,faces = {},[]
    for t in struct.iter_unpack('<12fH',path.read_bytes()[84:]):
        faces.append([points.setdefault(t[i:i+3],len(points)) for i in (3,6,9)])
    m = M(Mesh(np.array(list(points),np.float32),np.array(faces,np.uint32)))
    assert m.volume()>0 and len(m.decompose())==1,(path,m.status())
    return m


def test(objects,filename):
    close,errors = [],[]
    bounds = {k:v.bounding_box() for k,v in objects.items()}
    for a,b in combinations(objects,2):
        u,v = bounds[a],bounds[b]
        overlap = [min(u[i+3],v[i+3])-max(u[i],v[i]) for i in range(3)]
        if min(overlap)<-.002:
            continue
        ma,mb = objects[a],objects[b]
        if min(overlap)>0:
            volume = (ma^mb).volume()
            if volume>.003:
                errors.append([a,b,volume])
        if ma.min_gap(mb,.05)<.002:
            close.append([a,b])
    floating = set(objects)-{obj for pair in close for obj in pair}
    groups = []
    left = set(objects)
    while left:
        group = {left.pop()}
        while True:
            linked = {item for pair in close if group.intersection(pair) for item in pair}
            if linked<=group:
                break
            group |= linked
        groups.append(sorted(group))
        left -= group
    groups.sort()
    report = dict(method='Reimported STLs. Gaps below 0.002 mm count as contact, intersections above 0.003 mm3 fail.',
                  contacts=close,components=groups,interference=errors,floating=sorted(floating))
    print(filename,errors,'isolated',floating,'component sizes',list(map(len,groups)))
    (ROOT/'validation'/filename).write_text(json.dumps(report,indent=1)+'\n')
    assert not errors and not floating
    return groups


kit = json.loads((ROOT/'models/layout.json').read_text())
blanks = json.loads((ROOT/'models/wood.json').read_text())['solids']
world = {k:prism(pts,z,h,'wood') for k,(pts,z,h) in blanks.items()}
meshes = {name:read(ROOT/p['file']) for name,p in kit['parts'].items()}
for row in kit['instances']:
    world[row['id']] = meshes[row['part']].rotate(row['rotation_deg']).translate(row['position_mm'])
# Two loose aircraft displayed off the ship. Gear and saddle touch this inspection table.
world['table'] = prism([(200,-200),(420,-200),(420,-95),(200,-95)],-1,1,'wood')
assert len(test(world,'assembly.json'))==2

# Survey the alternative scout in place of the large plane. Rotate to point aft.
ref = ROOT.parent/'flight_deck'
testset = {'track':read(ref/'parts/launch_track.stl').rotate((180,0,0)).translate((575,0,38.7))}
for name,m in world.items():
    x,y,_,u,v,_ = m.bounding_box()
    if x>310 and v<-90:
        testset[name] = m.translate((-365,144,0)).rotate((0,0,180)).translate((575,0,38.7))
base = json.loads((ROOT.parent/'models/layout.json').read_text())
for r in base['fabrication']:
    if r['id'].startswith('Aft mast rigging'):
        a,b = np.array(r['start_mm']),np.array(r['end_mm'])
        length = np.linalg.norm(b-a)
        direction = (b-a)/length
        side = np.cross(direction,[0,0,1])
        side /= np.linalg.norm(side)
        up = np.cross(direction,side)
        testset[r['id']] = disc(0,0,0,r['diameter_mm'],length).transform(np.column_stack([side,up,direction,a]))
stays = {k:v for k,v in testset.items() if k.startswith('Aft mast')}
scout = {k:v for k,v in testset.items() if k not in stays}
assert len(scout)==7 and len(stays)==2
assert len(test(scout,'spotter.json'))==1
gaps = {k:min(v.min_gap(m,10) for m in scout.values()) for k,v in stays.items()}
print('Stay clearances',gaps)
assert min(gaps.values())>.25
(ROOT/'validation/stays.json').write_text(json.dumps(gaps,indent=1)+'\n')
