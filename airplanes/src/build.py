"""Fleet-scale display models. X goes aft, Y out along the wing, Z up (mm)."""
import json
import struct
from pathlib import Path

import numpy as np
from manifold3d import Manifold as M, Mesh64, OpType

ROOT = Path(__file__).resolve().parents[1]
SCALE = 608 * 12 / 28
FOOT = 304.8 / SCALE
PALETTE = dict(alloy='bcc8ce', steel='8595a1', red='bd342b', navy='173f63', sea='396788',
               gold='ffb926', olive='696f4c', sage='91957a', white='f8f3dc', charcoal='25303b',
               glass='173748', blue='316488', copper='8c5437', teal='267475')
colors = {}
parts = {}


def paint(solid, color):
    solid = solid.as_original()
    colors[solid.original_id()] = color
    return solid


def loft(rings, color, foil=False):
    """Join cyclic sections. Winding follows the right hand rule along the axis."""
    n = len(rings[0])
    pts = np.array(rings, dtype=float).reshape(-1, 3)
    triangles = []
    for i in range(len(rings)-1):
        for j in range(n):
            a, b = i*n+j, i*n+(j+1)%n
            triangles.extend([(a,b,b+n), (a,b+n,a+n)])
    end = len(pts)-n
    # Place the fan center directly below the concave hinge on airfoil tips.
    def center(ring):
        return (ring[7]+ring[14]*.56+ring[13]*.44)/2 if foil else ring.mean(0)
    pts = np.vstack([pts, center(pts[:n]), center(pts[-n:])])
    for j in range(n):
        k = (j+1)%n
        triangles.extend([(end+n,k,j), (end+n+1,end+j,end+k)])
    solid = M(Mesh64(pts, np.asarray(triangles, dtype=np.uint64)))
    assert solid.volume() > 0, solid.status()
    return paint(solid, color)


def body(stations, color, y=0, power=1):
    """Each section specifies X, half beam, keel height and crown height."""
    angles = np.arange(40)*np.pi/20
    def curve(v):
        return np.sign(v)*np.abs(v)**power
    return loft([[(x,y+r*c,(lo+hi)/2+(hi-lo)*s/2)
                  for c,s in zip(curve(np.cos(angles)),curve(np.sin(angles)))]
                 for x,r,lo,hi in stations], color)


def wing(stations, color, fin=False, y0=0):
    """Span, leading and trailing edges, reference height and section depth.
    The shallow valley in the upper surface marks the control surface hinge.
    For fins the span axis becomes Z and the thickness axis becomes Y.
    """
    profile = [(0,0),(.021,.27),(.09,.43),(.24,.54),(.4,.56),(.6,.51),
               (.70,.47),(.735,.34),(.766,.32),(.80,.44),(.964,.35),(1,.26),
               (1,-.24),(.96,-.31),(.6,-.39),(.25,-.44),(.08,-.36),(.02,-.22)]
    rings = []
    for span,le,te,z,t in stations:
        ring = [(le+(te-le)*u,span,z+t*v) for u,v in profile]
        if fin:
            ring = [(x,y0-w,s) for x,s,w in ring]
        rings.append(ring)
    if not fin:
        rings = [[(x,-s,w) for x,s,w in ring] for ring in rings[:0:-1]] + rings
    return loft(rings,color,foil=True)


def join(*items):
    return M.batch_boolean(items, OpType.Add)


def canopy(stations, frames, trim):
    """Add raised transverse hoops which follow the canopy section."""
    hoops = []
    for x in frames:
        r,lo,hi = [np.interp(x,*[np.array(stations)[:,i] for i in (0,j)]) for j in (1,2,3)]
        hoops.append(body([(x+d,r+e,lo,hi+e) for d,e in
                           [(-.35,.06),(-.22,.23),(.22,.23),(.35,.06)]],trim,power=.83))
    return join(body(stations,'glass',power=.83),*hoops)


