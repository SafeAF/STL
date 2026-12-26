"""Original aircraft. Local nose is -X. Flat underside doubles as a gear landing."""
from solids import box, disc, axle, prism, profile, join, paint, save, M


def wing(half,z,t,color):
    return prism(half+[(x,-y) for x,y in half[-2:0:-1]],z,t,color)


def fuselage(stations,color):
    # Successive clipped oval stations yield a curved back and a printable flat keel.
    sections = []
    for x,w,h in stations:
        sections.append([(x,w*y,h*z) for y,z in
                         [(-.69,0),(-1,.24),(-1,.62),(-.8,.84),(-.36,1),(.36,1),
                          (.8,.84),(1,.62),(1,.24),(.69,0)]])
    return paint(join(*(M.hull_points(a+b) for a,b in zip(sections,sections[1:]))),color)


def engine(x,y):
    cowl = fuselage([(x,4.05,8.2),(x+1,4.6,8.8),(x+5.6,4.6,8.8),(x+7,4,8)],'dark')
    # A short spinner and integral disc, avoiding loose propeller blades.
    return join(cowl.translate((0,y,0)),axle(x-.2,y,4.15,6.7,1.2,'black','X'),
                axle(x-1.25,y,4.15,3.4,1.9,'yellow','X'))


def canopy(x,length,h):
    section = [(x,4.6),(x,h-3),(x+3,h),(x+length-3,h),(x+length,h-3),(x+length,4.6)]
    return join(profile(section,0,5.4,'glass'),
                *(box(x+u,0,h-3.5,1,5.95,3.85,'ice',.25)
                  for u in ([3,length-3] if length<13 else [3,8,13,length-3])))


def mark(x,y):
    return join(disc(x,y,2,6,1,'white'),disc(x,y,2.8,3.4,1,'navy'),
                disc(x,y,3.5,1.6,1,'yellow'))


def single(fold=False,big=False):
    color = 'teal' if big else 'navy'
    tail = 31 if big else 24
    nose = -25 if big else -21
    core = fuselage([(nose+4,3.5,7.5),(-10,4.35,8.4),(1,4,7.5),
                     (tail-6,1.8,3.8),(tail,1.15,2.6)],color)
    half = [(-14,0),(-14,9),(-10,31),(-7,36),(-3,37),(1,36),(6,15),(7,0)] if big else [
        (-12,0),(-12,8),(-8,24),(-6,28),(-3,30),(0,30),(3,27),(5,12),(5,0)]
    if fold:
        half = [(-12,0),(-12,8),(-10.5,15),(5,15),(5,0)]
    stab = [(tail-10,0),(tail-6,11),(tail-4,12),(tail-1,12),(tail,9),(tail,0)]
    fin = [(tail-10,1),(tail-5,10),(tail-3,11),(tail,11),(tail,1)]
    items = [core,engine(nose,0),wing(half,0,2.3,color),wing(stab,0,1.8,color),
             profile(fin,0,2.3,'yellow'),canopy(-11,21,10.85) if big else canopy(-8,11,11.1)]
    for s in (-1,1):
        if fold:
            # Upright integral outer panels with a hinge fairing and a side roundel.
            items += [profile([(-10.5,1),(-8,14),(-5,18),(-2,18),(2,16),(5,1)],
                              s*13.7,2.45,color),
                      box(-3,s*13.5,1.9,14,3,2,'dark',.6),
                      axle(-3.5,s*15,10,6,1.3,'white'),axle(-3.5,s*15.8,10,3,1,'navy')]
        else:
            items.append(mark(-3,s*(26 if big else 21)))
            items.append(box(-4,s*(15 if big else 12),2.1,14 if big else 13,1.5,1,'yellow'))
        items.append(box(tail-3,s*8,1.6,4,1.5,1,'white'))
    return join(*items)


def twin():
    core = fuselage([(-28,2,4),(-23,4.6,8),(-15,5,9),(-4,4.6,8.2),
                     (25,2,4.1),(31,1.4,2.7)],'sea')
    main = wing([(-13,0),(-12,17),(-6,41),(-4,44),(2,44),(5,42),(9,15),(9,0)],0,2.3,'sea')
    tail = wing([(18,0),(22,16),(29,16),(30,0)],0,2,'sea')
    items = [core,main,tail,canopy(-19,11,11.6),disc(-1,0,6,6,3,'glass',4)]
    for s in (-1,1):
        y = s*14
        pod = fuselage([(-17,3.6,7),(-10,4,7.5),(8,2,3),(12,1.2,2)],'ice')
        items += [pod.translate((0,y,0)),engine(-21,y),mark(0,s*33),
                  profile([(21,1),(23,9),(25,11),(29,11),(29,1)],y,2.4,'rust'),
                  box(0,s*24,2,14,2,1.1,'white')]
    return join(*items)


