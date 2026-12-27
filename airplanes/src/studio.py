"""Blender 3.4. Build the editable scene from STL triangles, with optional paint."""
import bpy
import json
import struct
import sys
import numpy as np
from mathutils import Vector
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'battleship/src'))
from studio import material

kit = json.loads((root/'models/layout.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = .001
scene.unit_settings.length_unit = 'MILLIMETERS'
scene.render.engine = 'CYCLES'
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 4
scene.view_settings.exposure = .58
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Filmic'
scene.view_settings.look = 'Medium High Contrast'
world = bpy.data.worlds.new('Soft daylight')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (.58,.68,.81,1)
world.node_tree.nodes['Background'].inputs[1].default_value = .65
scene.world = world
palette = {key:tuple((int(v[i:i+2],16)/255)**2.2 for i in (0,2,4))
           for key,v in kit['palette'].items()}
paints = {k:material(k,c,.38 if k in ('alloy','steel','copper') else .08,
                    .18 if k=='glass' else .39) for k,c in palette.items()}
clay = material('Unpainted',(.56,.65,.7),.0,.52)
planes = {}


def livery(name, base, length, span, cx, cy, radius):
    """Packed, planar enamel markings on the existing mesh. No decal solids."""
    size = 1024
    y,x = np.mgrid[-.5:.5:1024j,0:1:1024j]
    x *= length
    y *= span
    d = abs(y)
    rgba = np.ones((size,size,4),dtype='f')
    def fill(mask,key):
        rgba[mask,:3] = np.array(palette[key])**(1/2.2)
    fill(d>=0,base)
    if name=='mustang':
        fill((d>5.7)&(d<11.2),'white')
        fill(((d>6.8)&(d<7.9))|((d>9)&(d<10.1)),'charcoal')
        fill(d>20,'red')
        fill((x>24)&(x<25.5),'charcoal')
    elif name=='corsair':
        fill((d>8.7)&(d<10.3)&(x<25),'white')
        fill(d>22.45,'gold')
        fill((x>26.8)&(x<28.35),'white')
    elif name=='lightning':
        fill(d>26.5,'gold')
        fill(d>27.55,'blue')
        fill((d>13.56)&(d<15.12),'blue')
        fill((x>33)&(x<34.6),'blue')
        fill(x<6.2,'blue')
    else:
        fill(d>54.8,'gold')
        fill(d>56.6,'red')
        fill((d>34.4)&(d<36.2),'white')
        fill((x>62)&(x<64.8),'white')
        fill(x>67,'red')
    a,b = (x-cx)/radius,(y-cy)/radius
    r = np.hypot(a,b)
    fill((r<1.13)|((abs(a)<.5)&(abs(b)<1.92)),'charcoal')
    fill((abs(a)<.36)&(abs(b)<1.79)&(r>1.025),'white')
    angle = np.arctan2(b,-a)
    star = np.abs((angle+np.pi/5)%(np.pi*2/5)-np.pi/5)
    fill(r*np.cos(np.pi*.4-star)<np.cos(np.pi*.4),'white')
    im = bpy.data.images.new(name+' | paint',width=size,height=size)
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    mat = paints[base].copy()
    mat.name = name+' | enamel'
    nodes,links = mat.node_tree.nodes,mat.node_tree.links
    tex = nodes.new('ShaderNodeTexImage')
    tex.location = (-360,300)
    tex.image = im
    tex.extension = 'EXTEND'
    coord = nodes.new('ShaderNodeTexCoord')
    coord.location = (-600,300)
    links.new(coord.outputs['Generated'],tex.inputs[0])
    links.new(tex.outputs[0],nodes['Principled BSDF'].inputs['Base Color'])
    return mat


markings = {'fortress':('olive',30,-45.3,3.89),'mustang':('alloy',14.8,-15.53,1.99),
            'lightning':('alloy',15.61,-20.89,2.42),'corsair':('navy',14.53,-15.97,2.36)}
for name,part in kit['parts'].items():
    length,span,h = part['dimensions_mm']
    base,cx,cy,r = markings[name]
    mats = {**paints,base:livery(name,base,length,span,cx,cy,r)}
    raw = (root/part['file']).read_bytes()
    verts,faces = {},[]
    for t in struct.iter_unpack('<12fH',raw[84:]):
        faces.append(tuple(verts.setdefault(t[i:i+3],len(verts)) for i in (3,6,9)))
    data = bpy.data.meshes.new(name)
    data.from_pydata(list(verts),[],faces)
    data.update()
    for mat in mats.values():
        data.materials.append(mat)
    for start,end,color in part['materials']:
        idx = list(mats).index(color)
        for i in range(start,end):
            data.polygons[i].material_index = idx
    obj = bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    obj.location = part['offset_mm']
    planes[name] = obj

bpy.ops.mesh.primitive_plane_add(size=2000,location=(70,0,-.03))
floor = bpy.context.object
floor.name = 'Studio floor'
floor.data.materials.append(material('Mist',(.49,.56,.59),0,.72))
for name,pos,power,size in [('Key',(-110,-120,260),95000,165),
                            ('Rim',(120,182,190),105000,150),
                            ('Fill',(260,-100,125),35000,160)]:
    data = bpy.data.lights.new(name,'AREA')
    data.energy,data.shape,data.size = power,'DISK',size
    light = bpy.data.objects.new(name,data)
    scene.collection.objects.link(light)
    light.location = pos
    light.rotation_euler = (Vector((70,0,0))-light.location).to_track_quat('-Z','Y').to_euler()

camera = bpy.data.objects.new('Portrait',bpy.data.cameras.new('Portrait'))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.type = 'ORTHO'
camera.data.clip_end = 5000
width,samples,*views = sys.argv[sys.argv.index('--')+1:]
scene.cycles.samples = int(samples)


def shot(key):
    whole = key in ('plate','plan')
    for name,obj in planes.items():
        obj.hide_render = not whole and name!=key
        for slot in obj.material_slots:
            slot.link = 'OBJECT' if key=='plate' else 'DATA'
            if key=='plate':
                slot.material = clay
    floor.data.materials[0] = material('Slate',(.087,.14,.19)) if key=='plate' else bpy.data.materials['Mist']
    ratio = 1 if whole else 1.36
    direction = Vector((0,0,1) if whole else (-.87,-1,1.12))
    q = direction.to_track_quat('Z','Y')
    camera.rotation_euler = q.to_euler()
    bpy.context.view_layer.update()
    points = [q.inverted() @ (obj.matrix_world @ v.co) for obj in planes.values()
              if not obj.hide_render for v in obj.data.vertices]
    low,high = (Vector([func(axis) for axis in zip(*points)]) for func in (min,max))
    camera.location = q @ ((low+high)/2+Vector((0,0,360)))
    camera.data.ortho_scale = max((high-low).x,(high-low).y*ratio)*(1.09 if whole else 1.16)
    scene.render.resolution_x = int(width)
    scene.render.resolution_y = round(int(width)/ratio)


shot('plan')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space = area.spaces.active
            space.clip_end = 5000
            space.region_3d.view_location = (72,-2,4)
            space.region_3d.view_distance = 245
            space.region_3d.view_rotation = Vector((-.75,-1,1.7)).to_track_quat('Z','Y')
            space.shading.color_type = 'MATERIAL'
            space.overlay.show_overlays = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'models/airplanes.blend'),compress=True)
for key in views:
    shot(key)
    scene.render.filepath = str(root/'renders'/(key+'.png'))
    bpy.ops.render.render(write_still=True)