def radial(x,y,z,r,length,color,lip):
    def lathe(rows, paint_color):
        return body([(x+a,r*b,z-r*b,z+r*b) for a,b in rows],paint_color,y)
    return join(lathe([(0,.16),(.25,.27),(1.8,.33)],'steel'),
                lathe([(1.15,.72),(1.44,.88),(2.2,.93)],'charcoal'),
                lathe([(1.32,.83),(1.6,.95),(2.05,1),(2.6,1)],lip),
                lathe([(2.48,.98),(2.7,1),(length-.86,1),(length,.94)],color),
                lathe([(length-.62,.95),(length-.47,1.03),(length,1.03)],'steel'))


def mustang():
    length,span = (32+3/12)*FOOT,37*FOOT
    return length,span,join(
        body([(0,.32,2.72,3.36),(.45,1.12,1.92,4.16),(1.5,1.87,1.17,4.91),
              (2.9,2.17,.87,5.21),(3.3,2.16,.88,5.2)],'red'),
        body([(3.1,2.04,.99,5.08),(3.5,2.22,.69,5.46),(6,2.41,.28,5.83),
              (11,2.6,-.34,6.15),(15,2.76,-.53,6.43),(19,2.46,-.34,6.18),
              (22,2.08,.36,5.72),(28,1.52,1.52,5.2),(33,1.05,2.27,4.86),
              (36.4,.74,2.7,4.43),(37.45,.4,3.26,3.97)],'alloy',power=.82),
        body([(3.36,1.04,4.54,5.61),(8,1.62,4.87,6.15),(13.15,1.73,5.1,6.54),
              (15,1.6,5.2,6.55)],'olive'),
        body([(4.6,2.48,3.62,4.31),(5,2.72,3.43,4.5),(10.4,2.84,3.64,4.67),
              (11.1,2.63,3.92,4.48)],'copper',power=.62),
        body([(15,1.91,-.7,1.35),(16.2,2.33,-1,1.7),(20.6,2.06,-.66,2.09),
              (24.44,1.27,1.07,2.4)],'steel',power=.65),
        canopy([(12.8,1.5,4.6,6.42),(15.05,1.9,4.51,8.2),(16.8,2,4.46,8.65),
                (18.8,1.86,4.52,8.44),(21.3,1.5,4.61,7.13),(23.5,.86,4.64,5.6)],
               [15.16],'alloy'),
        wing([(0,9.43,21.5,1.08,2.61),(4.1,9.68,20.64,1.08,2.57),
              (5.36,10.61,20.26,1.17,2.5),(18.8,12.06,18.92,2.21,1.9),
              (20.9,12.4,18.5,2.38,1.8),(21.48,13.07,17.73,2.42,1.72),
              (span/2,13.86,16.53,2.43,1.67)],'alloy'),
        wing([(0,29.72,36.6,3.46,1.97),(7.4,31.9,35.62,3.59,1.64),
              (7.91,32.34,35.03,3.59,1.55),(8.1,33,34.4,3.59,1.5)],'red'),
        wing([(3.44,26.83,37.35,0,2.06),(4.7,27.72,length,0,1.9),
              (5.77,31.03,length,0,1.8),(9.77,33.41,37.31,0,1.58),
              (10.32,33.95,36.97,0,1.5),(10.45,34.65,36.37,0,1.46)],'red',True))


