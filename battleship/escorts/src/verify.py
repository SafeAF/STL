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
assert audit['all_stls_passed'] and len(parts)==len(audit['parts'])==10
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
assert sum(counts.values())==14
fit = load('validation/assembly.json')
assert set(fit)=={'test','dd','ss'} and all(r['passed'] for r in fit.values())
native = load('validation/native.json')
assert native['passed'] and native['sha256']==digest('models/escorts.blend')
assert all(r['support_extrusion_segments']==0 for name in ('00_joint_test','02_submarine')
           for r in load('validation/'+name+'.json')['parts'])
(root/'validation/plates.json').write_text(json.dumps(report,indent=2)+'\n')

# The muzzle collar can start a small separate contour mid-print. Check
# actual interface paths below each of the five collars if G-code is retained.
key = '01_destroyer'
path = root/f'validation/slices/{key}.gcode'
if path.exists():
    receipts = load('validation/'+key+'.json')
    assert digest(path)==next(p['gcode_sha256'] for p in receipts['parts'] if p['part']==key)
    bounds = load('validation/sections.json')['dd_mount']['new_islands'][0]
    x0 = min(v[0] for tri in triangles(parts['dd_mount']['file']) for v in tri)
    w,h,_ = plates[key]['dimensions_mm']
    targets = [(110-w/2+p['x']+sum(bounds['bounds'][::2])/2-x0,
                110-h/2+(p['y']+p['top'])/2) for p in plates[key]['pieces'] if p['name']=='dd_mount']
    import re
    covered = [0.0]*len(targets)
    x=y=z=0
    for line in path.open():
        if not line.startswith('G1 '):
            continue
        code,_,comment = line.partition(';')
        v = {a:float(b) for a,b in re.findall(r'([XYZ])([-\d.]+)',code)}
        a,b = v.get('X',x),v.get('Y',y)
        z = v.get('Z',z)
        if comment.strip()=='support material interface' and 0<bounds['z']-z<.7:
            for i,(cx,cy) in enumerate(targets):
                dx,dy = a-x,b-y
                t = min(1,max(0,((cx-x)*dx+(cy-y)*dy)/max(dx*dx+dy*dy,1e-12)))
                if math.hypot(cx-x-t*dx,cy-y-t*dy)<.4:
                    covered[i]=max(covered[i],z)
        x,y=a,b
    print('Interface heights beneath barrel tips',covered)
    assert all(covered)
    (root/'validation/mount_support.json').write_text(json.dumps(
        dict(xy_mm=targets,interface_z_mm=covered,layer_center_mm=bounds['z']),indent=2)+'\n')
