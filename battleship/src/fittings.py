"""Selected reusable deck fittings and explicit hybrid fabrication geometry."""
import math,bpy
from geometry import box,cylinder,loft,union,cut,shift,rod_between,apply_transform

def build_fittings(P,gray,edge,dark,brass,canvas,register,place,metal,mounts,fabrication):
    gap=P['diametral_clearance_mm'];socket=P['metal_socket_diameter_mm'];rod_d=P['metal_rod_diameter_mm']
    def pin_cut(ob,x,y,z,h,d=socket):return cut(ob,cylinder(d,h,(x,y,z),dark,vertices=32))
    def fabric(name,a,b,d=rod_d,stock='brass rod'):
        rod_between(name,a,b,d,dark if 'thread' in stock else brass,metal)
        length=math.dist(a,b)
        fabrication.append(dict(id=name,stock=stock,diameter_mm=d,length_mm=round(length,3),start_mm=list(a),end_mm=list(b)))

    ob=box((22,14,2),(0,0,1),gray,.6)
    for y in [-4.2,4.2]:union(ob,box((5,2.4,6),(0,y,4),gray,.4))
    union(ob,cylinder(6,14,(0,0,7),dark,'Y'))
    for y in [-6,6]:union(ob,cylinder(8,1.6,(0,y,7),gray,'Y'))
    union(ob,box((7,8,4),(6,0,3),edge,.8))
    register('anchor_windlass',ob,'deck_fittings',notes='Localized supports beneath horizontal drum; 2 mm plate on bed.')
    place('anchor_windlass','Anchor windlass',(67,0,0),deck=True)

    ob=box((13,8,1.6),(0,0,.8),gray,.4)
    for x in [-3.5,3.5]:
        union(ob,cylinder(3.6,5,(x,0,3.5),gray,vertices=32),cylinder(5,1.4,(x,0,6),edge,vertices=32))
    register('bollard_pair',ob,'deck_fittings')
    for x in [43,652]:
        for side in [-1,1]:place('bollard_pair',f'Bollards {x} {side}',(x,side*(13 if x==43 else 15),0),deck=True)

    ob=box((14,7,1.6),(0,0,.8),gray,.4)
    union(ob,box((4,3,4),(0,0,3.2),gray,.5),box((12,2.5,1.8),(0,0,5.6),edge,.6))
    register('mooring_cleat',ob,'deck_fittings',notes='Small horn overhangs; inspect bridging.')
    for x in [102,611]:
        for side in [-1,1]:place('mooring_cleat',f'Cleat {x} {side}',(x,side*30,0),deck=True)

    ob=box((12,10,1.4),(0,0,.7),gray,.5)
    union(ob,box((10,8,1.4),(0,0,1.8),edge,.5))
    for y in [-2.5,2.5]:union(ob,box((1.6,1.8,1),(4.5,y,2.2),dark,.15))
    union(ob,box((3.6,1.0,.9),(0,0,2.7),dark,.15))
    register('deck_hatch',ob,'deck_fittings')
    for x,y in [(95,0),(193,32),(193,-32),(514,0),(620,0)]:place('deck_hatch',f'Hatch {x} {y}',(x,y,0),deck=True)

    ob=loft([(11,11,0,0),(11,11,2,0),(6.4,6.4,4,0),(6.4,6.4,10,0),(10,10,11,0),(10,10,13,0)],gray,ellipse=True,n=40)
    # Side-facing cowl recess is blind, leaving >1.2 mm back wall.
    cut(ob,cylinder(5.2,4.5,(-3.5,0,10),dark,'X',vertices=32))
    register('cowl_ventilator',ob,'deck_fittings')
    for x in [104,525]:
        for side in [-1,1]:place('cowl_ventilator',f'Ventilator {x} {side}',(x,side*21,0),deck=True)

    ob=box((20,12,2),(0,0,1),gray,.5)
    union(ob,loft([(18,10,1.8,1),(18,10,4,1),(12,10,7,1)],edge))
    for x in [-5,0,5]:
        for side in [-1,1]:cut(ob,box((3,2.4,2),(x,side*4.5,4.7),dark,.15))
    register('skylight',ob,'deck_fittings')
    place('skylight','Aft machinery skylight',(530,0,0),deck=True)

    ob=box((14,7,9),(0,0,4.5),gray,.6)
    cut(ob,box((.8,1.5,6),(0,-3.5,4.7),dark,.1))
    for x in [-1.6,1.6]:union(ob,box((.8,.8,1.2),(x,-3.6,4.5),dark,.12))
    register('storage_locker',ob,'deck_fittings')
    for x in [348,434]:
        for side in [-1,1]:place('storage_locker',f'Locker {x} {side}',(x,side*45,0),deck=True)

    ob=box((13,10,1.6),(0,0,.8),gray,.4)
    for y in [-3.5,3.5]:union(ob,box((3,1.8,6),(0,y,3.7),gray,.2))
    union(ob,cylinder(6,8,(0,0,5),dark,'Y',vertices=32))
    for y in [-3.7,3.7]:union(ob,cylinder(9,1.3,(0,y,5),gray,'Y',vertices=32))
    register('cable_reel',ob,'deck_fittings',notes='Localized support under reel rims.')
    for side in [-1,1]:place('cable_reel',f'Cable reel {side}',(492,side*36,0),deck=True)

    # Boats retain a 2 mm floor and >=1.5 mm shell. Seats bridge the cockpit.
    ob=loft([(28,8,0,3),(34,12,2,4),(38,15,7,5)],edge)
    cut(ob,loft([(26,6,2.1,2),(34,11.5,7.3,4)],dark))
    for x in [-9,0,9]:union(ob,box((2.2,13,1.6),(x,0,5.5),canvas,.25))
    register('lifeboat',ob,'deck_fittings','Flat keel down','Support seat undersides inside cockpit; remove through open top.')
    ob=box((28,13,1.6),(0,0,.8),gray,.4)
    for x in [-10,10]:union(ob,box((3,10,2.0),(x,0,2.2),gray,.3))
    register('boat_cradle',ob,'deck_fittings')
    for side in [-1,1]:
        place('boat_cradle',f'Boat cradle {side}',(391,side*25,15))
        place('lifeboat',f'Lifeboat {side}',(391,side*25,18.2))

    ob=box((5,5,4),(0,0,2),gray,.5)
    pin_cut(ob,0,0,2.6,3.2)
    register('davit_socket',ob,'deck_fittings')
    for side in [-1,1]:
        for x in [370,412]:
            tip_x=379 if x==370 else 403
            y=side*32;place('davit_socket',f'Davit foot {x} {side}',(x,y,15))
            fabric(f'Davit upright {x} {side}',(x,y,16),(x,y,30))
            fabric(f'Davit arm {x} {side}',(x,y,30),(tip_x,side*25,33))
            fabric(f'Davit hoist {x} {side}',(tip_x,side*25,33),(tip_x,side*25,25.2),.35,'wire/thread')

    ob=cylinder(9,2,(0,0,1),gray)
    union(ob,cylinder(4,8,(0,0,5),gray),box((8,5,3),(0,0,8),gray,.5))
    union(ob,cylinder(7.5,5,(0,0,11),edge,'X'))
    cut(ob,cylinder(5.1,1.6,(-2.3,0,11),dark,'X',vertices=32))
    register('searchlight',ob,'deck_fittings',notes='Supports beneath light housing; paint blind lens recess ivory.')
    for side in [-1,1]:place('searchlight',f'Wing searchlight {side}',(321,side*21,63.4))

    ob=cylinder(12,2,(0,0,1),gray)
    union(ob,cylinder(5,5,(0,0,4),gray),box((7,6,4),(0,0,6),gray,.7))
    # Compact solid decorative AA barrels are integral and >=1.6 mm diameter.
    for y in [-1.6,1.6]:union(ob,cylinder(1.8,12,(-5,y,7),dark,'X',vertices=24))
    register('light_aa_mount',ob,'deck_fittings',notes='Integral solid decorative barrels need support from bed. Delicate; slow printing.')
    for x in [265,503]:
        for side in [-1,1]:place('light_aa_mount',f'Light AA {x} {side}',(x,side*22,0),(0,0,0 if x==265 else math.pi),True)

    # One metal tripod mast, with socketed printed foot and detachable printed lookout.
    ob=box((9,9,5),(0,0,2.5),gray,.6);pin_cut(ob,0,0,3,4.2,2+gap)
    register('mast_foot',ob,'superstructure')
    place('mast_foot','Main mast socket',(340,0,15))
    ob=cylinder(20,2.4,(0,0,1.2),edge)
    pin_cut(ob,0,0,1.2,3,2+gap)
    register('mast_platform',ob,'superstructure')
    place('mast_platform','Mast lookout',(340,0,103))
    fabric('Main mast',(340,0,16),(340,0,145),2)
    # A separate angled bore follows the actual tripod stay, rather than binding
    # a leaning rod in a long vertical socket.
    lean=math.hypot(13,19);length=math.hypot(lean,85)
    ob=box((7,7,5),(0,0,2.5),gray,.5)
    cutter=cylinder(socket,8,mat=dark,vertices=32)
    cutter.rotation_euler.y=-math.atan2(lean,85)
    cutter.location=(-3*lean/length,0,1+3*85/length)
    cut(ob,apply_transform(cutter))
    register('tripod_socket',ob,'superstructure',notes='Angled 1.6 mm bore for 1.2 mm stay. Ream after printing; marked orientation follows mast.')
    for side in [-1,1]:
        place('tripod_socket',f'Mast stay foot {side}',(353,side*19,15),(0,0,math.atan2(side*19,13)))
        fabric(f'Tripod stay {side}',(353,side*19,16),(340,0,101))
    fabric('Upper yard',(340,-23,121),(340,23,121),1)
    # Radar prints lying flat, then rotates upright about Y in assembly.
    ob=box((14,28,1.6),(0,0,.8),dark,.5)
    for x in [-4,4]:
        for y in [-10,-3.3,3.3,10]:cut(ob,box((4.4,4.4,3),(x,y,1),dark,.3))
    union(ob,box((14,1.6,2.4),(0,0,1.2),gray,.2))
    # Side-open locating notch in backing rib for metal mast, not a floating radar.
    cut(ob,cylinder(2+gap,16,(0,0,2.6),dark,'X',vertices=32))
    register('radar_array',ob,'superstructure','Large frame flat on bed','Rotate Y=90 deg in assembly; saddle notch sits against 2 mm mast, glue or lash.')
    place('radar_array','Air search radar',(340,0,133),(0,math.pi/2,0))

    # Removable rail socket shoes. No drilling near uncertain wood edges is required.
    ob=box((3.6,3.6,2.4),(0,0,1.2),gray,.35)
    pin_cut(ob,0,0,1.7,1.8,1.0)
    register('railing_shoe',ob,'deck_fittings',notes='Optional glue-on shoe for 0.8 mm brass stanchion; avoids drilling hull edge.')
    stations=P.get('rail_stations_mm',[76,112,195,265,335,405,475,535,614,650])
    old_hull=__import__('json').loads((__import__('pathlib').Path(__file__).resolve().parents[1]/'layout.json').read_text())['hull']
    def halfwidth(x):
        t=x/old_hull['length'];s=old_hull['stations']
        for (xa,wa),(xb,wb) in zip(s,s[1:]):
            if xa<=t<=xb:return (wa+(wb-wa)*(t-xa)/(xb-xa))*old_hull['beam']/2
    # Rail runs stop around secondary battery blast/handling areas.
    for side in [-1,1]:
        segments=[[76,112,195],[335,405],[535,614,650]]
        for segment in segments:
            tops=[]
            for x in segment:
                y=side*(halfwidth(x)-4.0)
                place('railing_shoe',f'Rail foot {x} {side}',(x,y,0),deck=True)
                fabric(f'Rail stanchion {x} {side}',(x,y,.8),(x,y,9.4),.8)
                tops.append((x,y,9.4))
            for a,b in zip(tops,tops[1:]):
                for z in [5.3,9.0]:fabric(f'Rail run {a[0]}-{b[0]} {side} z{z}',(a[0],a[1],z),(b[0],b[1],z),.45,'brass wire')
    for side in [-1,1]:
        place('railing_shoe',f'Aft rigging foot {side}',(660,side*22,0),deck=True)
        fabric(f'Aft mast rigging {side}',(340,0,143),(660,side*22,1.2),.25,'dark thread')

    # External ladders modeled as soldered wire, with sockets in glue-on feet.
    ob=box((7,3.2,2.4),(0,0,1.2),gray,.3)
    for x in [-2.2,2.2]:pin_cut(ob,x,0,1.7,1.8,1.0)
    register('ladder_foot',ob,'deck_fittings')
    for name,x,y,z,h in [('Bridge ladder',326,-25,15,20),('Aft ladder',475,-19,0,27)]:
        place('ladder_foot',name+' shoe',(x,y,z),deck=z==0)
        for dx in [-2.2,2.2]:fabric(name+' stile '+str(dx),(x+dx,y,z+1),(x+dx,y,z+h),.8)
        for step in range(4,h,3):fabric(name+' rung '+str(step),(x-2.2,y,z+step),(x+2.2,y,z+step),.6,'brass wire')
        tie_length=5.5 if name=='Bridge ladder' else 4
        for dx in [-2.2,2.2]:fabric(name+' top bracket '+str(dx),(x+dx,y,z+h),(x+dx,y+tie_length,z+h),.8)

    # Actual link-shaped chain reference, not printable inventory or image decoration.
    for side in [-1,1]:
        for i in range(15):
            x=40+i*1.5;y=side*4;z=2
            bpy.ops.mesh.primitive_torus_add(major_radius=1.0,minor_radius=.2,major_segments=12,minor_segments=6,location=(x,y,z))
            ob=bpy.context.object;ob.name=f'Anchor chain {side} link {i}'
            ob.scale=(1.2,.7,1);ob.rotation_euler.x=math.pi/2 if i%2 else 0
            for c in list(ob.users_collection):c.objects.unlink(ob)
            metal.objects.link(ob);ob.data.materials.append(dark)
            ob['fabrication']='Miniature purchased chain, visual reference'
    fabrication.append(dict(id='Anchor chains',stock='miniature chain, 1.5-2 mm link pitch',quantity=2,length_mm=26))

    # Test both pivot and barrel peg allowances in a small, labeled coupon.
    ob=box((64,24,6),(0,0,3),gray,.5)
    for j,clearance in enumerate([.2,.35,.5]):
        x=-21+j*21
        for y,d in [(-5,P['pivot_diameter_mm']),(5,P['main_barrel_peg_diameter_mm'])]:
            cut(ob,cylinder(d+clearance,8,(x,y,3),dark,vertices=48))
        # Raised binary tick count identifies .20 / .35 / .50 columns, bow-side edge.
        for tick in range(j+1):union(ob,box((1.2,2,1.0),(x-2+tick*2,10,6.2),edge,.1))
    register('clearance_coupon',ob,'test_pieces',notes='Print one. One/two/three ticks = +0.20/+0.35/+0.50 mm diametral allowance; 4 mm row Y=-5, 5 mm row Y=+5.',test=True)