def corsair():
    length,span = (33+8/12)*FOOT,41*FOOT
    return length,span,join(
        radial(0,0,3.86,3.55,8.7,'navy','gold'),
        body([(7.1,3.22,.57,7.1),(10.7,3.38,.26,7.51),(16,3.35,-.65,7.84),
              (20.74,2.95,-.45,7.68),(24,2.54,.21,7.26),(29,1.88,1.47,6.43),
              (35,1.12,2.97,5.39),(38.9,.54,3.56,4.73)],'navy'),
        canopy([(16.36,1.58,5.7,7.63),(18.4,2,5.69,9.48),(20.17,2.12,5.8,9.94),
                (21.55,2,5.6,9.78),(23.95,1.72,5.6,8.04),(25.6,1.04,5.5,6.7)],
               [18.56,22.96],'sea'),
        wing([(0,9.3,21.8,3.57,3.04),(3,9.26,21.53,3.13,2.94),
              (7.02,9.42,21.26,1.19,2.8),(8.24,9.51,21.12,1.18,2.78),
              (11.3,10.06,20.66,1.93,2.6),(20.71,11.78,19.17,4.18,2.04),
              (22.62,12.49,18.6,4.56,1.91),(23.62,13.68,17.96,4.74,1.8),
              (span/2,14.89,16.74,4.8,1.71)],'navy'),
        wing([(0,30.6,38.43,4.32,2.11),(6.4,32.3,37.39,4.4,1.81),
              (8.52,33.51,36.81,4.42,1.65),(9.08,34.72,35.87,4.44,1.57)],'navy'),
        wing([(3.52,30.17,38.46,0,2.22),(5.34,31.52,length,0,2.05),
              (8,32.98,39.2,0,1.83),(10.45,34.21,38.34,0,1.7),
              (11.18,34.78,37.76,0,1.62),(11.51,35.76,36.94,0,1.54)],'sea',True))


def lightning():
    length,span = (37+10/12)*FOOT,52*FOOT
    y = 9.34
    boom = join(
        body([(0,.37,2.91,3.65),(.41,1.03,2.25,4.31),(1.66,1.88,1.4,5.16),
              (3.88,2.28,1,5.56)],'gold',y),
        body([(3.62,2.13,1.15,5.41),(4.23,2.31,.53,5.78),(8,2.54,-.47,6.12),
              (13,2.66,-.69,6.41),(18.36,2.34,-.49,5.84),(24,1.88,.39,5.08),
              (30,1.55,1.31,4.9),(39.9,.97,2.95,4.91),(43.4,.69,3.41,4.51)],
             'alloy',y,power=.88),
        body([(4.15,1.72,.13,2.53),(5,2.03,-.26,2.72),(8,2.1,-.42,2.62)],'steel',y,.68),
        body([(18.05,1.28,4.63,6.1),(20.6,1.47,4.28,6.23),(23.56,1.1,4.24,6.1),
              (26.11,.81,4.09,5.31)],'charcoal',y),
        paint(M.cylinder(1.44,1.17,1.12,28).translate((21.81,y,5.14)),'copper'),
        body([(25.74,2.11,1.65,4.17),(26.45,2.39,1.42,4.41),(29.6,2.31,1.63,4.55),
              (33.26,1.26,2.49,4.38)],'steel',y,.69),
        wing([(0,40.04,42.34,0,1.53),(.8,39.49,43.12,0,1.66),
              (3.58,37.4,length,0,1.97),(5.53,37.93,44.13,0,1.93),
              (8.55,39.24,43.25,0,1.66),(9.41,40.21,42.53,0,1.56),
              (9.57,40.91,41.89,0,1.51)],'blue',True,y))
    return length,span,join(
        boom,boom.mirror((0,1,0)),
        body([(2.22,.51,2.7,4.11),(3.92,1.54,1.6,5.14),(7,2.31,.44,6.03),
              (11,2.7,-.61,6.91),(15,2.66,-.77,7.11),(18.31,2.22,-.13,6.4),
              (21.43,1.48,1.24,5.33),(24.22,.59,2.72,4.08)],'alloy'),
        canopy([(8,1.28,4.59,6.16),(10.61,1.9,4.82,8.4),(12.48,2.08,4.44,9.1),
                (15.1,2.07,4.16,9.12),(18,1.85,4.45,8.2),(21.82,.87,3.2,5.08)],
               [11.25,15.42,18.25],'steel'),
        wing([(0,9.49,21.92,3.43,2.86),(9.3,10.43,20.94,3.43,2.78),
              (27.6,13.5,19.18,5.33,1.92),(29.3,14.23,18.84,5.53,1.81),
              (30,15,18.23,5.61,1.74),(span/2,15.95,17.44,5.65,1.69)],'alloy'),
        wing([(0,37.73,43.17,4.49,1.98),(9.34,37.88,43.11,4.49,1.91),
              (12.73,38.53,42.8,4.49,1.73),(13.38,39.29,42.21,4.49,1.63),
              (13.71,40.1,41.33,4.49,1.53)],'alloy'))


