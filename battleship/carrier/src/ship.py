"""Wood outlines, deck paint, and overhanging starboard island for the light carrier."""
from solids import ROOT, box, disc, axle, prism, profile, join, save, place
import json

# The three actual wood blanks are rounded to 0.1 mm in plan.
L, B, D, W = 728.2,83.6,645.7,85.4
X = L/2
UNDER = -3.175
LEDGE = UNDER-2.4


def wood_plan():
    side = [(0,0),(18,7),(48,16),(88,26),(138,35),(196,B/2),(528,B/2),
            (590,38),(650,33),(699,26),(719,21),(L,13)]
    hull = side+[(x,-y) for x,y in side[:0:-1]]
    x = (L-D)/2
    side = [(x,32),(x+26,W/2),(L-x-16,W/2),(L-x,36)]
    deck = side+[(a,-b) for a,b in reversed(side)]
    hangar = [(X-280,-30.5),(X+280,-30.5),(X+280,30.5),(X-280,30.5)]
    # Paint polygons lie flush in the builder's plan. No obstacles on the runway.
    paint = []
    def stripe(x,y,l,w,color='white'):
        paint.append([color,x,y,l,w])
    for s in (-1,1):
        stripe(X,s*32,D-16,1.2)
        for x0 in range(84,659,24):
            stripe(x0,s*38,8,1,'yellow')
    for x0 in range(94,644,22):
        stripe(x0,0,12,1.5)
    for x0 in (148,474):
        for s in (-1,1):
            stripe(x0+19*s,0,1,46,'yellow')
            stripe(x0,s*22.5,38,1,'yellow')
    for x0 in range(535,630,14):
        stripe(x0,0,1.1,59,'black')
    for x0 in [49,L-49]:
        for y in range(-26,27,4):
            stripe(x0,y,5,2)
    # Seven-segment deck numerals, readable from astern.
    for x0 in [70,L-70]:
        for y,number in [(-7,2),(7,8)]:
            for dx in (-11,0,11):
                stripe(x0+dx,y,2.4,11)
            for sign in (-1,1):
                stripe(x0+5.5*sign,y-sign*4.3,10,2.4)
                if number==8:
                    stripe(x0+5.5*sign,y+sign*4.3,10,2.4)
    specs = dict(hull=[hull,-50.8,19.05],hangar=[hangar,-31.75,28.575],deck=[deck,UNDER,3.175])
    (ROOT/'models/wood.json').write_text(json.dumps(dict(solids=specs,paint=paint),indent=1)+'\n')


def platform(name,length,width):
    # Inside edge stops flush against the hangar. Upper surface touches deck underside.
    save(name,box(0,0,0,length,width,2.4,'dark',2),'ship')


def windows(l,w,h):
    ob = box(0,0,0,l,w,h,'gray',2.4)
    for s in (-1,1):
        for u in range(-int(l/2)+5,int(l/2)-4,5):
            ob -= box(u,s*w/2,h-5,3.3,2,2.7,'glass')
        for v in (-4,0,4):
            ob -= box(s*l/2,v,h-5,2,2.6,2.7,'glass')
    return ob+box(0,0,h-.4,l+2,w+2,1.8,'edge',3)


def island():
    platform('island_shelf',88,33.35)
    place('island_shelf',313,47.175,LEDGE)
    house = box(0,0,0,77,16,14,'gray',2.5)
    for s in (-1,1):
        for x in range(-32,33,6):
            house -= axle(x,s*8,9,1.8,2.5,'black')
        for x in (-22,21):
            house += box(x,s*8,1,4.5,1.4,6,'edge',.5)
            house += box(x,s*8.7,4,2.2,1,1,'black')
    house += box(0,0,13.6,79,18,2,'edge',3)
    save('island',house,'ship')
    place('island',313,53,UNDER)
    save('bridge',windows(42,16,10),'ship')
    place('bridge',300,53,12.425)
    save('flight_control',windows(26,15,9),'ship')
    place('flight_control',300,53,23.825)
    mast = join(disc(0,0,0,10,2,'dark'),disc(0,0,1,6,15,'gray',3.6),
                disc(0,0,14.5,4,3,'edge',9),disc(0,0,17.3,10,1.8,'edge'),
                box(0,0,19,3.6,4,5,'dark'))
    save('mast',mast,'ship')
    place('mast',300,53,34.225)
    radar = box(0,0,0,24,12,1.8,'dark',1.7)
    for x in (-9,-4.5,4.5,9):
        for y in (-2.5,2.5):
            radar -= box(x,y,-.1,2.8,3.4,2.2,'glass')
    radar += box(0,0,1.6,2.6,12,1.6,'gray')
    save('radar',radar,'ship')
    # X print span becomes Y, local Y becomes height. Center of bottom edge on mast.
    place('radar',298.4,53,64.225,(90,0,90))
    platform('stack_shelf',103,29)
    place('stack_shelf',412,45,LEDGE)
    stack = join(disc(0,0,0,15,2,'edge'),disc(0,0,1,12,23,'gray'),
                 disc(0,0,22,14,4,'dark'),disc(0,0,25.6,14.8,1.6,'black'))
    stack -= disc(0,0,2.5,9,26,'black')
    for y in (-4,4):
        stack += disc(5,y,1,2.4,20,'edge')
    save('uptake',stack,'ship')
    for x in (376,400,424,448):
        place('uptake',x,51.5,UNDER)
    # Short deck lamps on small platforms projecting from the hull.
    platform('gallery',46,26)
    tub = disc(0,0,0,14,5,'gray')-disc(0,0,1.6,11,5,'dark')
    tub += disc(0,0,1,4.4,7,'edge')
    tub += axle(0,0,10,7,5,'dark','X')
    tub -= axle(-2.5,0,10,4.6,2,'white','X')
    save('lamp_tub',tub,'ship')
    for x in (178,536):
        for s in (-1,1):
            place('gallery',x,s*43.5,LEDGE)
            for dx in (-10,10):
                place('lamp_tub',x+dx,s*50.5,UNDER,(0,0,0 if x<300 else 180))
    # Side panels are printed face up, then glued to the flat hangar sides.
    panel = box(0,0,0,56,19,1.6,'gray',1.5)
    for x in (-14,14):
        panel += box(x,0,1.4,23,16,1.4,'dark',1)
        for y in (-6,-3,0,3,6):
            panel += box(x,y,2.6,21,1.6,1,'edge')
    save('shutters',panel,'ship')
    for s in (-1,1):
        for x in (132,231,320,411,491,593):
            place('shutters',x,s*30.5,-18,(-90*s,0,0))


def build():
    wood_plan()
    island()
