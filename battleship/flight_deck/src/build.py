"""Chooch • Flight deck detail set. Run from Blender in background mode."""
import json
import sys
from math import radians, sin, cos, pi
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent
sys.path.insert(0, str(BASE / 'src'))
from geometry import box, cylinder, union, cut, loft, shift, finalize, apply_transform, export_stl
from studio import material

bpy.ops.wm.open_mainfile(filepath=str(BASE / 'models/battleship.blend'))
scene = bpy.context.scene
# Keep the single assembled scene. The old exploded view is for the base kit only.
for other in list(bpy.data.scenes):
    if other != scene:
        bpy.data.scenes.remove(other)
scene.name = 'Chooch | Aviation refit'
layout = json.loads((BASE / 'models/layout.json').read_text())
assert layout['version'] == '0.2' and layout['parameters']['main_stations_mm'][-1] == 575
gray = bpy.data.materials['Paint - warm naval gray']
light = bpy.data.materials['Paint - lighter horizontal armor']
iron = bpy.data.materials['Gunmetal and painted recesses']
sea = material('Scout | ocean blue', (.055, .145, .23), .15)
glass = material('Greenhouse | smoked glass', (.012, .045, .057), .4, .19)
ivory = material('Identification | linen', (.82, .77, .62))
red = material('Identification | oxide', (.59, .065, .03))
ochre = material('Rescue | ochre', (.85, .45, .075))
teak = material('Oiled teak', (.34, .145, .047))
parts, instances, mounts = {}, [], []
masters = bpy.data.collections.new('REFIT | print masters in mm')
scene.collection.children.link(masters)
groups = {}
for group in ['Scout', 'Salvage crane', 'Motor launch', 'Ship fittings']:
    groups[group] = bpy.data.collections.new('REFIT | ' + group)
    scene.collection.children.link(groups[group])