def fortress():
    length,span = (74+4/12)*FOOT,(103+9/12)*FOOT
    engines = []
    for x,y,z in [(10.7,13.57,5.11),(13.84,28.3,6.19)]:
        # Let the inboard nacelles land on the bed alongside the fuselage.
        low = -.48 if y<20 else z-4.3
        engine = join(
            radial(x,y,z,3.49,7.74,'olive','red'),
            body([(x+6.6,3.02,z-3.01,z+3.05),(x+9,3.32,low+.7,z+3.31),
                  (x+14.44,3.23,low,z+3.47),(x+19,2.68,z-3.26,z+2.94),
                  (x+24,1.38,z-1.58,z+1.48)],'olive',y))
        engines.extend([engine,engine.mirror((0,1,0))])
    return length,span,join(
        *engines,
        # Paired raised waist and cheek windows and a ring on the glazed nose.
        body([(51.96,4.11,4.01,6.69),(52.44,4.43,3.94,6.89),
              (55.83,4.18,4.36,7.1),(56.29,3.84,4.45,6.86)],'glass',power=.48),
        body([(6.17,3.84,3.86,6.19),(6.65,4.25,3.69,6.4),
              (9.3,4.3,3.95,6.61),(9.73,4.02,4.1,6.42)],'glass',power=.63),
        body([(2.07,3,1.59,7.08),(2.22,3.27,1.23,7.38),
              (2.72,3.39,1.17,7.47),(2.89,3.15,1.49,7.2)],'sage'),
        body([(0,.74,3.43,5.11),(.62,2.03,2.32,6.27),(1.87,2.97,1.54,7.1),
              (5.38,3.67,1.09,7.76)],'glass'),
        body([(4.49,3.62,.9,7.78),(10,4.12,.14,8.49),(15,4.51,-.54,9.21),
              (22,4.62,-.74,10.53),(36,4.62,-.76,10.43),(45,4.44,-.46,10.3),
              (53,3.95,.54,9.96),(65,3,2.36,9.32),(79,1.94,4.08,8.7),
              (83.8,1.63,4.56,8.5),(length,1.02,5.32,7.41)],'olive'),
        body([(3,1.68,.44,2.23),(4.12,2.21,-.37,2.38),(7,2.17,-.49,2.37),
              (8.55,1.48,.24,2.22)],'sage',power=.57),
        canopy([(10.33,2.91,4.94,8.15),(13.93,3.6,5.3,11.17),
                (16.58,3.59,5.18,11.39),(20.3,3.05,5.09,10.8),
                (23,2.29,5.1,10.27)],[14.11,17.44],'olive'),
        body([(17.57,3.52,5.1,11.41),(20.4,3.61,5.4,11.32),
              (25.62,3.36,5.78,10.63),(29.33,2.11,5.65,10.18)],'olive'),
        paint(M.cylinder(1.24,2.89,2.79,36).translate((22.48,0,10.52)),'sage'),
        paint(M.sphere(2.66,40).scale((1,1,.86)).translate((22.48,0,11.2)),'glass'),
        body([(43,1.24,9.53,10.53),(44.88,1.93,8.91,11.34),(46.2,1.86,9.02,11.4),
              (47.44,1.28,9.25,10.38)],'glass'),
        body([(80.21,1.58,5.89,8.41),(82.31,1.72,6.53,9.46),(84.8,1.37,6.24,9.16),
              (86.32,.87,5.99,7.48)],'glass',power=.72),
        wing([(0,16.55,41.6,5.07,4.97),(13.45,17.58,40.66,5.44,4.86),
              (28,20.41,39.51,6.55,4.06),(51.92,25.5,37.84,8.65,2.71),
              (56.33,26.64,37.25,9.02,2.48),(59.12,28.22,36.36,9.27,2.33),
              (60.29,29.8,35.08,9.38,2.22),(span/2,31.52,33.46,9.4,2.16)],'olive'),
        wing([(0,67.11,83.13,6.56,3.08),(16.75,72.23,82.35,6.63,2.32),
              (21.04,73.8,81.54,6.68,2.08),(23.01,75.26,80.44,6.71,1.94),
              (23.74,76.77,78.97,6.74,1.84)],'olive'),
        wing([(6.11,51.74,83.18,0,3.36),(9.32,53.56,83.48,0,3.18),
              (10.78,61.65,83.62,0,2.82),(12.37,65.69,83.51,0,2.64),
              (18.38,70.1,82.98,0,2.21),(21.03,72.01,81.96,0,2.01),
              (22.16,73.62,80.48,0,1.88),(22.61,75.59,78.84,0,1.81)],'olive',True))


