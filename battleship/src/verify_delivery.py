"""Verify final artifacts, matching receipts and preserved baseline files."""
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
load=lambda p:json.loads((ROOT/p).read_text())
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
M=load('models/layout.json');stl=load('validation/stl_integrity.json');slicer=load('validation/slicer_report.json')
assembly=load('validation/assembly_interference.json');pdf=load('validation/template_scale.json')
assert stl['all_stls_passed'] and stl['all_deck_footprints_inside_reference'] and assembly['passed'] and slicer['all_passed']
assert assembly['native_blend_sha256']==digest(ROOT/'models/battleship.blend')
assert len(stl['parts'])==len(M['parts'])==len(slicer['parts'])
assert set(M['parts'])=={r['part'] for r in stl['parts']}=={r['part'] for r in slicer['parts']}
for receipt in [stl,slicer]:
    for p in receipt['parts']:assert digest(ROOT/M['parts'][p['part']]['file'])==p.get('sha256',p.get('stl_sha256'))
assert all(r['passed'] for r in pdf)
for path,sha in load('validation/baseline_scene.json')['preserved_files'].items():assert digest(ROOT/path)==sha,path
assert not any('hull' in p['file'].lower() for p in M['parts'].values())
for name,p in M['parts'].items():assert p['quantity']==sum(i['part']==name for i in M['instances'])
required=['README.md','DESIGN.md','BUILD.md','BOM.md','ROADMAP.md','models/battleship.blend',
          'templates/deck_placement_letter.pdf','templates/deck_placement_a4.pdf','templates/mounting_schedule.csv','templates/metal_cut_list.csv']
required += ['renders/final/'+n+'.png' for n in ['bow_three_quarter','stern_three_quarter','port_elevation','overhead','bridge_closeup','turrets_closeup','exploded','comparison_v01_v02']]
for n in required:assert (ROOT/n).stat().st_size>0,n
files=sorted({*required,*[p['file'] for p in M['parts'].values()],
              *[str(p.relative_to(ROOT)) for p in (ROOT/'src').glob('*.py')], 'src/parameters.json','models/layout.json',
              'src/requirements-pdf.txt','validation/REVIEW.md','validation/ender3v2.ini','validation/hull_photo_review.json',
              'validation/stl_integrity.json','validation/slicer_report.json','validation/assembly_interference.json','validation/template_scale.json'})
(ROOT/'validation/SHA256SUMS').write_text(''.join(f'{digest(ROOT/n)}  {n}\n' for n in files))
result=dict(passed=True,part_types=len(M['parts']),assembly_instances=len(M['instances']),
    additional_test_coupons=1,wooden_hull_in_print_inventory=False,preserved_original_hashes_match=True,
    stl_hashes_match_receipts=True,slicer_hashes_match_receipts=True,
    physical_print_success='unperformed',physical_hull_fit='unmeasured',full_turret_rotation='unqualified')
(ROOT/'validation/delivery.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
