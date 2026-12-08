"""Slice every manifest part, inspect real extrusion bounds, retain compact receipts.

python3 battleship/src/slice_inventory.py
G-code is diagnostic, ignored by Git and must be reviewed for the actual printer.
"""
import subprocess,json,re,hashlib,math
from pathlib import Path
from collections import defaultdict
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/'models/layout.json').read_text())
out=ROOT/'validation/slices';out.mkdir(parents=True,exist_ok=True)
palette={'model':'#183d54','support':'#d18a2b','skirt':'#bbbbbb'}

def read_paths(path):
    xyz=[0.,0.,0.];e=0.;absolute=True;relative_e=False;layers=defaultdict(list);bad=0;bounds=[]
    for line in path.read_text().splitlines():
        code,_,comment=line.partition(';');fields=code.split()
        if not fields:continue
        op=fields[0]
        if op=='G90':absolute=True;continue
        if op=='G91':absolute=False;continue
        if op=='M82':relative_e=False;continue
        if op=='M83':relative_e=True;continue
        vals={m[0]:float(m[1:]) for m in fields[1:] if re.fullmatch(r'[XYZEF][-+\d.eE]+',m)}
        if op=='G92':
            if 'E' in vals:e=vals['E']
            for i,k in enumerate('XYZ'):
                if k in vals:xyz[i]=vals[k]
            continue
        if op not in ['G0','G1']:continue
        nxt=[vals.get(k,xyz[i]) if absolute else xyz[i]+vals.get(k,0) for i,k in enumerate('XYZ')]
        de=vals.get('E',0) if relative_e else vals.get('E',e)-e
        if 'E' in vals:e=e+vals['E'] if relative_e else vals['E']
        if de>0 and math.dist(nxt[:2],xyz[:2])>.001:
            kind='support' if 'support' in comment else 'skirt' if 'skirt' in comment or 'brim' in comment else 'model'
            layers[round(nxt[2],4)].append((*xyz[:2],*nxt[:2],kind))
            for pt in [xyz,nxt]:
                bad+=int(not(all(math.isfinite(v) for v in pt) and 0<=pt[0]<=220 and 0<=pt[1]<=220 and 0<=pt[2]<=250))
                bounds.append(pt[:])
        xyz=nxt
    assert bounds
    return layers,bad,[[min(v[i] for v in bounds),max(v[i] for v in bounds)] for i in range(3)]

def draw_preview(name,layers,pdims):
    zs=sorted(z for z,r in layers.items() if any(p[4]=='model' for p in r))
    board=Image.new('RGB',(1000,400),'white');d=ImageDraw.Draw(board)
    span=max(pdims[:2])+16
    for idx,target in enumerate([.2,pdims[2]*.5,max(.2,pdims[2]-.4)]):
        z=min(zs,key=lambda x:abs(x-target));rows=list(layers[z])
        near=min(layers,key=lambda x:abs(x-(z-.2)))
        rows += [r for r in layers[near] if r[4]=='support']
        d.text((idx*333+15,12),f'{name}  Z={z:.2f} mm',fill='black')
        for x0,y0,x1,y1,kind in rows:
            if kind=='skirt':continue
            scale=290/span
            coords=(idx*333+166+(x0-110)*scale,205-(y0-110)*scale,idx*333+166+(x1-110)*scale,205-(y1-110)*scale)
            d.line(coords,fill=palette[kind],width=2)
        d.text((idx*333+12,373),'Blue: part; orange: nearby support',fill='black')
    board.save(out/(name+'_paths.png'))

rows=[]
prior_path=ROOT/'validation/slicer_report.json'
profile_hash=hashlib.sha256((ROOT/'validation/ender3v2.ini').read_bytes()).hexdigest()
prior=json.loads(prior_path.read_text()) if prior_path.exists() else {}
cached={r['part']:r for r in prior.get('parts',[])} if prior.get('profile_sha256')==profile_hash else {}
for name,p in manifest['parts'].items():
    path=ROOT/p['file'];gcode=out/(name+'.gcode')
    stl_hash=hashlib.sha256(path.read_bytes()).hexdigest()
    old=cached.get(name,{})
    if old.get('passed') and old.get('stl_sha256')==stl_hash and gcode.exists() and old.get('gcode_sha256')==hashlib.sha256(gcode.read_bytes()).hexdigest():
        row={**old,'reused_matching_stl_and_profile_receipt':True};rows.append(row)
        print(name,'PASS (retained identical STL/profile/G-code receipt)',flush=True);continue
    command=['slic3r','--no-gui','--load',str(ROOT/'validation/ender3v2.ini'),'--print-center','110,110','--output',str(gcode),str(path)]
    proc=subprocess.run(command,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (out/(name+'.log')).write_text(proc.stdout)
    row=dict(part=name,command=command,returncode=proc.returncode,stl_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    if proc.returncode==0 and gcode.exists():
        layers,bad,bounds=read_paths(gcode)
        row.update(extrusion_layers=len(layers),extrusion_bounds_mm=bounds,out_of_envelope_segments=bad,
                   model_extrusion_segments=sum(r[4]=='model' for rs in layers.values() for r in rs),
                   support_extrusion_segments=sum(r[4]=='support' for rs in layers.values() for r in rs),
                   gcode_sha256=hashlib.sha256(gcode.read_bytes()).hexdigest(),gcode_bytes=gcode.stat().st_size)
        draw_preview(name,layers,p['dimensions_mm'])
        row['passed']=bad==0 and row['model_extrusion_segments']>0
    else:row['passed']=False
    rows.append(row);print(name,'PASS' if row['passed'] else 'FAIL',flush=True)
report=dict(slicer=subprocess.check_output(['slic3r','--version'],text=True).strip(),
    profile='validation/ender3v2.ini',profile_sha256=profile_hash,
    method='All successor STL types sliced individually at 0.16 mm; positive XY extrusion paths checked against 220 x 220 x 250 mm envelope. This is not a support-success, feature-retention or physical-print certification.',
    parts=rows,all_passed=all(r['passed'] for r in rows))
(ROOT/'validation/slicer_report.json').write_text(json.dumps(report,indent=2)+'\n')
if not report['all_passed']:raise RuntimeError('Inventory slicing failed')
