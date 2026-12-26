"""Pack the exact quantities by translation, then slice each type and the plate."""
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import struct
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / 'models/layout.json').read_text())
plan = [
    ('scout',0,0), ('breakwater',60,6), ('recovery_jib',82,0), ('crane_base',151,0),
    ('launch_cabin',151,29), ('launch_track',82,56), ('propeller',162,59),
    ('pontoon',0,84), ('pontoon',0,100), ('launch_hull',0,116),
    ('rescue_float',58,84), ('rescue_float',94,84), ('rescue_float',58,109), ('rescue_float',94,109),
    ('spark_screen',130,84), ('spark_screen',130,121), ('hawse_lip',58,134), ('hawse_lip',80,134),
]
assert Counter(n for n,x,y in plan) == {n:p['quantity'] for n,p in manifest['parts'].items()}
tri = struct.Struct('<12fH')
faces, boxes = [], []
for name,x,y in plan:
    path = root / manifest['parts'][name]['file']
    source = list(tri.iter_unpack(path.read_bytes()[84:]))
    coords = [r[k:k+3] for r in source for k in (3,6,9)]
    x0,y0,z0 = map(min,zip(*coords))
    x1,y1,z1 = map(max,zip(*coords))
    assert abs(z0)<.0001
    right,top = x+x1-x0,y+y1-y0
    for b in boxes:
        assert max(b['x']-right,x-b['right'],b['y']-top,y-b['top'])>=9.9, (name,b)
    boxes.append(dict(name=name,x=x,y=y,right=right,top=top,z=z1))
    for row in source:
        converted = list(row)
        for k in (3,6,9):
            converted[k] += x-x0
            converted[k+1] += y-y0
        faces.append(tri.pack(*converted))

width,height,depth = [max(b[k] for b in boxes) for k in ('right','top','z')]
plate = root / 'complete_set.stl'
plate.write_bytes(b'Chooch aviation refit | mm | 18 separate pieces'.ljust(80,b' ') +
                  struct.pack('<I',len(faces))+b''.join(faces))
manifest['parts']['complete_set'] = dict(file=plate.name, dimensions_mm=[width,height,depth])
# Reuse v0.2's slicer and G-code reader without writing any base-kit paths.
with TemporaryDirectory() as temp:
    work = Path(temp)
    (work/'models').mkdir()
    (work/'models/layout.json').write_text(json.dumps(manifest))
    (work/'parts').symlink_to(root/'parts')
    (work/plate.name).symlink_to(plate)
    output = work/'validation'
    output.mkdir()
    (output/'ender3v2.ini').symlink_to(root.parent/'validation/ender3v2.ini')
    (root/'validation/slices').mkdir(exist_ok=True)
    (output/'slices').symlink_to(root/'validation/slices')
    slicer = root.parent/'src/slice_inventory.py'
    ns = {'__file__':str(work/'src/slice_inventory.py')}
    exec(compile(slicer.read_text(),str(slicer),'exec'),ns)
    report = ns['report']
    for row in report['parts']:
        logfile = output/'slices'/(row['part']+'.log')
        log = logfile.read_text()
        assert not re.search(r'warn|repair|error',log,re.I), log
        row['filament_mm'] = float(re.search(r'Filament required: ([.0-9]+)mm',log)[1])
        row['command'] = [v.replace(str(work),'.') for v in row['command']]
    report['profile'] = '../validation/ender3v2.ini'
    layers,bad,bounds = ns['read_paths'](output/'slices/complete_set.gcode')
    for b in boxes:
        def inside(r):
            x,y = r[0]-110+width/2,r[1]-110+height/2
            return b['x']-.1<=x<=b['right']+.1 and b['y']-.1<=y<=b['top']+.1
        zs = sorted(z for z,rs in layers.items() if any(r[4]=='model' and inside(r) for r in rs))
        assert zs[0]==.2 and abs(zs[-1]-b['z'])<.24, (b,zs)
        b['model_layers'] = len(zs)
        b['last_model_z'] = zs[-1]
    report['plate_mm'] = [width,height,depth]
    report['plate_footprints'] = boxes
    (root/'validation/slicer_report.json').write_text(json.dumps(report,indent=2)+'\n')
