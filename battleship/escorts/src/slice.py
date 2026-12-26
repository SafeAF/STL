"""Slice the individual models and full plates through the existing inspection profile."""
from tempfile import TemporaryDirectory
from pathlib import Path
import re
import json
import sys
import subprocess

root = Path(__file__).resolve().parents[1]
parts = json.loads((root/'models/layout.json').read_text())['parts']
plates = json.loads((root/'models/plates.json').read_text())
if not sys.argv[1:]:
    for key in plates:
        subprocess.run([sys.executable, __file__,key],check=True)
    sys.exit()
keys = [sys.argv[1]]
profile = '../validation/ender3v2.ini'
if keys[0] == '02_submarine':
    config = (root/profile).read_text().replace('support_material = 1','support_material = 0')
    profile = 'validation/submarine.ini'
    (root/profile).write_text(config)
names = {b['name'] for k in keys for b in plates[k]['pieces']}
with TemporaryDirectory() as tmp:
    work = Path(tmp)
    (work/'models').mkdir()
    files = {k:plates[k] for k in keys}
    files.update({k:v for k,v in parts.items() if k in names})
    (work/'models/layout.json').write_text(json.dumps(dict(parts=files)))
    for folder in ('parts','plates'):
        (work/folder).symlink_to(root/folder)
    output = work/'validation'
    output.mkdir()
    (output/'ender3v2.ini').symlink_to(root/profile)
    (root/'validation/slices').mkdir(exist_ok=True)
    (output/'slices').symlink_to(root/'validation/slices')
    slicer = root.parent/'src/slice_inventory.py'
    ns = {'__file__':str(work/'src/slice_inventory.py')}
    exec(compile(slicer.read_text(),str(slicer),'exec'),ns)
    receipts = {}
    for row in ns['report']['parts']:
        name = row['part']
        log = (output/'slices'/(name+'.log')).read_text()
        assert not re.search(r'warn|repair|error',log,re.I),log
        row['filament_mm'] = float(re.search(r'Filament required: ([.0-9]+)mm',log)[1])
        row['command'] = [v.replace(str(work),'.').replace('./validation/ender3v2.ini',profile) for v in row['command']]
        receipts[name] = row
    for name in keys:
        p = plates[name]
        layers,bad,bounds = ns['read_paths'](output/'slices'/(name+'.gcode'))
        w,h,_ = p['dimensions_mm']
        rows = []
        for b in p['pieces']:
            def inside(seg):
                x,y = seg[0]-110+w/2,seg[1]-110+h/2
                return b['x']-.1<=x<=b['right']+.1 and b['y']-.1<=y<=b['top']+.1
            zs = sorted(z for z,rs in layers.items() if any(r[4]=='model' and inside(r) for r in rs))
            assert zs[0]==.2 and abs(zs[-1]-b['z'])<.24, (b,zs)
            rows.append(dict(name=b['name'],model_layers=len(zs),last_model_z=zs[-1]))
        report = {**ns['report'],'parts':[receipts[k] for k in sorted({name}|{b['name'] for b in p['pieces']})],
                  'profile':profile,'piece_checks':rows}
        (root/'validation'/(name+'.json')).write_text(json.dumps(report,indent=2)+'\n')
        print(name,receipts[name]['filament_mm'])
