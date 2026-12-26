"""US Letter 1:1 woodworking patterns in the pinned Chooch PDF environment."""
import json
from io import BytesIO
from pathlib import Path
from PIL import Image
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import landscape,letter
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

root = Path(__file__).resolve().parents[1]
wood = json.loads((root/'models/wood.json').read_text())
path = root/'output/pdf/carrier_patterns.pdf'
path.parent.mkdir(exist_ok=True,parents=True)
c = Canvas(str(path),pagesize=landscape(letter),invariant=True)
c.setTitle('Chooch | CVL 28 | Wood patterns and air group')
ink,teal,red,gray,amber = map(HexColor,['#102C42','#006878','#A43417','#718595','#BA7314'])


def txt(x,y,s,size=9,b=False,color=ink,center=False):
    font = 'Helvetica-Bold' if b else 'Helvetica'
    w = c.stringWidth(s,font,size)/mm
    if center:
        x -= w/2
    assert x>=9 and x+w<=270,(s,x,w)
    c.setFont(font,size)
    c.setFillColor(color)
    c.drawString(x*mm,y*mm,s)


def line(x,y,u,v,col=ink,weight=.65):
    c.setLineWidth(weight)
    c.setStrokeColor(col)
    c.line(x*mm,y*mm,u*mm,v*mm)


def outline(points,col,weight=.9):
    c.setStrokeColor(col)
    c.setLineWidth(weight)
    p = c.beginPath()
    for i,(x,y) in enumerate(points):
        (p.lineTo if i else p.moveTo)(x*mm,y*mm)
    p.close()
    c.drawPath(p)


def photo(name,x,y,w):
    im = Image.open(root/'renders'/(name+'.png')).convert('RGB')
    buf = BytesIO()
    im.save(buf,'JPEG',quality=93)
    c.drawImage(ImageReader(buf),x*mm,y*mm,w*mm,w*mm*im.height/im.width)


def header(title,section):
    txt(16,200,'CHOOCH    /    CVL 28                                     '+section,9,True,teal)
    txt(16,188,title,22,True)
    txt(238,200,'1 : 260.57',10,True,teal)
    line(16,182,263,182,ink,1)


header('Light carrier     /     Wood cut list','01     BUILD GUIDE')
photo('carrier',16,94,185)
txt(207,172,'ONE OF EACH',10,True,red)
for y,part,dims,stock in [(161,'Lower hull','728.2 x 83.6 mm','28.669 x 3.291 in'),
                          (137,'Hangar block','560 x 61 mm','22.047 x 2.402 in'),
                          (113,'Flight deck','645.7 x 85.4 mm','25.421 x 3.362 in')]:
    txt(207,y,part,12,True)
    txt(207,y-6,dims,10)
    txt(207,y-12,stock,9,False,teal)
for j,(title,lines) in enumerate([
    ('01   Make the patterns',[
        'Use landscape US Letter at 100% actual size.',
        'Measure each 100 mm bar on sheets 2 to 4.',
        'Overlap the frames by 10 mm. Match the two',
        'crosses between rows and tape the sheets.',
        'Trace the upper outline for the lower hull and',
        'the lower outline for the flight deck. The dashed',
        'rectangle is the hangar footprint.']),
    ('02   Stack the wood',[
        'Use 3/4 in stock for the hull, 1 1/8 in for the',
        'hangar and 1/8 in for the flight deck. Keep the',
        'mating faces flat and deck edges square.',
        'Center each piece lengthwise and across.',
        'The deck starts 41.25 mm from the bow and',
        'the hangar starts 84.10 mm from the bow.',
        'The complete stack stands 2 in high.']),
    ('03   Fit the shelves',[
        'Check the 12.2 mm overhang on each side',
        'of the hangar before gluing. The forward',
        'hangar corners slightly overhang the hull.',
        'The island and four stacks face starboard,',
        'the upper side in these plans. See page 5',
        'for shelf stations and aircraft assembly.',
        'Paint the runway before fitting the island.'])]):
    x = 16+j*84
    txt(x,83,title,12,True,teal)
    for k,s in enumerate(lines):
        assert c.stringWidth(s,'Helvetica',9)/mm<80
        txt(x,74-k*5.6,s)
line(16,31,263,31,gray)
txt(16,23,'PAINT KEY',9,True,red)
txt(40,23,'Gray marks on the plan take white paint. Use yellow for gold marks and black for the seven arresting wires. Leave the runway flat.',9)
txt(16,15,'All stations are millimeters aft of the lower hull bow. The design uses USS Arizona’s 608 ft length at 28 in and a light carrier length of 622 ft 6 in.',9)
c.showPage()

