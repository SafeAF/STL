"""Chooch waterline escorts. All design coordinates in mm from each bow."""
import json
import struct
import sys
from math import radians, sin, cos
from pathlib import Path
from collections import Counter

import numpy as np
from manifold3d import Mesh, Manifold as M

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent/'carrier/src'))
from solids import box, prism, disc, axle, profile, join, paint, paints, COLORS

SCALE = 608*12/28
FT = 304.8/SCALE
DD, DB = 376.25*FT, (39+8/12)*FT
SS, SB = 311.75*FT, 27.25*FT
COLORS.update(hull='7797ab', submarine='354958', casing='536672', brass='be8b46')
parts, poses, plates = {}, [], {}
record = struct.Struct('<12fH')


def save(name, model, group, origins, rotation=(0,0,0)):
    m = model if name.endswith(("bow","mid","stern")) else model.simplify(.003)
    assert len(m.decompose()) == 1 and m.volume()>0, (name,m.status(),len(m.decompose()))
    mesh = m.to_mesh()
    vs = np.array(mesh.vert_properties[:,:3], dtype='<f4')
    vs[np.abs(vs)<1e-6] = 0
    low = vs.min(axis=0)
    assert low[2]==0, (name,low)
    faces = vs[mesh.tri_verts]
    normals = np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
    norm = np.linalg.norm(normals,axis=1)
    assert min(norm)>2e-8, name
    normals /= norm[:,None]
    rows = np.column_stack((normals,faces.reshape(-1,9)))
    write('parts',name,rows)
    runs = [[int(s//3),int(e//3),paints[int(i)]] for s,e,i in
            zip(mesh.run_index,mesh.run_index[1:],mesh.run_original_id) if e>s]
    dims = (vs.max(axis=0)-low).tolist()
    parts[name] = dict(file=f'parts/{name}.stl',dimensions_mm=[round(v,5) for v in dims],
                       group=group,quantity=len(origins),materials=runs)
    for j,(x,y,z,yaw) in enumerate(origins):
        poses.append(dict(id=f'{name} {j+1:02}',part=name,position_mm=[x,y,z],
                          rotation_deg=[*rotation[:2],rotation[2]+yaw]))
    print(name, parts[name]['dimensions_mm'],len(rows),flush=True)


def write(folder,name,rows):
    with (ROOT/folder/(name+'.stl')).open('wb') as f:
        f.write(('Chooch fleet / mm / '+name).encode().ljust(80,b' '))
        f.write(struct.pack('<I',len(rows)))
        for row in rows:
            f.write(record.pack(*row,0))


def pack(name, positions):
    rows, boxes = [],[]
    for key,x,y in positions:
        raw = (ROOT/parts[key]['file']).read_bytes()
        arr = np.array(list(record.iter_unpack(raw[84:])))[:,:12].copy()
        coords = arr[:,3:].reshape(-1,3,3)
        coords += [x,y,0]-coords.min(axis=(0,1))
        r,t,h = coords.max(axis=(0,1)).round(5).tolist()
        for b in boxes:
            assert max(x-b['right'],y-b['top'],b['x']-r,b['y']-t)>=9, (key,b)
        boxes.append(dict(name=key,x=x,y=y,right=r,top=t,z=h))
        rows.append(arr)
    dims = [max(b[k] for b in boxes) for k in ('right','top','z')]
    assert max(dims)<201
    write('plates',name,np.concatenate(rows))
    plates[name] = dict(file=f'plates/{name}.stl',dimensions_mm=dims,pieces=boxes)
    print(name,dims)


def shell(stations, layers, color):
    """Loft station outlines. Each layer specifies height, beam factor and stem rake."""
    verts, triangles = [],[]
    n = len(stations)*2
    length = stations[-1][0]
    for j,(z,w,rake) in enumerate(layers):
        side = [(rake+x*(1-rake/length),b*w,z) for x,b in stations]
        verts.extend(side+[(x,-y,z) for x,y,z in reversed(side)])
        if j:
            for i in range(n):
                a,b = (j-1)*n+i,(j-1)*n+(i+1)%n
                triangles.extend([(a,a+n,b+n),(a,b+n,b)])
    for i in range(n//2-1):
        for tri in [(i,i+1,n-2-i),(i,n-2-i,n-1-i)]:
            triangles.extend([tri,tuple(k+(len(layers)-1)*n for k in reversed(tri))])
    m = M(Mesh(np.array(verts,np.float32),np.array(triangles,np.uint32)))
    assert m.volume()>0
    return paint(m,color)


def key(x, female=False):
    # Open underside. Peaked roof avoids a horizontal bridge.
    c = .32 if female else 0
    outline = [(-6-c,-1 if female else 0),(6+c,-1 if female else 0),
               (6+c,2.5+c),(0,9.1+2.1*c),(-6-c,2.5+c)]
    return prism(outline,x-1,9+2*c,'dark').rotate((90,0,90))


def divide(model, group, cuts, names, y):
    model = model.simplify(.003)
    for i,name in enumerate(names):
        a,b = cuts[i:i+2]
        section = model ^ box((a+b)/2,0,-1,b-a,80,120,'gray')
        if i:
            section -= key(a,True)
        if i+1<len(names):
            section += key(b)
        save(group+'_'+name,section.translate((-max(a,0),0,0)),group,[(max(a,0),y,0,0)])


def windowhouse(x,z,l,w,h):
    m = box(x,0,z,l,w,h,'gray',3)
    for s in (-1,1):
        for u in range(-int(l/2)+6,int(l/2)-4,5):
            m -= box(x+u,s*w/2,z+h-4.6,3.25,2,2.8,'glass')
        for v in ((-5,0,5) if w>16 else (0,)):
            m -= box(x+s*l/2,v,z+h-4.6,2,3.2,2.8,'glass')
    return m+box(x,0,z+h-.5,l+.7,w+.7,1.7,'edge',3.2)


def hatch(x,y,z,d=6):
    return join(disc(x,y,z-.25,d,1.35,'edge'),disc(x,y,z+.9,d-1.7,.85,'dark'),
                box(x,y,z+1.6,d*.6,1.2,.8,'gray'))


def bollards(x,y,z):
    return join(box(x,y,z-.25,7,3.4,1,'dark',.6),
                *[disc(x+dx,y,z+.4,2.3,2.6,'edge') for dx in (-1.9,1.9)])


def boat(x,y):
    half = [(-14,.7),(-10,3.2),(-5,4.2),(8,4.2),(13,3)]
    pts = half+[(a,-b) for a,b in reversed(half)]
    hull = prism(pts,18.8,5.2,'wood')-prism([(a*.86,b*.65) for a,b in pts],21,4,'dark')
    return join(hull,prism([(a*.98,b*.95) for a,b in pts],16.8,2.5,'gray'),
                box(-5,0,20,7,5.8,5,'ice',1),box(-5,0,24.5,8,6.8,1.2,'edge',1),
                *[box(u,0,20.7,1.6,6,2.6,'wood') for u in (2,7)]).translate((x,y,0))


def stack(x):
    # Raked oval funnel, dark inset and steam pipes.
    m = join(disc(0,0,0,19,28,'gray',16),disc(0,0,1,20,1.6,'edge'),
             disc(0,0,18,18,1.3,'edge'),disc(0,0,25,17.5,5,'dark'),
             disc(0,0,29.5,19,1.6,'black'))-disc(0,0,21,13,12,'black')
    m = m.transform([[1.15,0,.14,0],[0,.84,0,0],[0,0,1,0]])
    return join(m,*[disc(11,s*5,0,2.6,28,'edge') for s in (-1,1)]).translate((x,0,21))


def tub(x,y,z):
    m = disc(x,y,z-.4,12,4.7,'edge')-disc(x,y,z+1,9.6,5,'deck')
    return join(m,disc(x,y,z,5,5,'dark'),box(x,y,z+4,4,5,3,'gray',.5),
                *[disc(x,y+dy,z+6,1.65,7,'dark',n=16)
                  for dy in (-1.4,1.4)])


def launcher(x):
    return join(box(x,0,16.8,26,16.1,4.2,'dark',1.4),box(x,0,20,27.7,16.6,2.5,'gray',1.2),
                *[axle(x,y,23.2,3,28,'edge','X') for y in (-6.6,-3.3,0,3.3,6.6)],
                *[box(x+dx,0,22,1.6,16.8,3.3,'dark',.3) for dx in (-8,8)],
                box(x,0,23.2,7,6,4,'gray',1))


def destroyer():
    b = DB/2
    side = [(0,.8),(9,4),(24,8.8),(42,13.5),(65,18),(89,21),(122,22.7),
            (155,b),(252,b),(310,22.6),(354,21.5),(390,19.9),(416,18),
            (430,16),(436,13.8),(439,10),(DD,6.5)]
    body = shell(side,[(0,.91,7),(3,.92,6),(4.8,.94,5),(15.6,.988,.6),(17,1,0)],'hull')
    # Anchor tracks and raised forecastle fittings.
    fittings = [disc(32,0,16.8,7,3,'dark'),disc(32,0,19.5,8,1.4,'edge')]
    for s in (-1,1):
        fittings.extend([disc(18,s*3,16.7,4,1.6,'edge')-disc(18,s*3,17.3,2,2,'dark'),
                         box(25,s*3,16.8,13,1.6,1.1,'black'),bollards(38,s*8.6,17),
                         bollards(412,s*12,17),boat(167,s*16.3)])
        for x in (60,66,72,78,106,112,118,124,150,156,178,184,206,212,247,253,
                  267,273,303,309,315,321,343,349,355,378,384,390,396):
            w = np.interp(x-2,*zip(*side))*.97
            body -= axle(x,s*w,12.2,2.2,2.8,'black')
    # Forward deckhouse, stepped bridge and director.
    fittings.extend([box(104,0,16.7,70,28,10.3,'gray',5),
                     box(104,0,25.6,71.6,29.6,1.8,'edge',5),
                     windowhouse(114,26.9,36,26,10),
                     windowhouse(111,37.6,26,21,9),
                     disc(111,0,47.4,11,4,'deck',14.5),box(111,0,51,12,12,6,'gray',2),
                     axle(111,0,54,3.2,19,'edge'),disc(111,0,56.7,7,2,'dark'),
                     box(135,0,27,10,10,15,'gray',1.5)-box(135,0,37,3.64,5.64,6,'dark')])
    for s in (-1,1):
        fittings.append(disc(329,s*13.4,16.8,12,11,'gray'))
        fittings.extend([tub(129,s*15.7,17),tub(269,s*14.8,17),tub(329,s*13.4,27.4)])
        for x in (89,107,121,305,338,353):
            fittings.append(box(x,s*14,18,4.2,1.3,6.6,'edge',.45))
        for x in (209,218,227,236,245):
            fittings.append(box(x,s*17,16.8,6,5.5,3.4,'gray',.8))
            fittings.append(disc(x,s*17,20,4.3,1.6,'dark'))
        # Paired stern racks with cylindrical loads.
        fittings.append(box(420,s*6,16.7,30,6.5,2.4,'dark',.7))
        for dx in range(-12,13,6):
            fittings.append(axle(420+dx,s*6,20.3,5.2,6.2,'gray'))
    for x in (162,231):
        fittings.extend([box(x,0,16.8,27,20,5,'deck',2),stack(x)])
    fittings.extend([launcher(197),launcher(265),box(328,0,16.8,68,28,10,'gray',4),
                     box(328,0,25.6,69.6,29.6,1.8,'edge',4),
                     box(329,0,27,14,12,6.4,'gray',2),hatch(329,0,33.4,8),
                     hatch(285,0,17),hatch(399,0,17)])
    mounts = [(52,17,0),(82,27.4,0),(308,27.4,0),(350,27.4,180),(382,17,180)]
    for x,z,_ in mounts:
        fittings.append(disc(x,0,z-.35,18,2.35,'deck'))
    divide(join(body,*fittings),'dd',[-1,144,290,DD+1],['bow','mid','stern'],0)
    # Identical flat bases with one elevated, solid barrel per mount.
    housing = profile([(-8,1.5),(8,1.5),(8,11),(-4,11),(-8,7)],0,14,'gray')
    barrel = join(axle(-12,0,0,2.5,18,'dark','X'),axle(-9,0,0,3.7,7,'deck','X'),
                  axle(-21,0,0,3.1,2.3,'black','X')).rotate((0,15,0)).translate((0,0,4))
    gun = join(disc(0,0,0,16,2,'edge'),housing,barrel,box(2,0,10.6,7,8,1.4,'edge',1),
               box(8,0,3,1.3,5,5,'deck',.5))
    save('dd_mount',gun,'dd',[(x,0,z+2,r) for x,z,r in mounts])
    # Radar and yard print lying flat. Local Y points up after installation.
    mast = join(box(0,21,0,5,42,3,'gray'),box(0,6,0,9,2,3,'deck'),
                box(0,25,0,30,2.5,3,'edge'),box(0,42,0,20,10,2.5,'dark',1.3),
                box(0,33,0,9,2,3,'gray'),box(0,20,2.6,2.4,29,1.35,'edge'))
    for x in (-7,-3.5,0,3.5,7):
        for y in (40,44):
            mast -= box(x,y,-.5,2.15,2.6,4,'glass')
    for s in (-1,1):
        mast += prism([(s*1.5,14),(s*13,24),(s*10,24),(s*1.5,17)],0,2,'gray')
    save('dd_mast',mast,'dd',[(133.5,0,37,0)],(90,0,90))
    pack('01_destroyer',[('dd_bow',0,0),('dd_mid',0,57),('dd_stern',0,114),
                         ('dd_mast',165,0)]+[('dd_mount',41*i,170) for i in range(5)])


def submarine():
    b = SB/2
    side = [(0,1.1),(8,4),(21,7.3),(38,10.4),(61,13.5),(87,15.2),(112,b),
            (228,b),(256,15.4),(286,13.7),(311,11),(330,7.8),(349,4.2),
            (360,2.6),(SS,1.2)]
    body = shell(side,[(0,.965,4.8),(2,1,4),(4,.99,3),(6,.946,2),
                       (8,.866,1),(9.6,.75,0),(10.4,.62,0)],'submarine')
    casing = [(0,1.1),(12,3.2),(32,5.6),(58,7.5),(88,8.8),(116,9.4),
              (234,9.4),(267,8.8),(301,7.4),(327,5.5),(350,2.7),(SS,1.2)]
    outline = casing+[(x,-y) for x,y in reversed(casing)]
    body += prism(outline,7,5.4,'casing') ^ profile([(2,6),(SS+1,6),(SS+1,13),(-1,13),(-1,10)],0,40,'casing')
    body += prism([(x,y*1.04) for x,y in outline],12,1.35,'deck')
    for s in (-1,1):
        for x in range(42,327,7):
            if 177<=x<=187 or x in (91,98,252,259):
                continue
            w = np.interp(x,*zip(*casing))
            body -= box(x,s*w,10.25,4.7,2.8,1.55,'black',.4)
        # Folded bow planes laid back along the shoulders.
        body += profile([(43,3),(65,5),(68,9),(48,12),(42,10)],9.7*s,2.7,'casing')
        body += axle(49,10.6*s,7.3,4,2.3,'edge')
        for x in (23,30,37,314,321,328):
            w = np.interp(x-2,*zip(*side))
            body -= axle(x,s*w,5,2.4,3.5,'black')
        for x in (83,274):
            body += bollards(x,s*5.1,13.35)
        for x in (119,247):
            body += box(x,s*5.7,13.2,14,3,1.5,'casing',.9)
            for dx in (-4,0,4):
                body += box(x+dx,s*5.7,14.5,1.35,2.8,1,'edge')
        # Rails straddle the flat sail base across the hull joint.
        for x in (158,198):
            body += box(x,s*7.65,13.15,13,1.6,1.6,'edge',.5)
    for x in (142.85,213.15):
        body += box(x,0,13.15,1.6,4.8,1.6,'edge',.4)
    for x in (49,74,109,231,263,298,322):
        body += hatch(x,0,13.35,7.8 if x in (74,263) else 5.8)
    for a,k in [(23,4),(134,4),(219,4),(281,5),(344,3)]:
        for j in range(k):
            body += box(a+2.6*j,0,13.1,1.25,5,1,'dark',.35)
    # A compact pedestal forward, barrel inclined to print from the breech up.
    body += join(disc(94,0,13,10,1.8,'edge'),disc(94,0,14.5,4.8,4.5,'gray'),
                 box(94,0,18,6,5,4,'casing',1),
                 axle(-5,0,0,2.15,12,'dark','X').rotate((0,49,0)).translate((94,0,20)))
    divide(body,'ss',[-1,180,SS+1],['bow','stern'],-96)
    # Open lookouts at either end, raised bridge and periscope shears.
    base = [(144,1.8),(147,5),(151,6.5),(199,6.5),(207,4.5),(212,1.2)]
    plan = base+[(x,-y) for x,y in reversed(base)]
    sail = prism(plan,0,11,'casing')+prism([(x,y*1.05) for x,y in plan],10,2,'edge')
    for x in (153,198):
        sail += disc(x,0,11.5,14,4.8,'gray')-disc(x,0,12,11.4,6,'deck')
        sail += disc(x,0,11.6,4,5,'dark',5.5)
        sail += box(x,0,16,4.8,3.6,2.8,'gray',.6)
        sail += disc(x,0,18.5,1.9,5.3,'dark')
    sail += windowhouse(172,11.6,23,12,10)
    sail += box(178,0,22.3,9,8,5.6,'deck',1.4)
    for x,h in ((176,42),(181,37)):
        sail += disc(x,0,27,3.6,5,'gray')
        sail += disc(x,0,31,2.25,h-31,'edge')
        sail += box(x-.23,0,h-.5,2.8,2.45,2.8,'black',.55)
    sail += disc(189,0,11,3.4,18.2,'gray')
    sail += disc(189,0,28.8,4,3.2,'dark',8.6)
    sail += disc(189,0,31.9,9.2,1.4,'edge')
    for s in (-1,1):
        for x in range(157,198,6):
            sail -= axle(x,s*6.5,7,2.2,2.6,'black')
        sail += box(168,s*6.25,1,4,1.22,5,'edge',.5)
    save('ss_sail',sail.translate((-144,0,0)),'ss',[(144,-96,13.35,0)])
    pack('02_submarine',[('ss_bow',0,0),('ss_stern',0,43),('ss_sail',0,86)])


def coupon():
    a = box(-7,0,0,14,20,11,'hull')+key(0)
    b = box(7,0,0,14,20,11,'hull')-key(0,True)
    save('test_tab',a,'test',[(0,-170,0,0)])
    save('test_socket',b,'test',[(0,-170,0,0)])
    pack('00_joint_test',[('test_tab',0,0),('test_socket',33,0)])


if __name__=='__main__':
    coupon()
    destroyer()
    submarine()
    assert Counter(b['name'] for p in plates.values() for b in p['pieces'])==Counter(r['part'] for r in poses)
    kit = dict(units='mm',scale_denominator=SCALE,parts=parts,instances=poses,palette=COLORS,
               deck_mounts=[],references_mm=dict(dd=[DD,DB],ss=[SS,SB]))
    for name,data in [('layout',kit),('plates',plates)]:
        (ROOT/f'models/{name}.json').write_text(json.dumps(data,indent=1)+'\n')
