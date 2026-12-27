"""Run the shared fleet slicer and check model extrusion per aircraft."""
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
fleet = root.parent/'battleship'
kit = json.loads((root/'models/layout.json').read_text())
files = dict(kit['parts'],four_planes=kit['plate'])
with TemporaryDirectory() as tmp:
    work = Path(tmp)
    (work/'models').mkdir()
    (work/'models/layout.json').write_text(json.dumps(dict(parts=files)))
    for name in ['parts','four_planes.stl']:
        (work/name).symlink_to(root/name)
    validation = work/'validation'
    validation.mkdir()
    (validation/'ender3v2.ini').symlink_to(fleet/'validation/ender3v2.ini')
    output = root/'validation/slices'
    output.mkdir(exist_ok=True)
    (validation/'slices').symlink_to(output)
    source = fleet/'src/slice_inventory.py'
    ns = {'__file__':str(work/'src/slice_inventory.py')}
    exec(compile(source.read_text(),str(source),'exec'),ns)
    report = ns['report']
    report['profile'] = '../battleship/validation/ender3v2.ini'
    for row in report['parts']:
        name = row['part']
        log = (output/(name+'.log')).read_text()
        assert not re.search(r'warn|repair|error',log,re.I),log
        row['filament_mm'] = float(re.search(r'Filament required: ([.0-9]+)mm',log)[1])
        row['command'] = [v.replace(str(work),'.').replace('./validation/ender', '../battleship/validation/ender') for v in row['command']]
        layers,_,_ = ns['read_paths'](output/(name+'.gcode'))
        multiple = name=='four_planes'
        entries = kit['parts'] if multiple else {name:files[name]}
        bounds = {}
        for key,part in entries.items():
            l,w,h = part['dimensions_mm']
            x,y,_ = part['offset_mm'] if multiple else [0,0,0]
            bounds[key] = (x,x+l,y-w/2,y+w/2)
        cx = (min(b[0] for b in bounds.values())+max(b[1] for b in bounds.values()))/2
        cy = (min(b[2] for b in bounds.values())+max(b[3] for b in bounds.values()))/2
        row['model_layers'] = {}
        for key,(left,right,bottom,top) in bounds.items():
            levels = sorted(z for z,segments in layers.items() if any(kind=='model' and
                           left-.1<=x-110+cx<=right+.1 and bottom-.1<=y-110+cy<=top+.1
                           for x,y,_,_,kind in segments))
            print(name,key,row['filament_mm'],levels[0],levels[-1],flush=True)
            assert levels[0]==.2 and abs(levels[-1]-entries[key]['dimensions_mm'][2])<.25
            assert all(b-a<.161 for a,b in zip(levels,levels[1:]))
            row['model_layers'][key] = dict(count=len(levels),first=levels[0],last=levels[-1])
    (root/'validation/slicer_report.json').write_text(json.dumps(report,indent=2)+'\n')