for j,start in enumerate([-4,238,480]):
    left = 13.7
    def x(u):
        return left+u-start
    txt(left,202,'CVL 28   /   '+['BOW','MIDSHIPS','STERN'][j]+'      '+str(j+1)+' OF 3',10,True)
    txt(76,202,'UPPER ROW   Hull and hangar      /      LOWER ROW   Flight deck and paint      /      BOW LEFT       STARBOARD UP',8,True,teal)
    c.saveState()
    frame = c.beginPath()
    frame.rect(left*mm,17*mm,252*mm,181*mm)
    c.clipPath(frame,stroke=0)
    for key,cy in [('hull',153),('hangar',153),('deck',62)]:
        if key=='hangar':
            c.setDash(6,3)
        outline([(x(u),cy+v) for u,v in wood['solids'][key][0]],teal if key=='hangar' else ink)
        c.setDash()
    line(x(0),153,x(728.2),153,gray,.35)
    for u in range(25,728,25):
        if start+4 < u < start+248:
            line(x(u),151,x(u),155,gray)
            txt(x(u),147,str(u),7,False,ink,True)
    for u in [178,313,412,536]:
        if start < u < start+252:
            line(x(u),177,x(u),188,red,1)
            txt(x(u),172,'X '+str(u),8,True,red,True)
            if u in [178,536]:
                line(x(u),118,x(u),129,red,1)
    for color,u,v,l,w in wood['paint']:
        c.setFillColor(dict(white=gray,black=ink,yellow=amber)[color])
        c.rect(x(u-l/2)*mm,(62+v-w/2)*mm,l*mm,w*mm,fill=1,stroke=0)
    for u in (left+2,left+8,left+244,left+250):
        line(u,106.5,u,109.5,ink)
        line(u-1.5,108,u+1.5,108,ink)
    c.restoreState()
    c.setStrokeColor(gray)
    c.setLineWidth(.45)
    c.rect(left*mm,17*mm,252*mm,181*mm)
    line(14,12,114,12,ink,1)
    for u in (14,114):
        line(u,10.5,u,13.5,ink,1)
    txt(118,11,'100 mm at actual size    /    10 mm overlap    /    Red ticks mark shelf centers. Transfer to the deck edge.',8,True)
    c.showPage()

header('Island, side platforms and aircraft','05     ASSEMBLY')
photo('island',16,112,110)
photo('air_wing',131,112,110)
for x,title,lines in [
    (16,'Starboard island',[
        'Slide the shelf under the deck until its inner',
        'edge touches the hangar. Center at X 313.',
        'Place the island 53 mm off the centerline.',
        'Center the bridge, flight control, mast and',
        'upright radar at X 300 on that same line.',
        'Center the stack shelf at X 412. Put the',
        'four stacks 51.5 mm off center at X 376,',
        '400, 424 and 448, pipes facing aft.']),
    (100,'Both sides',[
        'Center galleries at X 178 and 536 on each',
        'side. Seat them just like the island shelf.',
        'Place two lamp tubs per gallery, 50.5 mm',
        'off center at X 168, 188, 526 and 546.',
        'Aim the lights toward the nearer end.',
        'Center shutters 14.8 mm below the',
        'deck underside at X 132, 231, 320, 411,',
        '491 and 593. Ribs face out.']),
    (184,'Air group',[
        'Flip the gear wheels down. Glue its flat T',
        'to the belly, stem aft. From the tail to the',
        'axle allow 25 mm (fighter), 30.5 (Avenger)',
        'or 37.6 (twin). Fit a prop per spinner, one',
        'blade up. Small parts are optional.',
        'For the spotter, center the saddle on the',
        'old track. Seat the float and aircraft facing',
        'aft. Put tip floats 14 mm off center.'])]:
    txt(x,101,title,12,True,teal)
    for k,s in enumerate(lines):
        assert c.stringWidth(s,'Helvetica',9)/mm<79
        txt(x,92-5.7*k,s)
line(16,43,263,43,gray)
txt(16,34,'PRINT ORDER',9,True,red)
txt(46,34,'01    Eight carrier planes and four service vehicles        02    Two extra aircraft, nine gear units, floats, saddle and eleven propellers',9)
txt(46,26,'03    Island, platforms, lamps and four stacks                04    Twelve ribbed hangar panels',9)
txt(16,15,'All printed fittings glue on. Dry-fit against your actual wood and finish. The thin propellers, radar and floats are delicate display details.',9,True)
c.showPage()
c.save()
doc = PdfReader(path)
assert len(doc.pages)==5
for page in doc.pages[1:4]:
    ops = page.get_contents().operations
    assert '100 mm' in page.extract_text()
    assert any(op==b'm' and ops[i+1][1]==b'l' and abs(float(v[0])/mm-14)<.001 and
               abs(float(v[1])/mm-12)<.001 and abs(float(ops[i+1][0][0])/mm-114)<.001 and
               abs(float(ops[i+1][0][1])/mm-12)<.001 for i,(v,op) in enumerate(ops))
print('Letter patterns checked at 100 mm, 3 tiles.')
