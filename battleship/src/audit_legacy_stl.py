"""Independent text-STL topology check of the preserved v0.1 inventory."""
from pathlib import Path
from collections import Counter
import json, math
root=Path(__file__).resolve().parents[1]
rows=[]
for path in sorted((root/'parts').glob('*.stl')):
    verts=[]
    for line in path.read_text().splitlines():
        if line.strip().startswith('vertex '):
            verts.append(tuple(map(float,line.split()[1:])))
    edges=Counter(); directed=Counter(); volume=0; degenerate=0
    for i in range(0,len(verts),3):
        a,b,c=verts[i:i+3]
        sub=lambda a,b:tuple(x-y for x,y in zip(a,b))
        cross=lambda a,b:(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
        dot=lambda a,b:sum(x*y for x,y in zip(a,b))
        degenerate+=math.sqrt(dot(cross(sub(b,a),sub(c,a)),cross(sub(b,a),sub(c,a))))<1e-8
        volume+=dot(a,cross(b,c))/6
        for p,q in [(a,b),(b,c),(c,a)]:
            edges[tuple(sorted((p,q)))]+=1;directed[(p,q)]+=1
    dims=[max(v[i] for v in verts)-min(v[i] for v in verts) for i in range(3)]
    bad=sum(n!=2 for n in edges.values())
    winding=sum(n!=directed[(q,p)] for (p,q),n in directed.items())
    rows.append(dict(file=str(path.relative_to(root)),triangles=len(verts)//3,
        dimensions_mm=dims,volume_mm3=volume,nonmanifold_edges=bad,
        inconsistent_directed_edges=winding,degenerate_faces=degenerate,
        passed=not(bad or winding or degenerate) and volume>0))
(root/'validation'/'baseline_stl.json').write_text(json.dumps(rows,indent=2)+'\n')
assert len(rows)==16 and all(r['passed'] for r in rows)
print('16 preserved legacy STLs passed oriented-edge / volume / bounds inspection')
