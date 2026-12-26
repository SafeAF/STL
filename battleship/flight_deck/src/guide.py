"""Print-scale placement overlays. Uses the v0.2 pinned PDF environment."""
import json
import struct
from io import BytesIO
from pathlib import Path

from PIL import Image
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

root = Path(__file__).resolve().parents[1]
base = json.loads((root.parent / 'models/layout.json').read_text())
kit = json.loads((root/'models/layout.json').read_text())
pdf = root/'output/pdf/placement.pdf'
pdf.parent.mkdir(parents=True,exist_ok=True)
c = Canvas(str(pdf),pagesize=landscape(letter),invariant=True)
c.setTitle('Chooch | Scout aircraft and deck fittings')
navy,blue,orange,gray,pale = map(HexColor,['#112F43','#006A7A','#AD471C','#8295A2','#E9EFF1'])


def text(x,y,title,size=9,bold=False,color=navy,center=False):
    c.setFillColor(color)
    face = 'Helvetica-Bold' if bold else 'Helvetica'
    c.setFont(face,size)
    w = c.stringWidth(title,face,size)/mm
    assert x+w*(.5 if center else 1)<270 and x-(w/2 if center else 0)>9, title
    (c.drawCentredString if center else c.drawString)(x*mm,y*mm,title)


def line(x,y,u,v,color=navy,width=.55):
    c.setLineWidth(width)
    c.setStrokeColor(color)
    c.line(x*mm,y*mm,u*mm,v*mm)


def shape(pts,stroke,fill=None,weight=.5):
    c.setLineWidth(weight)
    c.setStrokeColor(stroke)
    if fill:
        c.setFillColor(fill)
    p = c.beginPath()
    for i,(x,y) in enumerate(pts):
        (p.lineTo if i else p.moveTo)(x*mm,y*mm)
    p.close()
    c.drawPath(p,stroke=1,fill=int(fill is not None))


def image(name,x,y,w):
    buf = BytesIO()
    im = Image.open(root/'renders'/(name+'.png')).convert('RGB')
    im.thumbnail((1200,900))
    im.save(buf,'JPEG',quality=92)
    c.drawImage(ImageReader(buf),x*mm,y*mm,width=w*mm,height=w*mm*im.height/im.width)


def header(num,title,tag):
    text(17,200,'CHOOCH    /    AVIATION REFIT                                      '+tag,9,True,blue)
    text(245,200,f'0{num}   /   04',9,True,blue)
    text(17,188,title,22,True)
    line(17,183,263,183,navy,1)


header(1,'Scout aircraft and deck fittings','28 INCH WOODEN HULL     /     V0.2')
image('aviation',17,80,161)
image('launch',185.5,130.6,77.5)
image('amidships',185.5,80,77.5)
sections = [
    ('01     Print the set', [
        'Load complete_set.stl at 100% in millimeters.',
        'It contains all 18 pieces. Keep them flat as supplied.',
        'Start with a 0.4 mm nozzle and 0.16 mm layers.',
        'Check support access around the track feet,',
        'crane pedestal, nose and pontoons.',
        'Paint the raised markings before assembly.']),
    ('02     Build the floatplane', [
        'Turn the track feet down. Center it on the aft',
        'turret with the feet straddling the raised hatch.',
        'Set the parallel pontoon keels 12 mm apart on',
        'centers. Point both upswept tips toward the stern.',
        'Align the tail 8 mm in from the forward track end.',
        'Center the propeller on the round nose.']),
    ('03     Test the fit', [
        'Dry-fit every group before gluing. The wing sits',
        'above both aft stays. Check the propeller and',
        'crane against your rigging and turret movement.',
        'For a moving turret, leave the plane removable.',
        'The pieces are small and delicate. Keep loose',
        'parts away from young children.'])]
for i,(title,lines) in enumerate(sections):
    x = 17+i*83
    text(x,70,title,12,True,blue)
    for j,s in enumerate(lines):
        assert c.stringWidth(s,'Helvetica',9)/mm<81
        text(x,62-j*5.3,s)
line(17,27,263,27,gray)
text(17,20,'DECK PLAN',9,True,orange)
text(42,20,'Print pages 2-4 on landscape Letter at actual size. Check each 100 mm bar, then overlap the frames by 10 mm and match the crosses.',9)
text(42,14,'The hull outline is approximate. Use the centerline and existing fittings to register the plan on the wood. All additions glue on.',9)
c.showPage()

