"""Full-size Letter/A4 deck templates, with numeric PDF scale verification.

Requires reportlab and pypdf in a regular Python environment, not Blender.
"""
from pathlib import Path
import json,math,csv
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import landscape,letter,A4
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
M=json.loads((ROOT/'models/layout.json').read_text())
OUT=ROOT/'templates';OUT.mkdir(exist_ok=True)

def line(c,x0,y0,x1,y1):c.line(x0*mm,y0*mm,x1*mm,y1*mm)
def text(c,x,y,t,size=7):c.setFont('Helvetica',size);c.drawString(x*mm,y*mm,t)
def poly(c,points):
    p=c.beginPath();p.moveTo(points[0][0]*mm,points[0][1]*mm)
    for x,y in points[1:]:p.lineTo(x*mm,y*mm)
    p.close();c.drawPath(p)

reports=[]
for label,pagesize in [('letter',landscape(letter)),('a4',landscape(A4))]:
    path=OUT/f'deck_placement_{label}.pdf';c=canvas.Canvas(str(path),pagesize=pagesize,invariant=True)
    c.setTitle('Chooch v0.2 - full-size deck placement')
    W,H=[n/mm for n in pagesize];usable=W-30;step=usable-10;pages=math.ceil((711.2-10)/step)
    for idx in range(pages):
        origin=idx*step
        text(c,15,H-14,f'CHOOCH / DECK PLACEMENT 1:1 / {label.upper()} TILE {idx+1} OF {pages}',12)
        text(c,15,H-21,f'X = {origin:.1f} to {origin+usable:.1f} mm from bow | bow at X=0 | port = negative Y',8)
        text(c,15,H-27,'Print Actual size / 100%. Disable Fit/Shrink. Measure the 100 mm line before transferring any mark.',8)
        c.saveState();clip=c.beginPath();clip.rect(15*mm,35*mm,usable*mm,140*mm);c.clipPath(clip,stroke=0)
        def xy(x,y):return (15+x-origin,105+y)
        # Hull outline is the preserved photographic approximation, not measured wood.
        stations=M['hull']['stations'];length=M['hull']['length'];beam=M['hull']['beam']
        outline=[xy(x*length,w*beam/2) for x,w in stations]+[xy(x*length,-w*beam/2) for x,w in reversed(stations)]
        c.setLineWidth(.7);poly(c,outline)
        c.setDash(3,2);c.setLineWidth(.4);line(c,*xy(0,0),*xy(length,0));c.setDash()
        for x in range(0,712,25):
            line(c,*xy(x,-2),*xy(x,2));text(c,*xy(x+1,-5),str(x),5)
        for j,mount in enumerate(M['deck_mounts']):
            points=[xy(*pt) for pt in mount['base_perimeter_mm']]
            c.setStrokeColorRGB(.28,.34,.38);c.setLineWidth(.4);poly(c,points)
            text(c,*xy(mount['x']-2,mount['y']+1),f'M{j+1:02}',5)
            for hole in mount['drills_mm']:
                x,y=xy(hole['x'],hole['y']);c.setStrokeColorRGB(0,0,0)
                c.circle(x*mm,y*mm,hole['diameter']/2*mm,stroke=1,fill=0)
                line(c,x-2,y,x+2,y);line(c,x,y-2,x,y+2)
        c.restoreState();c.setStrokeColorRGB(0,0,0);c.setLineWidth(.4)
        c.rect(15*mm,35*mm,usable*mm,140*mm)
        # Crop/registration marks repeat at the same global station in adjoining tiles.
        for global_x in [origin,origin+10,origin+usable-10,origin+usable]:
            x=15+global_x-origin
            for y in [39,171]:
                line(c,x-1.2,y,x+1.2,y);line(c,x,y-1.2,x,y+1.2)
        text(c,15,29,'Overlap adjacent tiles by 10 mm; align frame registration marks and centerline. M IDs: mounting_schedule.csv.',7)
        text(c,15,24,'Gray: actual base perimeter. Crosshairs: optional 2 mm locating pins, 3 mm into wood. Glue-only fittings have no crosshair.',7)
        text(c,15,19,'Hull outline is approximate: measure YOUR deck. Rail shoes glue on; no edge drilling. All holes require a dry-fit check.',7)
        line(c,15,11,115,11);line(c,15,9,15,13);line(c,115,9,115,13)
        text(c,120,10,'100 mm calibration - must measure exactly',8)
        c.showPage()
    c.save()
    reader=PdfReader(str(path));assert len(reader.pages)==pages
    scales=[]
    for page in reader.pages:
        assert abs(float(page.mediabox.width)-pagesize[0])<.001
        assert '100 mm calibration' in page.extract_text()
        # Verify the literal calibration line uses 100 mm in PDF point space.
        raw=page.get_contents().get_data().decode('latin1')
        expected=f'{(115*mm):.4f}'
        import re
        found=False
        for match in re.finditer(r'([\d.]+) ([\d.]+) m ([\d.]+) ([\d.]+) l',raw):
            a,b,x,y=map(float,match.groups())
            if abs(a-15*mm)<.001 and abs(x-115*mm)<.001 and abs(b-11*mm)<.001 and abs(y-b)<.001:
                scales.append((x-a)/mm);found=True
        assert found,'Calibration path missing'
    reports.append(dict(file=str(path.relative_to(ROOT)),pages=pages,page_dimensions_mm=[W,H],
                        overlap_mm=10,global_coverage_mm=step*(pages-1)+usable,calibration_mm=scales,passed=all(abs(s-100)<.001 for s in scales)))

with (OUT/'mounting_schedule.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['template_id','instance','part','station_x_mm','offset_y_mm','optional_drills_x_y_diameter_depth_mm'])
    for j,m in enumerate(M['deck_mounts']):w.writerow([f'M{j+1:02}',m['id'],m['part'],m['x'],m['y'],json.dumps(m['drills_mm'])])

with (OUT/'metal_cut_list.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['id','stock','diameter_mm','cut_length_mm','start_xyz_mm','end_xyz_mm'])
    for p in M['fabrication']:w.writerow([p['id'],p['stock'],p.get('diameter_mm',''),p['length_mm'],p.get('start_mm',''),p.get('end_mm','')])
(ROOT/'validation/template_scale.json').write_text(json.dumps(reports,indent=2)+'\n')
print(json.dumps(reports,indent=2))
