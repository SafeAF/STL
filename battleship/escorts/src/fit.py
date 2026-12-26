"""Test scale, static fit and connections of the assembled, reimported STL parts."""
from pathlib import Path
from itertools import combinations
import json
import struct
import numpy as np
from manifold3d import Manifold, Mesh

root = Path(__file__).resolve().parents[1]
kit = json.loads((root/'models/layout.json').read_text())


def read(path):
    pts, faces = {}, []
    for t in struct.iter_unpack('<12fH',path.read_bytes()[84:]):
        faces.append([pts.setdefault(t[i:i+3],len(pts)) for i in (3,6,9)])
    m = Manifold(Mesh(np.array(list(pts),np.float32),np.array(faces,np.uint32)))
    assert m.volume()>0 and len(m.decompose())==1,(path,m.status())
    return m


def check(group, size):
    obs = {}
    for row in kit['instances']:
        part = kit['parts'][row['part']]
        if part['group']==group:
            m = read(root/part['file'])
            obs[row['id']] = m.rotate(row['rotation_deg']).translate(row['position_mm'])
    bounds = np.array([m.bounding_box() for m in obs.values()])
    dims = bounds[:,3:].max(axis=0)-bounds[:,:3].min(axis=0)
    contacts, errors = [], []
    for a,b in combinations(obs,2):
        if obs[a].min_gap(obs[b],.1) < .002:
            vol = (obs[a]^obs[b]).volume()
            contacts.append([a,b,round(vol,6)])
            if vol>.003:
                errors.append([a,b,vol])
    linked = {next(iter(obs))}
    for _ in obs:
        for a,b,v in contacts:
            if a in linked or b in linked:
                linked.update((a,b))
    missing = sorted(set(obs)-linked)
    passed = not missing and not errors and np.allclose(dims[:2],size,rtol=0,atol=.002)
    print(group,dims,errors,missing,passed)
    return dict(assembled_mm=dims.round(5).tolist(),contacts_mm3=contacts,interference=errors,
                disconnected=missing,passed=bool(passed))


results = {k:check(k,np.array(ft)*711.2/608) for k,ft in
           [('dd',[376.25,39+8/12]),('ss',[311.75,27.25])]}
results['test'] = check('test',[28,20])
(root/'validation/assembly.json').write_text(json.dumps(results,indent=2)+'\n')
assert all(r['passed'] for r in results.values())

# Look for new disconnected regions appearing above the first layer.
# This tests the geometry at layer centers, independent of width and bridging.
samples = {}
for name,part in kit['parts'].items():
    m = read(root/part['file'])
    prev = m.slice(.1)
    islands = []
    planes = np.arange(.28,m.bounding_box()[5],.16)
    for z in planes:
        curr = m.slice(z)
        for region in curr.decompose():
            if (region^prev).area()<.0001:
                islands.append(dict(z=round(float(z),3),bounds=[round(v,4) for v in region.bounds()]))
        prev = curr
    samples[name] = dict(layer_centers=len(planes)+1,new_islands=islands)
(root/'validation/sections.json').write_text(json.dumps(samples,indent=2)+'\n')
assert {name for name,r in samples.items() if r['new_islands']} <= {'dd_mount'}