def prism(points, low, high, mat):
    """Solid XY outline, CCW or CW. Also used for the open truss cutters."""
    if sum(x*v-y*u for (x,y),(u,v) in zip(points, points[1:]+points[:1])) < 0:
        points = points[::-1]
    n = len(points)
    faces = [tuple(reversed(range(n))), tuple(range(n,2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append((i,j,j+n,i+n))
    mesh = bpy.data.meshes.new('Profile')
    mesh.from_pydata([(x,y,z) for z in (low,high) for x,y in points], [], faces)
    mesh.update()
    ob = bpy.data.objects.new('Solid', mesh)
    scene.collection.objects.link(ob)
    mesh.materials.append(mat)
    return ob


def spin(ob, deg, pos):
    ob.rotation_euler = [radians(v) for v in deg]
    ob.location = pos
    apply_transform(ob)
    # Eliminate trigonometric roundoff at right-angle, coplanar seams.
    for v in ob.data.vertices:
        v.co = [round(c,5) for c in v.co]
    ob.data.update()
    return ob


def register(name, ob, group):
    # Remove collinear Boolean seams before triangulating flat print surfaces.
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=.0005, verts=list(bm.verts),
                             edges=list(bm.edges), delimit={'MATERIAL'})
    bm.to_mesh(ob.data)
    bm.free()
    finalize(ob)
    ob.name = 'REFIT master ' + name
    for col in list(ob.users_collection):
        col.objects.unlink(ob)
    masters.objects.link(ob)
    ob.hide_render = True
    ob.hide_set(True)
    path = ROOT / 'parts' / (name + '.stl')
    export_stl(ob, path)
    with path.open('r+b') as f:
        f.write(('Chooch | Aviation refit | mm | ' + name).encode().ljust(80, b' '))
    dims = [round(max(v.co[i] for v in ob.data.vertices) - min(v.co[i] for v in ob.data.vertices),4)
            for i in range(3)]
    parts[name] = dict(file=str(path.relative_to(ROOT)), dimensions_mm=dims, group=group, quantity=0)
    print(name, dims, flush=True)


def place(name, pos, angles=(0,0,0), deck=False):
    part = parts[name]
    part['quantity'] += 1
    ob = bpy.data.objects.new(f"Refit {name} {part['quantity']}", bpy.data.objects['REFIT master '+name].data)
    groups[part['group']].objects.link(ob)
    ob.location = pos
    ob.rotation_euler = [radians(v) for v in angles]
    ob['part'] = name
    ob['print_file'] = part['file']
    instances.append(dict(id=ob.name, part=name, position_mm=pos, rotation_deg=angles, deck_mounted=deck))
    if deck:
        bpy.context.view_layer.update()
        vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
        assert abs(min(v.z for v in vs)) < .001
        base = [p for p in vs if abs(p.z)<.001]
        bounds = [fn(p[i] for p in base) for fn in (min,max) for i in (0,1)]
        mounts.append(dict(id=ob.name, footprint_mm=bounds))


def scout():
    group = 'Scout'
    # The runway prints upside down. Four braces straddle the original roof hatch.
    ob = loft([(70,16,0,2),(70,16,2.4,2)], gray)
    for i in range(9):
        x = -28 + 7*i
        s = (-1)**i
        cut(ob, prism([(x-5.25,5*s),(x+5.25,5*s),(x,-5*s)],-1,3,iron))
    for x in (-17,17):
        union(ob, box((4,15,7.6),(x,0,5.2),iron))
        cut(ob, box((6,8,3.8),(x,0,5.8),gray))
        union(ob, box((6,16,1.6),(x,0,8.6),gray))
    register('launch_track', ob, group)
    place('launch_track',(575,0,38.7),(180,0,0))

    # Narrow flat keels, stepped chines, swept bows and solid saddle struts.
    ob = loft([(34,3.6,0,1.3),(37,5,1.6,2),(39,5,3.7,2),(37,3.6,4.5,1.5)], light)
    for v in ob.data.vertices:
        if v.co.x>0:
            v.co.x += v.co.z*.72
    for x in (0,10):
        union(ob, shift(loft([(5,3.4,4,0.6),(3,2.8,7.8,0.5)], sea), (x,0,0)))
    register('pontoon',ob,group)
    for s in (-1,1):
        place('pontoon',(575,s*6,38.7))

    # A low wing and the belly share a printing datum. Nose points to +X (stern).
    wing = [(-3,0),(-2,12),(1,32),(2.4,35),(4,36),(9,36),(11,34),(14,9),(14,0)]
    def mirror(outline):
        return outline + [(x,-y) for x,y in outline[-2:0:-1]]
    ob = prism(mirror(wing),0,2.2,sea)
    tail = [(-26,0),(-26,11),(-25,13),(-21,13),(-16,3),(-16,0)]
    union(ob, prism(mirror(tail),0,1.8,sea))
    body = [(-27,0),(-26,1.6),(-18,2),(-5,3.6),(6,4.4),(13.85,3.1),(13.85,0)]
    fuselage = prism(mirror(body),0,7.8,sea)
    cut(fuselage, spin(prism([(-30,3.1),(-3,8.1),(-3,12),(-30,12)],-7,7,sea),(90,0,0),(0,0,0)))
    union(ob, fuselage)
    fin = [(-26,2),(-26,10.6),(-25,11.6),(-22,11.6),(-15,3)]
    union(ob, spin(prism(fin,-1.1,1.1,ochre),(90,0,0),(0,0,0)))
    # Faceted radial cowl with a flat, printable chin and a flat propeller seat.
    cowl = [(-3.4,0),(-5,1.6),(-5,6.6),(-3.3,8.4),(3.3,8.4),(5,6.6),(5,1.6),(3.4,0)]
    union(ob, spin(prism(cowl,13.5,20,iron),(90,0,90),(0,0,0)))
    union(ob, cylinder(7.4,1.6,(20.4,0,4.2),gray,'X'))
    # Glazed cockpit with three frames and windscreen.
    canopy = [(-9,6.3),(-5,10),(-2,10.8),(7,10.8),(11,7.5),(11,6.3)]
    union(ob,spin(prism(canopy,-2.95,2.95,glass),(90,0,0),(0,0,0)))
    for x in (-2,2.5,7):
        union(ob,box((1,6.4,3.9),(x,0,9.25),light,.18))
    for s in (-1,1):
        # Aileron seam and two-colour roundels, all true relief.
        line = [(1.1,14),(2,14),(4.5,32),(3.6,32)]
        cut(ob,prism([(x,s*y) for x,y in line],1.4,3,iron))
        union(ob,cylinder(7,1,(7.6,s*25,2.5),ivory),
              cylinder(3.6,1,(7.6,s*25,3.3),red))
        union(ob,box((1.4,4,1.1),(-23,s*9,2.05),ivory))
    register('scout',ob,group)
    place('scout',(575,0,46.5))

    blade = [(-1,0),(-1.6,6),(-1.2,8),(.6,8),(1.35,6),(1,0)]
    ob = prism(blade[:-1]+[(-x,-y) for x,y in blade[:-1]],0,1.6,iron)
    union(ob,loft([(3.8,3.8,1.2,0),(3.8,3.8,2,0),(2.4,2.4,3.2,0)],ochre,ellipse=True))
    register('propeller',spin(ob,(0,0,62),(0,0,0)),group)
    place('propeller',(596.2,0,50.7),(0,90,0))


def crane():
    group = 'Salvage crane'
    ob = loft([(17,17,0,0),(17,17,2,0),(13,13,3.8,0),(11,11,10,0),
               (14,14,11.5,0),(14,14,13.5,0)],gray,ellipse=True)
    union(ob,box((15,11,2.5),(0,0,14.25),light,.4))
    for a in range(0,360,45):
        r = radians(a)
        union(ob,cylinder(1.6,1.3,(7.2*cos(r),7.2*sin(r),2.25),iron,vertices=16))
    register('crane_base',ob,group)
    place('crane_base',(519,-39,0),deck=True)

    # Side plate on bed. Height in service is local Y, thickness extends inboard.
    profile = [(-7,0),(7,0),(7,7),(49,32),(49,36),(45,37),(-6,16),(-7,12)]
    ob = prism(profile,0,4.4,gray)
    for i in range(6):
        x = 4+i*6
        def lower(u):
            return 7 + (u-7)*25/42 + 2.1
        def upper(u):
            return 16 + (u+6)*21/51 - 1.85
        a,b = (lower,upper) if i%2==0 else (upper,lower)
        cut(ob,prism([(x-4,a(x-4)),(x+4,a(x+4)),(x,b(x))],-1,6,iron))
    # Two falls to a pierced block. Broad roots stand in for cable at toy scale.
    for x in (45,48):
        union(ob,box((1.6,14,2.5),(x,26,1.25),iron))
    union(ob,cylinder(6.4,3.6,(46.5,19,1.8),ochre))
    cut(ob,cylinder(2.6,6,(46.5,19,2),iron))
    for x,y,d in [(-1,7,10),(46.5,34.5,6.4)]:
        union(ob,cylinder(d,5.5,(x,y,2.75),iron),
              cylinder(d*.62,1.7,(x,y,5.7),light),
              cylinder(2,1.4,(x,y,6.7),iron))
    register('recovery_jib',ob,group)
    place('recovery_jib',(519,-36.8,15.5),(90,0,0))


def launch():
    group = 'Motor launch'
    # Solid waterline model with a recessed cockpit and a separate deck cabin.
    def hull(z, length, width, mat):
        l,w = length/2,width/2
        pts = [(-l,0),(-l+.9,w*.32),(-l+6,w*.78),(-l+14,w),(l-2,w*.92),(l,w*.68),(l,0)]
        return prism(pts+[(x,-y) for x,y in pts[-2:0:-1]],*z,mat)
    ob = hull((0,4.4),45,13,sea)
    union(ob,hull((4,5.6),46,14,ivory),hull((5.4,6.4),44,12,teak))
    cut(ob,box((13,8,4),(13,0,6),iron,.6))
    for x in (10,16):
        union(ob,box((2,8.8,1.8),(x,0,4.5),teak,.25))
    union(ob,box((4,4,1.5),(-16,0,6.8),light,.4))
    register('launch_hull',ob,group)
    place('launch_hull',(526,39,0),deck=True)
    ob = loft([(15,9,0,1.6),(15,9,5.8,1.6),(17,11,6.8,2),(17,11,8,2)],ivory)
    for s in (-1,1):
        for x in (-4,0,4):
            cut(ob,box((2.6,2,2.6),(x,s*4.4,3.8),glass,.25))
        cut(ob,box((2,2.3,2.6),(-7.5,s*1.65,3.8),glass,.25))
    union(ob,cylinder(3,2.2,(3,0,8.8),ochre))
    register('launch_cabin',ob,group)
    place('launch_cabin',(523,39,6.4))


def fittings():
    group = 'Ship fittings'
    # Open slatted Carley-style floats on twin runners with four lashings.
    ob = loft([(24,12,0,4),(25,13,1,4.5),(25,13,3.2,4.5),(23,11,4.2,3.5)],ochre)
    cut(ob,loft([(17,5,-1,1.7),(17,5,5,1.7)],iron))
    for x in (-5.4,-2.7,0,2.7,5.4):
        union(ob,box((1.5,6,1.6),(x,0,.8),teak))
    for x in (-7.25,7.25):
        for s in (-1,1):
            union(ob,box((1.6,3.8,4.8),(x,s*5.1,2.4),gray,.3))
    register('rescue_float',ob,group)
    for s in (-1,1):
        for x in (317,385):
            place('rescue_float',(x,s*45,0),deck=True)

    # Oval open spark screen, flat lower face follows both 31 x 26 mm rims.
    ob = loft([(31,26,0,0),(31,26,1.8,0)],iron,ellipse=True)
    cutter = loft([(27,22,-1,0),(27,22,3,0)],iron,ellipse=True)
    for x in (-10,-5,0,5,10):
        cut(cutter,box((1.4,30,6),(x,0,1)))
    cut(cutter,box((32,1.6,6),(0,0,1)))
    # Cut the slots in one operation, add the transverse tie above the screen.
    cut(ob,cutter)
    union(ob,box((29,1.4,1.3),(0,0,2.05),gray,.15))
    register('spark_screen',ob,group)
    for x in (365,417):
        place('spark_screen',(x,0,59))

    # Swept breakwater with buttresses on its aft face.
    edge = [(0,0)]
    for y in (4,13,22,27):
        for offset, depth in [(-.8,0),(-.8,3),(.8,3),(.8,0)]:
            edge.append(((y+offset)*6/29+depth, y+offset))
    edge.append((6,29))
    profile = [(-2,0),(4,29)] + edge[::-1] + [(x,-y) for x,y in edge[1:]] + [(4,-29)]
    ob = prism(profile,0,6.5,gray)
    for v in ob.data.vertices:
        if v.co.z>6 and v.co.x>abs(v.co.y)*6/29+2:
            v.co.x -= 2.35
    register('breakwater',ob,group)
    place('breakwater',(81,0,0),deck=True)

    ob = loft([(10,6.8,0,0),(10,6.8,1.4,0),(8,5.8,2.2,0)],iron,ellipse=True)
    cut(ob,loft([(5,3,-1,0),(5,3,3,0)],gray,ellipse=True))
    register('hawse_lip',ob,group)
    for s in (-1,1):
        place('hawse_lip',(33.3,s*4,0),deck=True)


scout()
crane()
launch()
fittings()
scene.camera = bpy.data.objects['CAM stern_three_quarter']
(ROOT/'models/layout.json').write_text(json.dumps(dict(units='mm', hull=layout['hull'], parts=parts,
    instances=instances, deck_mounts=mounts),indent=2)+'\n')
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'models/refit.blend'),compress=True)
