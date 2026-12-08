"""A second editable scene, using the same meshes, for an exploded assembly diagram."""
import bpy

def exploded_scene(original):
    scene=bpy.data.scenes.new('EXPLODED - assembly order')
    scene.world=original.world
    scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='MILLIMETERS';scene.unit_settings.scale_length=.001
    scene.render.engine='CYCLES';scene.cycles.samples=original.cycles.samples;scene.cycles.use_denoising=False
    scene.render.resolution_x=1600;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='Filmic';scene.view_settings.look='Medium High Contrast'
    for ob in list(original.objects):
        if ob.hide_render:continue
        copy=ob.copy();copy.name='EXP '+ob.name;scene.collection.objects.link(copy)
        if ob.type=='CAMERA':
            copy.data=ob.data.copy()
            if ob.name=='CAM exploded':scene.camera=copy
        if 'part' in ob:
            p=ob['part'];dz=25
            if p=='main_turret':dz=65
            elif p in ['main_barrel_solid','secondary_barrel_solid']:dz=92
            elif p=='pivot_pin':dz=45
            elif p=='conning_level':dz=52
            elif p=='bridge_level':dz=78
            elif p=='observation_deck':dz=104
            elif p=='wheelhouse':dz=130
            elif p=='director_pedestal':dz=153
            elif p=='rangefinder':dz=175 if ob.location.x<400 else 85
            elif p=='aft_director_tower':dz=50
            elif p=='funnel_open':dz=80
            elif p=='lifeboat':dz=85
            elif p in ['boat_cradle','davit_socket']:dz=50
            elif p in ['mast_foot','mast_platform','radar_array','tripod_socket']:dz=65
            elif p=='searchlight':dz=104
            copy.location.z+=dz
        elif ob.get('fabrication') or any('FABRICATED' in c.name for c in ob.users_collection):
            copy.location.z+=65
    return scene
