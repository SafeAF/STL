"""Generate inventory and stock accounting from actual assembled instances."""
import json,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
M=json.loads((ROOT/'models/layout.json').read_text())
lines=['# Chooch v0.2 bill of materials','',
       'All dimensions are millimeters. Inventory is generated from `models/layout.json`. Quantities describe the rendered assembly; print one additional clearance coupon. Optional metal pivot pins replace the three printed pivot pins. The existing wooden hull is reference-only and excluded from the print list. Legacy root-level `parts/*.stl` belong to v0.1 and must not be mixed into this inventory.','',
       '| Successor STL | Installed qty | Print bounds X x Y x Z (mm) | Orientation | Support/assembly note |',
       '|---|---:|---|---|---|']
for n,p in M['parts'].items():
    dims=' x '.join(f'{d:g}' for d in p['dimensions_mm'])
    q='1 test / 0 installed' if p['test_piece'] else str(p['quantity'])
    lines.append(f'| [{n}]({p["file"]}) | {q} | {dims} | {p["orientation"]} | {p["notes"]} |')
lines+=['','## Nonprinted stock','',
        'Cut lengths below are net modeled lengths, without kerf, trial bends or soldering allowance. Buy at least 25% extra rod/wire and make a jig. Individual endpoints and lengths are in [metal_cut_list.csv](templates/metal_cut_list.csv). Coordinates are assembled positions, not bend-flat development.','',
        '| Stock | Net quantity/length | Suggested purchase |','|---|---:|---|',
        '| Existing wooden hull | 1, 711.2 x 120.65 x 38.1 | Already fabricated; measure before drilling |',
        '| Steel or brass turret pivot, diameter 4 | 3 x 12 | Optional substitute for printed pins |',
        '| Locating dowels/rod, diameter 2 | 16 x about 6 | Optional; 3 mm into wood plus 3 mm part engagement; dry fit first |']
totals=collections.defaultdict(lambda:[0,0])
for p in M['fabrication']:
    if 'diameter_mm' in p:
        key=(p['stock'],p['diameter_mm']);totals[key][0]+=1;totals[key][1]+=p['length_mm']
for (stock,d),(q,length) in sorted(totals.items()):lines.append(f'| {stock}, diameter {d:g} | {q} pieces, {length:.1f} mm net | >= {length*1.25:.0f} mm plus working allowance |')
lines += ['| Miniature anchor chain | 2 x 26 mm, 1.5-2 mm link pitch | 100 mm length gives handling allowance |',
          '| Optional thin brass sheet | 0.3-0.5 mm, about 30 x 40 | Alternate radar frame, described in BUILD |',
          '| Adhesive | Small quantities | Epoxy for wood-to-plastic; CA for test-fitted small fittings |',
          '| PLA/PLA+ | Slice mass depends on support/infill and material | Three walls, 0.16 mm layers, 18% infill starting point |',
          '| Finishing | Primer, naval gray, gunmetal, matte black, wood clear finish | Mask all moving/mating surfaces |',
          '| Solder/flux | Small quantity | Assemble brass off the model in a jig; clean before painting |','',
          'No hardware is powered. All barrels and small gun representations are solid, decorative and nonfunctional.','']
(ROOT/'BOM.md').write_text('\n'.join(lines))
print(len(M['parts']),'part types;',len(M['instances']),'printed assembly instances plus one test coupon')
