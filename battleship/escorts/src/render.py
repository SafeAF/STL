"""Blender assembly and photos of the exported STL geometry."""
from pathlib import Path
import bpy
import sys
import json
import struct
from math import radians
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'src'))
import studio

kit = json.loads((root/'models/layout.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
studio.VIEWS = {
    'escorts': ((-190,-680,430),(214,-35,19),462),
    'destroyer': ((-30,-675,288),(219,0,31),459),
    'submarine': ((343,-620,224),(181,-96,22),389),
    'fleet': ((360,-320,1780),(360,111,30),845),
    'assembly': ((171,-845,597),(219,-50,31),558),
}
studio.VIEWS["bow_three_quarter"] = studio.VIEWS["escorts"]
scene = studio.setup()
bpy.data.objects.remove(bpy.data.objects["CAM bow_three_quarter"],do_unlink=True)
scene.name = 'Chooch | Escorts'
bpy.data.objects['STUDIO floor'].location.z = -.15
palette = {}
for name,code in kit['palette'].items():
    color = tuple((int(code[i:i+2],16)/255)**2.2 for i in (0,2,4))
    palette[name] = studio.material('Paint | '+name,color,.08,.46)
# Straight boot stripe on the outside of each hull, in model coordinates.
for key,low,high,lower in [('hull',3,4.8,'rust'),('submarine',1.4,2.5,'black')]:
    mat = palette[key]
    nodes,links = mat.node_tree.nodes,mat.node_tree.links
    pos = nodes.new('ShaderNodeNewGeometry')
    sep = nodes.new('ShaderNodeSeparateXYZ')
    mult = nodes.new('ShaderNodeMath')
    mult.operation = 'MULTIPLY'
    mult.inputs[1].default_value = .1
    ramp = nodes.new('ShaderNodeValToRGB')
    r = ramp.color_ramp
    r.interpolation = 'CONSTANT'
    r.elements[0].color = palette[lower].diffuse_color
    r.elements[1].position = high*.1
    r.elements[1].color = mat.diffuse_color
    r.elements.new(low*.1).color = palette['black' if key=='hull' else 'dark'].diffuse_color
    links.new(pos.outputs['Position'],sep.inputs[0])
    links.new(sep.outputs['Z'],mult.inputs[0])
    links.new(mult.outputs[0],ramp.inputs[0])
    links.new(ramp.outputs[0],nodes['Principled BSDF'].inputs[0])

groups = {}
for key in ('dd','ss','test','masters'):
    groups[key] = bpy.data.collections.new(key.upper())
    scene.collection.children.link(groups[key])
groups['masters'].hide_render = True
groups['test'].hide_render = True
for name,p in kit['parts'].items():
    index,faces = {},[]
    for t in struct.iter_unpack('<12fH',(root/p['file']).read_bytes()[84:]):
        faces.append(tuple(index.setdefault(t[i:i+3],len(index)) for i in (3,6,9)))
    data = bpy.data.meshes.new(name)
    data.from_pydata(list(index),[],faces)
    data.update()
    for mat in palette.values():
        data.materials.append(mat)
    for a,b,c in p['materials']:
        for i in range(a,b):
            f = data.polygons[i]
            color = 'deck' if c=='hull' and f.normal.z>.99 else c
            f.material_index = list(palette).index(color)
    master = bpy.data.objects.new('PRINT | '+name,data)
    groups['masters'].objects.link(master)
    master.hide_set(True)
    for row in kit['instances']:
        if row['part']==name:
            ob = bpy.data.objects.new(row['id'],data)
            ob.location = row['position_mm']
            ob.rotation_euler = [radians(v) for v in row['rotation_deg']]
            ob['part'] = name
            groups[p['group']].objects.link(ob)


def add_fleet():
    # Load only the released reference scenes, after saving the standalone file.
    for path,collections,offset in [
        ('models/battleship.blend',('ASSEMBLED','FABRICATED'),(0,109,38.1)),
        ('carrier/models/carrier.blend',('AIR','PAINT','SHIP','WOOD'),(0,262,50.8))]:
        with bpy.data.libraries.load(str(root.parent/path)) as (source,target):
            target.collections = [s for s in source.collections if s.startswith(collections)]
            target.objects = [s for s in source.objects if s.startswith('WOODEN HULL')]
        for obj in target.objects+[o for c in target.collections for o in c.objects]:
            scene.collection.objects.link(obj)
            if not obj.parent:
                obj.location += Vector(offset)
    for key in ('dd','ss'):
        for ob in groups[key].objects:
            ob.location.x += 360-kit['references_mm'][key][0]/2


def shot(name):
    scene.camera = bpy.data.objects['CAM '+name]
    scene.render.resolution_y = round(scene.render.resolution_x/
        dict(escorts=2.1,destroyer=2.65,submarine=3.05,fleet=1.65,assembly=2.19)[name])
    groups['dd'].hide_render = name=='submarine'
    groups['ss'].hide_render = name=='destroyer'
    if name=='fleet':
        add_fleet()
    if name=='assembly':
        for ob in groups['dd'].objects:
            part = ob['part']
            if part in ('dd_bow','dd_mast') or ob.location.x in (52,82):
                ob.location.x -= 29
            if part=='dd_stern' or ob.location.x in (308,350,382):
                ob.location.x += 29
            if part in ('dd_mount','dd_mast'):
                ob.location.z += 25
        for ob in groups['ss'].objects:
            ob.location.y -= 43
            ob.location.x += {'ss_bow':-17,'ss_stern':17,'ss_sail':0}[ob['part']]
            if ob['part']=='ss_sail':
                ob.location.z += 26


args = sys.argv[sys.argv.index('--')+1:]
scene.render.resolution_x = int(args[0])
scene.cycles.samples = int(args[1])
scene.cycles.max_bounces = 4
shot('escorts')
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'models/escorts.blend'),compress=True)
for name in args[2:]:
    if name in ('fleet','assembly'):
        bpy.ops.wm.open_mainfile(filepath=str(root/'models/escorts.blend'))
        scene = bpy.context.scene
        groups = {k:bpy.data.collections[k.upper()] for k in groups}
    shot(name)
    scene.render.filepath = str(root/'renders'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
