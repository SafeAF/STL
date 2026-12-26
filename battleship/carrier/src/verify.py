"""Audit each plate as saved, independently of the packer and Blender."""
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


def inspect_plate(p):
    faces = list(triangles(p['file']))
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
        match = [b for b in p['pieces'] if abs(low[0]-b['x'])<.001 and abs(low[1]-b['y'])<.001]
        assert len(match)==1
        name = match[0]['name']
        used[name] += 1
        src = list(triangles(parts[name]['file']))
        assert len(src)==len(chunk)
        delta = [u-v for u,v in zip(chunk[0][0],src[0][0])]
        assert abs(delta[2])<1e-6
        assert max(abs(u-v-d) for t,s in zip(chunk,src) for p,q in zip(t,s)
                   for u,v,d in zip(p,q,delta))<.00003
    assert used==Counter(b['name'] for b in p['pieces'])
    return dict(sha256=digest(p['file']),triangles=len(faces),contents=used,
                pieces=sum(used.values()))


kit = load('models/layout.json')
parts = kit['parts']
assert {p.stem for p in (root/'parts').glob('*.stl')}==set(parts)
audit = load('validation/stl_integrity.json')
assert audit['all_stls_passed'] and len(parts)==len(audit['parts'])==24
for r in audit['parts']:
    assert r['passed'] and digest(parts[r['part']]['file'])==r['sha256']
plates = load('models/plates.json')
assert {p.stem for p in (root/'plates').glob('*.stl')}==set(plates)
report,counts = {},Counter()
for key,p in plates.items():
    sliced = load('validation/'+key+'.json')
    assert sliced['all_passed'] and digest(sliced['profile'])==sliced['profile_sha256']
    assert {r['part'] for r in sliced['parts']}=={key}|{b['name'] for b in p['pieces']}
    assert len(sliced['piece_checks'])==len(p['pieces'])
    for r in sliced['parts']:
        assert r['passed'] and digest(r['command'][-1])==r['stl_sha256']
    report[key] = inspect_plate(p)
    counts.update(report[key]['contents'])
    print(key,report[key]['pieces'],'pieces verified')
assert counts==Counter(o['part'] for o in kit['instances'])=={k:p['quantity'] for k,p in parts.items()}
assert sum(counts.values())==73
for k in ('assembly','spotter'):
    fit = load('validation/'+k+'.json')
    assert not fit['floating'] and not fit['interference']
assert min(load('validation/stays.json').values())>.25
assert digest('../flight_deck/complete_set.stl')=='88a27f8b7e39adad5f40e6e86015045a3b6d78a0159a06605736104740bf64b3'
(root/'validation/plates.json').write_text(json.dumps(report,indent=2)+chr(10))