def vehicles():
    for name,l,color in [('tractor',19,'yellow'),('fuel_cart',25,'yellow'),('rescue_truck',29,'rust')]:
        items = [box(0,0,0,l,9,3.6,'dark',1)]
        for s in (-1,1):
            for x in (-l/2+4,l/2-4):
                items += [axle(x,s*4.9,3,6,2.7,'black'),axle(x,s*6.2,3,3.3,1,'gray')]
        if name=='fuel_cart':
            items += [box(0,0,3,23,8,3,'yellow',1.3),axle(0,0,7.4,8.5,22,'edge','X'),
                      disc(0,0,10,4,2.5,'dark'),box(-14,0,0,5,3,2,'dark')]
            for x in (-6,6):
                items.append(axle(x,0,7.4,9.3,1.5,'yellow','X'))
        else:
            items += [box(-l/2+5,0,3,10,10,4,color,1),
                      box(-l/2+5,0,6,8.6,8.6,3.7,'glass',1),
                      box(-l/2+5,0,9.5,10,10,1.4,color,.8),
                      box(-l/2,0,4,1.4,5,2,'black')]
            if name=='tractor':
                items += [box(5,0,3.3,8,10,2.4,color,.7),disc(6,0,5.3,3,2,'black')]
            else:
                items += [box(5,0,3.3,18,10,6.1,color,1),disc(1,0,9,5,1.6,'white'),
                          disc(-10,0,10.6,3,1.8,'yellow')]
                for y in (-5,5):
                    items.append(box(5,y,5,13,1.2,3,'edge',.35))
        save(name,join(*items),'service')


FOOT = 711.2/608


def scaled(model,length,span,height):
    a,b,c,d,e,f = model.bounding_box()
    return model.scale((FOOT*length/(d-a),FOOT*span/(e-b),height/(f-c)))


def build():
    f_span = 42+10/12
    for name,fold in [('fighter',False),('folded',True)]:
        span = f_span*(32.6/60 if fold else 1)
        height = ((13+1/12)*FOOT-5.6)*(18/11.45 if fold else 1)
        save(name,scaled(single(fold),33+7/12,span,height),'air')
    save('avenger',scaled(single(big=True),40+11/12,54+2/12,(16+5/12)*FOOT-5.6),'air')
    save('twin',scaled(twin(),53,67.5,16.75*FOOT-5.6),'bonus')
    # The carriage prints inverted with its flat T on the bed.
    gear = [box(-5,0,3.8,3.8,17,1.8,'dark'),box(4,0,3.8,21,2.4,1.8,'dark'),
            box(13,0,0,3,2.4,5,'black')]
    for y in (-7.5,7.5):
        gear += [box(-5,y,0,4,2.5,5.2,'dark'),axle(-5,y,2.7,5.4,2.6,'black'),
                 axle(-5,y,2.7,2.9,3.6,'gray')]
    save('gear',join(*gear).rotate((180,0,0)).translate((0,0,5.6)),'air')
    vehicles()

    # Battleship spotting plane. The saddle bridges the openings in the existing track.
    scout = join(fuselage([(-16,3.4,7),(-10,4,8),(5,3.3,6.6),(22,1.2,2.8)],'sea'),
                 engine(-20,0),canopy(-11,20,10.6),
                 wing([(-12,0),(-9,21),(-6,24),(2,24),(4,21),(6,0)],0,2.3,'sea'),
                 wing([(12,0),(16,9),(21,9),(22,0)],0,1.9,'sea'),
                 profile([(11,1),(17,10),(21,10),(22,1)],0,2.4,'yellow'),
                 mark(-3,16),mark(-3,-16))
    save('spotter',scaled(scout,33+10/12,35+11/12,9.6),'bonus')
    main = profile([(-17,2),(-13,0),(12,0),(15,2),(14,3.4),(-17,4.4)],0,4.4,'ice')
    for x in (-7,5):
        main += box(x,0,3,3,2.6,5.08,'dark',.4)
    save('main_float',main,'bonus')
    wing_float = profile([(-5,1.4),(-3,0),(4,0),(5,2.3),(-5,2.3)],0,2.6,'ice')
    save('tip_float',wing_float+box(0,0,2,3,2,3,'dark'),'bonus')
    save('saddle',join(box(0,0,0,24,5,1.6,'gray',1),
                       *(box(x,0,0,4,15,1.6,'gray',.7) for x in (-8,8))),'bonus')


def propellers():
    blade = prism([(2.45,-.78),(6.35,-1.15),(7,0),(6.35,.85),(2.45,.8)],0,1.2,'black')
    hub = disc(0,0,0,7.2,1.2,'yellow')-disc(0,0,-1,4.6,4)
    save('propeller',join(hub,*(blade.rotate((0,0,angle)) for angle in (0,120,240))),'air')
