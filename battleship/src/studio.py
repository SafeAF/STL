"""Shared millimeter studio and cameras for actual geometry renders."""
import bpy
from mathutils import Vector

VIEWS = {
    'bow_three_quarter': ((-470, -720, 480), (350, 0, 15), 810),
    'stern_three_quarter': ((1130, -650, 450), (355, 0, 15), 810),
    'port_elevation': ((355, -1100, 48), (355, 0, 48), 790),
    'overhead': ((355, 0, 1300), (355, 0, 0), 790),
    'bridge_closeup': ((125, -255, 190), (321, 0, 62), 225),
    'turrets_closeup': ((-95, -250, 190), (181, 0, 20), 310),
    'exploded': ((-400, -800, 620), (355, 0, 95), 850),
}

def material(name, color, metallic=0, roughness=.55):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    return mat

def wood():
    mat = material('Natural sealed wood', (.38, .20, .075), 0, .43)
    nt = mat.node_tree
    tex = nt.nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 3
    tex.inputs['Detail'].default_value = 2
    coord = nt.nodes.new('ShaderNodeTexCoord')
    mapping = nt.nodes.new('ShaderNodeVectorMath'); mapping.operation = 'MULTIPLY'
    mapping.inputs[1].default_value = (2, 110, 15)
    nt.links.new(coord.outputs['Generated'], mapping.inputs[0])
    nt.links.new(mapping.outputs[0], tex.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (.17, .075, .025, 1)
    ramp.color_ramp.elements[1].color = (.62, .37, .16, 1)
    nt.links.new(tex.outputs['Fac'], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], nt.nodes.get('Principled BSDF').inputs['Base Color'])
    return mat

def setup():
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'MILLIMETERS'
    scene.unit_settings.scale_length = .001
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 32
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 5
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1000
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'Filmic'
    scene.view_settings.look = 'Medium High Contrast'
    world = bpy.data.worlds.new('Soft studio world')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.38, .43, .49, 1)
    world.node_tree.nodes['Background'].inputs[1].default_value = .55
    scene.world = world
    bpy.ops.mesh.primitive_plane_add(size=5000, location=(355, 0, -39))
    floor = bpy.context.object; floor.name = 'STUDIO floor'
    floor.data.materials.append(material('Studio slate', (.10, .13, .16), 0, .68))
    for name, pos, power, size in [
        ('Key', (80, -400, 700), 3200000, 550),
        ('Fill', (500, 450, 500), 2400000, 500),
        ('Rim', (850, -80, 600), 2800000, 450),
    ]:
        data = bpy.data.lights.new(name, 'AREA'); data.energy = power; data.shape = 'DISK'; data.size = size
        ob = bpy.data.objects.new('STUDIO '+name, data); scene.collection.objects.link(ob)
        ob.location = pos; ob.rotation_euler = (Vector((355,0,0))-ob.location).to_track_quat('-Z','Y').to_euler()
    for name, (pos, target, scale) in VIEWS.items():
        data = bpy.data.cameras.new(name); data.type = 'ORTHO'; data.ortho_scale = scale
        data.clip_start = .1; data.clip_end = 10000
        ob = bpy.data.objects.new('CAM '+name, data); scene.collection.objects.link(ob)
        ob.location = pos; ob.rotation_euler = (Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    scene.camera = bpy.data.objects['CAM bow_three_quarter']
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.clip_end = 10000
                region = area.spaces.active.region_3d
                region.view_location = (355,0,25); region.view_distance = 920
                region.view_rotation = Vector((-.8,-1,.7)).to_track_quat('Z','Y')
    return scene

def render_views(out, views):
    out.mkdir(parents=True, exist_ok=True)
    for name in views:
        bpy.context.scene.camera = bpy.data.objects['CAM '+name]
        bpy.context.scene.render.filepath = str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)
