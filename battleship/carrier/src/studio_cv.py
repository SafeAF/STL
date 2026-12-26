"""Render actual STL triangles, the three wooden cutouts, and paint masks."""
import bpy
import json
import sys
import struct
from math import radians
from mathutils import Vector
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'src'))
from studio import material,setup

kit = json.loads((root/'models/layout.json').read_text())
wood = json.loads((root/'models/wood.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = setup()
scene.name = 'CVL 28 | Air group and woodwork'
bpy.data.objects['STUDIO floor'].location.z = -51
palette = {}
for name,hexcode in kit['palette'].items():
    color = tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in (0,2,4))
    palette[name] = material('Enamel | '+name,color,.1,.48 if name!='glass' else .22)
groups = {}
for key in ['wood','paint','air','ship','visitors','masters']:
    groups[key] = bpy.data.collections.new(key.upper())
    scene.collection.children.link(groups[key])


def mesh(name,vs,fs,colors):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vs,[],fs)
    data.update()
    for m in palette.values():
        data.materials.append(m)
    assert len(colors)==len(data.polygons)
    for p,color in zip(data.polygons,colors):
        p.material_index = list(palette).index(color)
    return data


def link(name,data,group):
    ob = bpy.data.objects.new(name,data)
    groups[group].objects.link(ob)
    return ob


def timber(name,points,z,h):
    # Colored bands are paint boundaries within the same piece of timber.
    levels = [z,z+6,z+8,h+z] if name=='hull' else [z,z+h]
    mats = dict(hull=['rust','black','gray'],hangar=['gray'],deck=['edge'])
    n = len(points)
    vs = [(x,y,zz) for zz in levels for x,y in points]
    faces = [tuple(range(n)),tuple(reversed(range(len(vs)-n,len(vs))))]
    colors = ['wood','deck' if name=='deck' else 'dark']
    for layer,color in enumerate(mats[name]):
        for j in range(n):
            a,b = layer*n+j,layer*n+(j+1)%n
            faces.append((a,a+n,b+n,b))
            colors.append(color)
    ob = link('WOOD | '+name,mesh(name,vs,faces,colors),'wood')
    ob['material'] = 'Wood reference, excluded from print set'


for key,args in wood['solids'].items():
    timber(key,*args)
for i,(color,x,y,l,w) in enumerate(wood['paint']):
    vs = [(x+a*l/2,y+b*w/2,.012+i*.0001) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    link('Paint %03d'%i,mesh('Mask',vs,[(0,1,2,3)],[color]),'paint')

for name,part in kit['parts'].items():
    raw = (root/part['file']).read_bytes()
    index,faces = {},[]
    for t in struct.iter_unpack('<12fH',raw[84:]):
        faces.append(tuple(index.setdefault(t[k:k+3],len(index)) for k in (3,6,9)))
    colors = [c for a,b,c in part['materials'] for _ in range(a,b)]
    data = mesh(name,list(index),faces,colors)
    master = link('PRINT | '+name,data,'masters')
    master.hide_render = True
    master.hide_set(True)
    for row in kit['instances']:
        if row['part']!=name:
            continue
        group = 'visitors' if row['position_mm'][1]<-90 else ('ship' if part['group']=='ship' else 'air')
        ob = link(row['id'],data,group)
        ob['part'] = name
        ob.location = row['position_mm']
        ob.rotation_euler = [radians(v) for v in row['rotation_deg']]

views = {
    'carrier': ((-240,-1080,760),(364,0,0),765,2.20),
    'island': ((550,410,196),(340,12,12),282,1.68),
    'air_wing': ((-47,-202,230),(201,0,4),233,1.65),
    'visitors': ((165,-350,146),(316,-144,7),190,1.8),
    'overhead': ((364,0,800),(364,0,0),770,4.15),
    'stern': ((835,300,195),(560,0,0),266,1.75)
}
cam = scene.camera
def shot(name):
    pos,target,scale,ratio = views[name]
    cam.location = pos
    cam.rotation_euler = (Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = scale
    scene.render.resolution_y = round(scene.render.resolution_x/ratio)
    for k in ('wood','paint','air','ship','visitors'):
        groups[k].hide_render = (k=='visitors') != (name=='visitors')
    bpy.data.objects['STUDIO floor'].location.z = -.12 if name=='visitors' else -51

args = sys.argv[sys.argv.index('--')+1:]
scene.render.resolution_x = int(args[0])
scene.cycles.samples = int(args[1])
scene.cycles.max_bounces = 4
shot('carrier')
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'models/carrier.blend'),compress=True)
for name in args[2:]:
    shot(name)
    scene.render.filepath = str(root/'renders'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