tiles = [
    ('Bow','Set the hawse lips at X 33.3, 4 mm either side of center. The point of the breakwater faces forward at X 79. Its braces face aft.'),
    ('Amidships','Center each raft 45 mm off the centerline at X 317 and 385. Glue one screen across each funnel rim with the raised bar running fore and aft.'),
    ('Stern','Center the crane at X 519, 39 mm to port, with its jib pointing aft. Place the launch at X 526, 39 mm to starboard, with its bow facing forward.')]
for i,(title,note) in enumerate(tiles):
    start = -3 + i*236
    header(i+2,title,'FULL SIZE     /     TILE '+str(i+1)+' OF 3')
    text(17,177,'BOW AT LEFT     /     STARBOARD ABOVE     /     PORT BELOW',8,True,blue)
    text(166,177,'Stations in mm from bow   /   Teal = new deck contact   /   Gray = existing',8)
    c.saveState()
    clip = c.beginPath()
    clip.rect(17*mm,38*mm,246*mm,136*mm)
    c.clipPath(clip,stroke=0)
    def xy(x,y):
        return 17+x-start,106+y
    h = kit['hull']
    outline = [(x*h['length'],w*h['beam']/2) for x,w in h['stations']]
    shape([xy(x,y) for x,y in outline]+[xy(x,-y) for x,y in outline[::-1]],navy,weight=1)
    for m in base['deck_mounts']:
        shape([xy(*p) for p in m['base_perimeter_mm']],gray,pale)
    c.setDash(5,3)
    line(*xy(0,0),*xy(711.2,0),gray)
    c.setDash()
    for x in range(0,712,25):
        if start+2 < x < start+244:
            line(*xy(x,-1.5),*xy(x,1.5),navy)
            text(*xy(x,-5),str(x),6,True,center=True)
    # Derive the exact deck contact patches directly from the printable triangles.
    for r in kit['instances']:
        if not r['deck_mounted']:
            continue
        assert r['rotation_deg']==[0,0,0]
        x,y,_ = r['position_mm']
        raw = (root/kit['parts'][r['part']]['file']).read_bytes()
        p = c.beginPath()
        for t in struct.iter_unpack('<12fH',raw[84:]):
            if all(abs(t[j])<.0001 for j in (5,8,11)):
                for j in (3,6,9):
                    u,v = xy(x+t[j],y+t[j+1])
                    (p.moveTo if j==3 else p.lineTo)(u*mm,v*mm)
                p.close()
        c.setFillColor(blue)
        c.drawPath(p,stroke=0,fill=1,fillMode=1)
    if i==1:
        for x in (365,417):
            u,v = xy(x,0)
            c.setStrokeColor(orange)
            c.setLineWidth(1)
            c.ellipse((u-15.5)*mm,(v-13)*mm,(u+15.5)*mm,(v+13)*mm)
            text(u,v+5,'SCREEN',7,True,orange,True)
    if i==2:
        shape([xy(x,y) for x,y in [(540,-8),(610,-8),(610,8),(540,8)]],orange,weight=1)
        for x in (558,592):
            line(*xy(x,-8),*xy(x,8),orange,1.6)
        text(*xy(575,3),'TRACK',7,True,orange,True)
    for x in (18.5,25.5,254.5,261.5):
        for y in (42,170):
            line(x-1.4,y,x+1.4,y)
            line(x,y-1.4,x,y+1.4)
    c.restoreState()
    c.setStrokeColor(gray)
    c.setLineWidth(.5)
    c.rect(17*mm,38*mm,246*mm,136*mm)
    text(17,31,note,9,True)
    line(17,17,117,17,navy,1)
    for x in (17,117):
        line(x,15,x,19,navy,1)
    text(121,16,'100 mm   /   Print at 100% and verify before use.',8,True)
    text(204,16,'Overlap frames by 10 mm.',8,True,blue)
    if i:
        text(17,24,'Orange outlines show parts above the deck. Keep the original mounts in place.',8,True,orange)
    c.showPage()
c.save()
doc = PdfReader(pdf)
assert len(doc.pages)==4
for page in doc.pages[1:]:
    ops = page.get_contents().operations
    assert '100 mm' in page.extract_text()
    assert any(op==b'm' and ops[i+1][1]==b'l' and abs(float(v[0])/mm-17)<.001 and
               abs(float(v[1])/mm-17)<.001 and abs(float(ops[i+1][0][0])/mm-117)<.001 and
               abs(float(ops[i+1][0][1])/mm-17)<.001 for i,(v,op) in enumerate(ops))
print('Verified three 100 mm calibration paths on the deck plan.')