def write_stl(path, faces):
    normals = np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
    normals /= np.linalg.norm(normals,axis=1)[:,None]
    assert np.isfinite(normals).all()
    with path.open('wb') as f:
        f.write(('Chooch / mm / '+path.stem).encode().ljust(80,b' '))
        f.write(struct.pack('<I',len(faces)))
        for normal,triangle in zip(normals,faces):
            f.write(struct.pack('<12fH',*normal,*triangle.ravel(),0))


def export(design, x, y):
    length,span,solid = design()
    # A single planar cut gives each aircraft a stable belly contact.
    solid = (solid - paint(M.cube((200,200,20)).translate((-50,-100,-20)),'steel')).simplify(.005)
    assert len(solid.decompose())==1 and solid.volume()>0
    mesh = solid.to_mesh()
    faces = mesh.vert_properties[mesh.tri_verts,:3].copy()
    faces[:,:,2][faces[:,:,2]<.006] = 0
    faces[:,:,0][faces[:,:,0]<.006] = 0
    faces[:,:,0][faces[:,:,0]>length-.006] = length
    faces = faces.astype(float).round(5).astype(np.float32)
    dims = np.ptp(faces.reshape(-1,3),axis=0)
    assert np.allclose(dims[:2],[length,span]) and faces[:,:,2].min()==0
    name = design.__name__
    path = ROOT/'parts'/(name+'.stl')
    write_stl(path,faces)
    runs = [[int(a//3),int(b//3),colors[int(i)]] for a,b,i in
            zip(mesh.run_index,mesh.run_index[1:],mesh.run_original_id) if b>a]
    parts[name] = dict(file='parts/'+path.name, dimensions_mm=dims.tolist(),
                       materials=runs,offset_mm=[x,y,0])
    print(name,dims,len(faces))
    return faces+np.array([x,y,0],dtype='f')


if __name__ == '__main__':
    plate = np.concatenate([export(fortress,0,0),export(lightning,101,53),
                            export(mustang,101,-10),export(corsair,101,-65)])
    write_stl(ROOT/'four_planes.stl',plate)
    layout = dict(units='mm', scale_denominator=SCALE, parts=parts, palette=PALETTE,
                  plate=dict(file='four_planes.stl',dimensions_mm=np.ptp(plate.reshape(-1,3),axis=0).tolist()),
                  deck_mounts=[])
    (ROOT/'models/layout.json').write_text(json.dumps(layout,indent=1)+'\n')
