"""Translation-only STL packing with exact assembly counts."""
import struct
import json
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parents[1]
data = json.loads((root/'models/layout.json').read_text())
plans = {
    '01_air_wing': [('fighter',0,0),('fighter',50,0),('avenger',100,0),
                    ('avenger',0,74),('folded',58,74),('folded',108,74),
                    ('folded',58,112),('folded',108,112),
                    ('tractor',0,151),('fuel_cart',32,151),('rescue_truck',73,151),
                    ('tractor',114,151)],
    '02_aviation_extras': [('twin',0,0),('spotter',74,0),('main_float',74,54),
                           ('tip_float',74,69),('tip_float',96,69),('saddle',127,0)]
                           + [('gear',33*(j%5),90+30*(j//5)) for j in range(9)]
}
plans["02_aviation_extras"] += [("propeller",x,y) for x in (125,148,171) for y in (25,49)] + [("propeller",x,148) for x in (0,23,46,69,92)]
plans["03_island"] = [("island_shelf",0,0),("island",101,0),("stack_shelf",0,45),
                       ("bridge",114,45),("flight_control",115,75),("mast",171,46),("radar",157,75)] + \
                      [("uptake",x,102) for x in (0,26,52,78)] + \
                      [("gallery",x,y) for x,y in [(0,129),(57,129),(114,129),(0,166)]] + \
                      [("lamp_tub",x,y) for x,y in [(105,103),(130,103),(155,103),(180,103),
                                                   (60,166),(85,166),(110,166),(135,166)]]
plans["04_hangar"] = [("shutters",x,y) for x in (0,67,134) for y in (0,30,60,90)]
tri = struct.Struct('<12fH')
plates = {}
for key,items in plans.items():
    boxes,faces = [],[]
    for name,x,y in items:
        raw = (root/data['parts'][name]['file']).read_bytes()
        source = list(tri.iter_unpack(raw[84:]))
        coords = [r[k:k+3] for r in source for k in (3,6,9)]
        x0,y0,z0 = map(min,zip(*coords))
        x1,y1,z1 = map(max,zip(*coords))
        assert abs(z0)<.0001
        right,top = x+x1-x0,y+y1-y0
        for b in boxes:
            assert max(b['x']-right,x-b['right'],b['y']-top,y-b['top'])>=9, (name,b)
        boxes.append(dict(name=name,x=x,y=y,right=right,top=top,z=z1))
        for row in source:
            converted = list(row)
            for k in (3,6,9):
                converted[k] += x-x0
                converted[k+1] += y-y0
            faces.append(tri.pack(*converted))
    dims = [round(max(b[k] for b in boxes),4) for k in ('right','top','z')]
    assert max(dims)<202
    path = 'plates/'+key+'.stl'
    (root/path).write_bytes(('Chooch air group | mm | '+key).encode().ljust(80,b' ')+
                            struct.pack('<I',len(faces))+b''.join(faces))
    plates[key] = dict(file=path,dimensions_mm=dims,pieces=boxes)
    print(key,len(boxes),dims)
assert Counter(n for p in plans.values() for n,x,y in p)=={n:r['quantity'] for n,r in data['parts'].items()}
(root/'models/plates.json').write_text(json.dumps(plates,indent=2)+'\n')
