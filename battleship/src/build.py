"""Reproducible successor. blender -b -t 8 --python battleship/src/build.py -- [--major-only] [--render]"""
import bpy, sys, math, json, argparse
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from geometry import box,cylinder,loft,union,cut,shift,finalize,export_stl,rod_between,bevel_edges
from studio import setup,render_views,material,wood

def run():
    parser=argparse.ArgumentParser();parser.add_argument('--render',action='store_true');parser.add_argument('--major-only',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    P=json.loads((ROOT/'src/parameters.json').read_text())
    old=json.loads((ROOT/'layout.json').read_text())
    assert P['hull_dimensions_mm']==[711.2,120.65,38.1]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    gray=material('Paint - warm naval gray',(.26,.30,.32),.15,.52)
    edge=material('Paint - lighter horizontal armor',(.36,.40,.41),.12,.5)
    dark=material('Gunmetal and painted recesses',(.065,.083,.095),.4,.4)
    brass=material('Brass fabrication',(.47,.30,.10),.72,.35)
    canvas=material('Lifeboat seats - aged timber',(.34,.22,.11),0,.65)
    timber=wood()
    masters=bpy.data.collections.new('PRINT MASTERS - local mm, hidden');bpy.context.scene.collection.children.link(masters)
    assembly=bpy.data.collections.new('ASSEMBLED - printed components');bpy.context.scene.collection.children.link(assembly)
    metal=bpy.data.collections.new('FABRICATED - brass and chain, not printed');bpy.context.scene.collection.children.link(metal)
    parts={};instances=[];mounts=[];fabrication=[]
    gap=P['diametral_clearance_mm'];pivot=P['pivot_diameter_mm'];peg=P['main_barrel_peg_diameter_mm'];socket=P['metal_socket_diameter_mm']

    def register(name,ob,group,orientation='Flat base down',notes='No supports expected; inspect preview',test=False):
        finalize(ob);ob.name='MASTER '+name
        for col in list(ob.users_collection):col.objects.unlink(ob)
        masters.objects.link(ob);ob.hide_render=True;ob.hide_set(True)
        lo=[min(v.co[i] for v in ob.data.vertices) for i in range(3)]
        hi=[max(v.co[i] for v in ob.data.vertices) for i in range(3)]
        assert abs(lo[2])<.001,(name,lo)
        path=ROOT/'parts'/group/(name+'.stl');export_stl(ob,path)
        parts[name]=dict(object=ob,file=str(path.relative_to(ROOT)),dimensions_mm=[round(hi[i]-lo[i],3) for i in range(3)],
                         orientation=orientation,notes=notes,test_piece=test)
        print('PART',name,parts[name]['dimensions_mm'],flush=True)
        return name

    def place(name,id,pos,rot=(0,0,0),deck=False,drills=None):
        src=parts[name]['object'];ob=bpy.data.objects.new(id,src.data);assembly.objects.link(ob)
        ob.location=pos;ob.rotation_euler=rot;ob['part']=name;ob['print_file']=parts[name]['file']
        row=dict(id=id,part=name,position_mm=list(pos),rotation_deg=[round(math.degrees(v),3) for v in rot],deck_mounted=deck)
        instances.append(row)
        if deck:
            bpy.context.view_layer.update()
            coords=[ob.matrix_world@Vector(p) for p in ob.bound_box]
            # Convex perimeter of the actual base-contact vertices, including bevels.
            pts=sorted({(round((ob.matrix_world@v.co).x,5),round((ob.matrix_world@v.co).y,5)) for v in ob.data.vertices if abs(v.co.z)<.001})
            def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
            lower=[];upper=[]
            for p in pts:
                while len(lower)>=2 and cross(lower[-2],lower[-1],p)<=0:lower.pop()
                lower.append(p)
            for p in reversed(pts):
                while len(upper)>=2 and cross(upper[-2],upper[-1],p)<=0:upper.pop()
                upper.append(p)
            mounts.append(dict(id=id,part=name,x=pos[0],y=pos[1],
                footprint_mm=[min(v.x for v in coords),min(v.y for v in coords),max(v.x for v in coords),max(v.y for v in coords)],
                base_perimeter_mm=lower[:-1]+upper[:-1],
                drills_mm=drills or []))
        return ob

    def recess(ob,size,pos,bevel=.2):return cut(ob,box(size,pos,dark,bevel))
    def pin_hole(ob,x,y,z,h,d):return cut(ob,cylinder(d,h,(x,y,z),dark))
    def portholes(ob,xs,y,z):
        for x in xs:cut(ob,cylinder(2.0,1.5,(x,y,z),dark,axis='Y',vertices=24))
    def door(ob,x,y,z=6):
        union(ob,box((3.8,1.0,7),(x,y,z),edge,.45))
        union(ob,box((1.6,1.4,.8),(x,y,z+.4),dark,.12))

    # Preserve the existing hull mesh vertices exactly, independent of OBJ axis-import behavior.
    verts=[];faces=[];active=False;offset=0
    for line in (ROOT/'battleship.obj').read_text().splitlines():
        if line.startswith('o '):
            if active:break
            active=line.strip()=='o wood_hull_reference'
        elif active and line.startswith('v '):verts.append(tuple(map(float,line.split()[1:])))
        elif active and line.startswith('f '):faces.append(tuple(int(v.split('/')[0])-1 for v in line.split()[1:]))
    mesh=bpy.data.meshes.new('Original v0.1 wooden hull mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    hull=bpy.data.objects.new('WOODEN HULL - existing, NEVER PRINT',mesh);bpy.context.scene.collection.objects.link(hull)
    mesh.materials.append(timber);mesh.materials.append(gray);hull['reference_only']=True
    for face in mesh.polygons:face.material_index=0 if face.normal.z>.9 else 1

    # Main armor housing: independent mantlets, front sockets and rear access hatch.
    ob=loft([(62,52,0,7),(62,52,3,7),(57,48,17,7),(47,42,22,6)],gray)
    bevel_edges(ob,.45)
    for y in [-13,0,13]:
        union(ob,cylinder(10.8,4.8,(-28.1,y,10),edge,'X'))
        cut(ob,cylinder(peg+gap,12,(-31,y,10),dark,'X'))
    union(ob,box((1.4,13,9),(27.3,0,9),edge,.5))
    for y in [-4,4]:union(ob,box((1.6,1.2,2),(28,y,9),dark,.15))
    recess(ob,(.8,29,.8),(-10,0,22),.08)
    union(ob,box((12,14,1.2),(7,0,22.2),edge,.45))
    pin_hole(ob,0,0,2.9,6.2,pivot+gap)
    register('main_turret',ob,'turrets',notes='Socket roofs span 5.35 mm. Inspect bridging; localized support may help mantlet undersides.')
    ob=loft([(peg,peg,0,0),(peg,peg,4,0),(8,8,4.8,0),(8,8,10,0),(6,6,12,0),(4.1,4.1,50,0),(4.1,4.1,52,0)],dark,ellipse=True)
    register('main_barrel_solid',ob,'turrets','Peg down, vertical; 4 mm brim','Solid decorative replica. Adhesive shoulder; no muzzle bore. Slow outer walls.')
    for name,h in [('barbette_low',7),('barbette_high',26)]:
        ob=loft([(55,55,0,0),(55,55,2,0),(53.4,53.4,2.8,0),(53.4,53.4,h-1,0),(52,52,h,0)],gray,ellipse=True)
        pin_hole(ob,0,0,h-2.9,6.2,pivot+gap)
        for x in [-17,17]:pin_hole(ob,x,0,1.4,3.2,2+gap)
        register(name,ob,'turrets')
    register('pivot_pin',cylinder(pivot,12,(0,0,6),dark),'turrets','Flat end down; brim','Optional: substitute 4 mm steel/brass pin, deburr ends. Do not glue rotating half.')
    for idx,x in enumerate(P['main_stations_mm']):
        h=26 if idx==1 else 7; rev=idx==2; angle=math.pi if rev else 0; id=['A','B','Y'][idx]
        place('barbette_high' if idx==1 else 'barbette_low',id+' barbette',(x,0,0),deck=True,
              drills=[dict(x=x-17,y=0,diameter=2,depth=3),dict(x=x+17,y=0,diameter=2,depth=3)])
        place('pivot_pin',id+' pivot',(x,0,h-6))
        place('main_turret',id+' armor',(x,0,h+.3),(0,0,angle))
        for i,y in enumerate([-13,0,13]):place('main_barrel_solid',id+' barrel '+str(i+1),(x+(26.6 if rev else -26.6),y,h+10.3),(0,math.pi/2 if rev else -math.pi/2,0))

    # A flat top provides the bridge's full adhesive landing and boat cradles.
    ob=loft([(160,72,0,13),(160,72,2,13),(158,70,3,12),(158,70,15,12)],gray)
    for side in [-1,1]:
        portholes(ob,[-61,-47,-33,-19,10,23,37,52,65],side*35,9)
        for x in [-3,57]:door(ob,x,side*35,6)
        for x in [16,40]:
            for z in [5.6,7.4,9.2]:recess(ob,(9,1.5,.8),(x,side*35,z),.1)
    for x in [-60,60]:
        for y in [-22,22]:pin_hole(ob,x,y,1.9,4.2,2+gap)
    register('deckhouse',ob,'superstructure')
    place('deckhouse','Main deckhouse',(365,0,0),deck=True,
          drills=[dict(x=x,y=y,diameter=2,depth=3) for x in [305,425] for y in [-22,22]])

    ob=loft([(50,44,0,7),(50,44,3,7),(44,40,6,6),(44,40,20,6)],gray)
    for side in [-1,1]:
        portholes(ob,[-13,0,13],side*20,13);door(ob,13,side*20,6)
    register('conning_level',ob,'superstructure')
    place('conning_level','Armored conning level',(309,0,15))

    ob=loft([(44,40,0,6),(44,40,3,6),(39,36,5,5),(39,36,22,5),(46,44,24,6),(46,44,26,6)],gray)
    # Four rectangular recesses per side, three forward, at printable sizes.
    for side in [-1,1]:
        for x in [-12,-4,4,12]:recess(ob,(5.0,2.6,3.0),(x,side*18,18),.35)
    for y in [-11,0,11]:recess(ob,(3,6,3),(-19.5,y,18),.3)
    for side in [-1,1]:
        # Inboard braces rise under the projecting observation wings.
        for x in [-13,13]:
            brace=loft([(4,2.4,12,0.5),(4,12,24,0.5),(4,12,26,0.5)],gray)
            union(ob,shift(brace,(x,side*20,0)))
    register('bridge_level',ob,'superstructure',notes='Flat bottom; support the underside of outer braces/roof lip if preview requires.')
    place('bridge_level','Windowed bridge',(309,0,35))

    ob=loft([(56,58,0,7),(56,58,2.4,7)],edge)
    # Observation parapet, 1.4 mm wall; genuinely open in the center.
    rim=loft([(56,58,2,7),(56,58,6.2,7)],gray)
    cut(rim,loft([(53.2,55.2,1.8,6),(53.2,55.2,6.5,6)],dark))
    union(ob,rim)
    register('observation_deck',ob,'superstructure')
    place('observation_deck','Bridge observation wings',(309,0,61))

    ob=loft([(34,34,0,5),(34,34,2,5),(32,32,3,5),(32,32,14,5),(36,36,15.5,5),(36,36,17,5)],gray)
    for y in [-10,0,10]:recess(ob,(2.6,5.8,3),(-16,y,11),.3)
    for side in [-1,1]:
        for x in [-9,0,9]:recess(ob,(5.5,2.6,3),(x,side*16,11),.3)
    register('wheelhouse',ob,'superstructure')
    place('wheelhouse','Upper wheelhouse',(305,0,63.4))
    ob=loft([(19,19,0,0),(19,19,2,0),(14,14,3,0),(14,14,8,0)],gray,ellipse=True)
    register('director_pedestal',ob,'superstructure')
    place('director_pedestal','Forward director pedestal',(305,0,80.4))
    ob=loft([(17,16,0,3),(17,16,3,3),(15,14,8,3)],edge)
    union(ob,cylinder(5.2,42,(0,0,5.2),gray,'Y'))
    for side in [-1,1]:union(ob,cylinder(6.5,3,(0,side*19.5,5.2),dark,'Y'))
    register('rangefinder',ob,'superstructure',notes='Horizontal optical tube needs localized supports under outboard ends.')
    place('rangefinder','Forward optical director',(305,0,88.4))

    # Aft observation tower has a proper flat landing for the second director.
    ob=loft([(36,32,0,5),(36,32,3,5),(29,27,6,4),(29,27,24,4),(38,35,27,5),(38,35,29,5)],gray)
    for side in [-1,1]:
        portholes(ob,[-8,0,8],side*13.5,17);door(ob,7,side*13.5,7)
    for x in [-10,10]:pin_hole(ob,x,0,1.4,3.2,2+gap)
    register('aft_director_tower',ob,'superstructure',notes='Roof lip may need localized support.')
    place('aft_director_tower','Aft director tower',(475,0,0),deck=True,
          drills=[dict(x=465,y=0,diameter=2,depth=3),dict(x=485,y=0,diameter=2,depth=3)])
    place('rangefinder','Aft optical director',(475,0,29))

    # Funnels: deep blind recess, 2 mm body walls, 1.5 mm top rim.
    ob=loft([(32,27,0,0),(32,27,3,0),(27,22,6,0),(27,22,38,0),(31,26,40,0),(31,26,44,0)],gray,ellipse=True)
    cut(ob,loft([(23,18,3,0),(23,18,38,0),(28,23,40.5,0),(28,23,45,0)],dark,ellipse=True))
    for y in [-7,7]:
        union(ob,cylinder(2.4,35,(13,y,20.5),gray,vertices=24))
        for z in [10,25]:union(ob,box((4,3.6,1.3),(12,y,z),edge,.2))
    register('funnel_open',ob,'funnels')
    for i,x in enumerate(P['funnel_stations_mm']):place('funnel_open',('Forward' if i==0 else 'Aft')+' funnel',(x,0,15))

    ob=loft([(26,22,0,4),(26,22,2.5,4),(23,20,10,4),(19,17,13.5,3)],gray)
    for y in [-5,5]:
        union(ob,cylinder(6,3,(-11,y,7),edge,'X'))
        cut(ob,cylinder(3+gap,7,(-12,y,7),dark,'X',vertices=32))
    union(ob,box((1,7,5),(11.2,0,5.5),edge,.4))
    pin_hole(ob,0,0,1.4,3.2,2+gap)
    register('secondary_turret',ob,'turrets',notes='Twin decorative sockets; inspect bridging and mantlet undersides.')
    ob=loft([(3,3,0,0),(3,3,3,0),(4.2,4.2,3.6,0),(4.2,4.2,6,0),(2.6,2.6,24,0)],dark,ellipse=True,n=40)
    register('secondary_barrel_solid',ob,'turrets','Peg down, vertical; 3 mm brim','Solid decorative barrel; no muzzle bore.')
    for x in [280,455]:
        for side in [-1,1]:
            angle=math.pi/2 if side<0 else -math.pi/2;id=f'Secondary {x} '+('port' if side<0 else 'starboard')
            place('secondary_turret',id,(x,side*44,0),(0,0,angle),True,[dict(x=x,y=side*44,diameter=2,depth=3)])
            # Root is local (-9.6, +/-5,7); shoulder clears the mantlet face.
            for j,y in enumerate([-5,5]):
                pt=Vector((-9.6,y,7));pt.rotate(__import__('mathutils').Euler((0,0,angle)))
                place('secondary_barrel_solid',id+' barrel '+str(j+1),(x+pt.x,side*44+pt.y,7),(-side*math.pi/2,0,0))

    if not args.major_only:
        from fittings import build_fittings
        build_fittings(P,gray,edge,dark,brass,canvas,register,place,metal,mounts,fabrication)

    scene=setup();scene.cycles.samples=P['render_samples']
    from presentation import exploded_scene
    exploded=exploded_scene(scene)
    bpy.context.scene.camera=bpy.data.objects['CAM bow_three_quarter']
    output=ROOT/'models'/'battleship.blend';output.parent.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
    data={k:{a:b for a,b in v.items() if a!='object'} for k,v in parts.items()}
    for k in data:data[k]['quantity']=sum(i['part']==k for i in instances)
    (ROOT/'models'/'layout.json').write_text(json.dumps(dict(version=P['version'],units='mm',hull=old['hull'],parameters=P,
        parts=data,instances=instances,deck_mounts=mounts,fabrication=fabrication),indent=2)+'\n')
    print('SAVED',output,'parts',len(parts),'instances',len(instances),flush=True)
    if args.render:
        views=['bow_three_quarter','bridge_closeup','turrets_closeup'] if args.major_only else ['bow_three_quarter','stern_three_quarter','port_elevation','overhead','bridge_closeup','turrets_closeup']
        render_views(ROOT/'renders'/('major_assemblies' if args.major_only else 'final'),views)
        if not args.major_only:
            bpy.context.window.scene=exploded
            exploded.render.filepath=str(ROOT/'renders/final/exploded.png')
            bpy.ops.render.render(write_still=True)
            bpy.context.window.scene=scene

if __name__=='__main__':run()
