"""Audit the combined plate as saved, independently of the packer and Blender."""
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import struct

root = Path(__file__).resolve().parents[1]
def load(path):
    return json.loads((root/path).read_text())


def digest(path):
    return hashlib.sha256((root/path).read_bytes()).hexdigest()


def triangles(path):
    raw = (root/path).read_bytes()
    count, = struct.unpack_from('<I',raw,80)
    assert 84+50*count == len(raw)
    for r in struct.iter_unpack('<12fH',raw[84:]):
        yield r[3:6], r[6:9], r[9:12]


parts = load('models/layout.json')['parts']
audit = load('validation/stl_integrity.json')
assembly = load('validation/assembly.json')
sliced = load('validation/slicer_report.json')
assert audit['all_stls_passed'] and audit['all_deck_footprints_inside_reference']
assert assembly['passed'] and assembly['refit_sha256']==digest('models/refit.blend')
assert sliced['all_passed'] and digest(sliced['profile']) == sliced['profile_sha256']
assert len(parts)==12 and sum(p['quantity'] for p in parts.values())==18
assert set(parts)=={r['part'] for r in audit['parts']}
assert set(parts)|{'complete_set'}=={r['part'] for r in sliced['parts']}
for r in audit['parts']+sliced['parts']:
    path = 'complete_set.stl' if r['part']=='complete_set' else parts[r['part']]['file']
    assert r['passed'] and digest(path)==r.get('sha256',r.get('stl_sha256'))

faces = list(triangles('complete_set.stl'))
edges = Counter()
links = defaultdict(set)
for i,(a,b,c) in enumerate(faces):
    ab,ac = [[p-q for p,q in zip(v,a)] for v in (b,c)]
    area = .5*math.hypot(*(ab[k]*ac[k-2]-ac[k]*ab[k-2] for k in range(3)))
    assert area>1e-8
    for v,w in [(a,b),(b,c),(c,a)]:
        edges[v,w]+=1
        links[v].add(i)
assert all(count==1 and edges[w,v]==1 for (v,w),count in edges.items())
used = Counter()
left = set(range(len(faces)))
while left:
    ids = set()
    stack = [left.pop()]
    while stack:
        i = stack.pop()
        ids.add(i)
        for v in faces[i]:
            other = links[v] & left
            stack.extend(other)
            left.difference_update(other)
    chunk = [faces[i] for i in sorted(ids)]
    low = list(map(min,zip(*(v for t in chunk for v in t))))
    assert abs(low[2])<.0001
    match = [b for b in sliced['plate_footprints'] if abs(low[0]-b['x'])<.001 and abs(low[1]-b['y'])<.001]
    assert len(match)==1
    name = match[0]['name']
    used[name] += 1
    src = list(triangles(parts[name]['file']))
    assert len(src)==len(chunk)
    delta = [u-v for u,v in zip(chunk[0][0],src[0][0])]
    assert abs(delta[2])<1e-6
    assert max(abs(u-v-d) for t,s in zip(chunk,src) for p,q in zip(t,s)
               for u,v,d in zip(p,q,delta))<.00003
assert used=={k:p['quantity'] for k,p in parts.items()}
report = dict(plate_sha256=digest('complete_set.stl'), triangles=len(faces), connected_pieces=sum(used.values()),
              contents=used, closed_consistent_edges=True, matches_individual_stls_within_mm=.00003,
              receipts_match=True)
(root/'validation/plate.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
