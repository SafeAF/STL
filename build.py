#!/usr/bin/env python3
"""Grinning Dog: deterministic, offline Blender 3.4+ sculpture generator.

Run: blender -b --factory-startup -t 8 --python build.py
One Blender unit is one millimeter. All visible expression is solid geometry.
The hidden SOURCE collection retains the editable anatomical construction.
"""
import bpy
import bmesh
import math
import argparse
import json
import shutil
import sys
import time
import numpy as np
from scipy.ndimage import gaussian_filter1d
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--pass', dest='iteration', type=int, default=7)
parser.add_argument('--voxel', type=float, default=.20)
parser.add_argument('--resolution', type=int, default=1100)
parser.add_argument('--samples', type=int, default=64)
parser.add_argument('--skip-render', action='store_true')
parser.add_argument('--views', nargs='+', default=['front','reference_angle','three_quarter','side'])
ARGS = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
OUT = ROOT / 'iterations' / ('pass_%02d' % ARGS.iteration)
OUT.mkdir(parents=True, exist_ok=True)

# Public artistic controls, in mm/degrees. Saved alongside each iteration.
P = dict(head_width=1.04, muzzle_width=1., brow_weight=.85, wrinkle_radius=1.9,
         eye_aperture=.50, grin_asymmetry=2.7, tooth_width=1.9,
         tooth_height=2.5, head_roll=-17., head_yaw=-7., head_pitch=-4., nose_width=12.8,
         fold_depth=.8, cheek_width=1., ear_width=1., mouth_depth=1.,
         tooth_spacing=2.45, upper_tooth_pairs=6,lower_tooth_pairs=5,tooth_projection=3.15,
         tooth_root_run=5.5, tooth_root_slope=1.1)

def log(s): print(s, flush=True)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for coll in list(bpy.data.collections):
    if coll.name != 'Collection': bpy.data.collections.remove(coll)
source = bpy.data.collections.new('SOURCE | editable anatomy, folds, cutters')
bpy.context.scene.collection.children.link(source)
stage = bpy.data.collections.new('PRESENTATION | excluded from STL')
bpy.context.scene.collection.children.link(stage)
parts, cuts, additions, details = [], [], [], []
head_objects = []

def move_coll(obj, coll):
    for c in list(obj.users_collection): c.objects.unlink(obj)
    coll.objects.link(obj)

def mesh_obj(name, verts, faces, bucket=parts, head=True):
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    ob=bpy.data.objects.new(name,me); source.objects.link(ob)
    # Recalculate normals at construction, independent of primitive winding.
    bm=bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me); bm.free()
    if bucket is not None: bucket.append(ob)
    if head: head_objects.append(ob)
    return ob

def ell(name, loc, scale, bucket=parts, rot=(0,0,0), head=True, deform=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, location=loc)
    ob=bpy.context.object; ob.name=name; move_coll(ob,source)
    if deform:
        for v in ob.data.vertices: v.co=deform(v.co.copy())
    ob.scale=scale; ob.rotation_euler=tuple(math.radians(t) for t in rot)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bucket.append(ob)
    if head: head_objects.append(ob)
    return ob

def catmull(points, steps=7):
    ps=[Vector(p) for p in points]; out=[]
    for i in range(len(ps)-1):
        a=ps[max(0,i-1)]; b=ps[i]; c=ps[i+1]; d=ps[min(len(ps)-1,i+2)]
        for j in range(steps):
            t=j/steps
            out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    return out+[ps[-1]]

def stroke(name, points, radius, bucket=parts, depth=1., head=True, taper=.18):
    ps=catmull(points); vs=[]; fs=[]; n=12
    # Face-plane ribbons have an elliptical section: embedded skin rolls,
    # rather than chains of visible spheres.
    for i,p in enumerate(ps):
        t=i/(len(ps)-1)
        r=radius*(taper+(1-taper)*math.sin(math.pi*t)**.5)
        tangent=(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)]).normalized()
        side=Vector((tangent.z,0,-tangent.x)).normalized()
        if side.length<.1: side=Vector((1,0,0))
        for k in range(n):
            th=2*math.pi*k/n
            v=p+side*(r*math.cos(th))+Vector((0,r*depth*math.sin(th),0))
            vs.append(v)
        if i:
            for k in range(n):
                a=(i-1)*n+k; b=(i-1)*n+(k+1)%n
                fs.append((a,b,i*n+(k+1)%n,i*n+k))
    fs += [tuple(range(n-1,-1,-1)),tuple((len(ps)-1)*n+k for k in range(n))]
    return mesh_obj(name,vs,fs,bucket,head)

PROFILE=[(37,5,-2,9),(42,17,-8,15),(49,25,-13,20),(59,29,-16,22),
         (70,30,-17,22),(78,29,-15,21),(83,25,-11,18),(86,16,-4,14),(87,.2,6,6.2)]

def interp(z, index):
    for a,b in zip(PROFILE,PROFILE[1:]):
        if a[0]<=z<=b[0]:
            t=(z-a[0])/(b[0]-a[0]); return a[index]*(1-t)+b[index]*t
    return PROFILE[0 if z<PROFILE[0][0] else -1][index]

def face_y(x,z):
    w=interp(z,1)*P['head_width']; front=interp(z,2); back=interp(z,3)
    return (front+back)/2-(back-front)/2*max(0,1-(abs(x)/max(.1,w))**2.6)**(1/2.6)

def loft(name, rows, head=False, bucket=parts, exponent=2.):
    # Smooth anatomical z-profile, each row z,halfwidth,front,back.
    rows=catmull(rows,5); n=96; vs=[]; fs=[]
    for row in rows:
        z,w,fr,ba=row
        for j in range(n):
            a=2*math.pi*j/n; si=math.sin(a); co=math.cos(a)
            x=w*math.copysign(abs(si)**(2/exponent),si)
            y=(fr+ba)/2+(ba-fr)/2*math.copysign(abs(co)**(2/exponent),co)
            vs.append((x,y,z))
        i=len(vs)//n-1
        if i:
            for j in range(n): fs.append(((i-1)*n+j,(i-1)*n+(j+1)%n,i*n+(j+1)%n,i*n+j))
    fs.extend([tuple(range(n-1,-1,-1)),tuple((len(rows)-1)*n+j for j in range(n))])
    return mesh_obj(name,vs,fs,bucket,head)

def front_fold(name,xzs,radius=None, offset=-.8):
    pts=[(x,face_y(x,z)+offset,z) for x,z in xzs]
    return stroke(name,pts,(radius or 1.9)*P['wrinkle_radius']/1.9,details,depth=P['fold_depth']/.8)

log('Constructing anatomical volumes')
loft('Broad continuous cranium',[(z,w*P['head_width'],f,b) for z,w,f,b in PROFILE],True,exponent=2.6)
loft('Thick neck and breast',[(1,26,-19,22),(5,27,-20,23),(12,24,-18,22),
    (22,22,-18,21),(32,23,-19,21),(41,25,-18,22),(49,25,-12,20),(56,17,-1,15)],False)
loft('Integrated chamfered oval plinth',[(0,31,-25,25),(.65,32,-26,26),
    (3.3,32,-26,26),(4.6,30.5,-24.5,24.5),(5,28,-22,22)],False)
ell('Lower mandible and chin',(0,-13,43),(23,16,12))
ell('Solid projecting chin',(0,-21,43),(20,12.8,8.5))
ell('Throat transition',(0,-3,34),(21,17,18),head=False)
ell('Nuchal transition',(0,12,46),(23,12.5,19),head=False)
for s in [-1,1]:
    ell('Masseter cheek '+str(s),(s*21,-8,56),(10*P['cheek_width'],12,15),rot=(0,s*-7,s*-7))
    ell('Compressed cheek pad '+str(s),(s*21,-14,63),(9,7,8),rot=(0,s*-15,s*12))
    ell('Short broad muzzle '+str(s),(s*8.5,-25,55),(13*P['muzzle_width'],12,9),rot=(0,s*8,s*-6))
    ell('Heavy orbital brow '+str(s),(s*16,-14.8,71+(s+1)*1.0),(12,5.7*P['brow_weight'],4.8),rot=(0,s*-10,0))
    ell('Lifted outer flew '+str(s),(s*23,-16,53+(s+1)*1.2),(6.5,7.5,8.5),rot=(0,s*-20,0))
ell('Short nasal bridge',(0,-17,66),(8.6,7,12))
ell('Sloping dorsal muzzle bridge',(0,-25,63),(9.3,13,7),rot=(20,0,0))
ell('Continuous muzzle apron',(0,-28,53.6),(16.5,10,7.5))

def nose_deform(v):
    # Rounded trapezoidal nose, broad alae and narrower lower central lobule.
    v.x*=.64+.36*(v.z+1)/2
    if v.y<0: v.y=-abs(v.y)**.65
    v.y-=.06*math.exp(-(v.x/.5)**2)*(1-v.z*v.z)
    return v
ell('Large rounded nasal leather',(0,-34.2,59.5),(P['nose_width'],8.6,8.2),deform=nose_deform)
for s in [-1,1]:
    ell('Nostril wing '+str(s),(s*8.1,-34.0,59.2),(4.0,5.6,4.6))
    stroke('Curled nostril aperture '+str(s),[(s*5.3,-42.2,58.5),(s*6.8,-41.3,60.0),
        (s*8.8,-39.8,60.4),(s*10.3,-38.1,59.0)],1.05,cuts,depth=3.7,taper=.35)
    stroke('Nostril alar scroll '+str(s),[(s*4.9,-41.4,59.7),(s*6.1,-40.4,61.5),
        (s*8.6,-39.1,62.1),(s*10.4,-37.5,60.7)],.8,details,depth=1.3,taper=.4)
stroke('Nasal center seam',[(0,-41.7,53.3),(0,-42.5,55),(0,-42.9,57.2)],.43,cuts,depth=2.6)
stroke('Philtrum',[(0,-37,52.8),(0,-35.4,50.9),(0,-33.9,49)],.44,cuts,depth=2.1)

# Cheek folds rise toward the contracted mouth corners.
for s in [-1,1]:
    shift=P['grin_asymmetry']*(s+1)/2
    stroke('Nasolabial fold '+str(s),[(s*11,-20,70),(s*14,-24,65),
       (s*20,-27,61),(s*24,-23,57+shift),(s*26,-17,57+shift)],2.5,details,depth=.85,taper=.18)
    stroke('Squeezed cheek roll '+str(s),[(s*25,-14,69),(s*28,-15,65),
       (s*27,-18,61),(s*23,-21,60)],2.1,details,depth=.9)

# Organic forehead folds deliberately change direction and branch.
front_fold('Crown skin roll',[(-23,79),(-19,82),(-11,83),(-3,82),(6,83),(15,81),(22,78)],2.1)
front_fold('Broad forehead compression',[(-22,75),(-18,78),(-10,79.7),(-2,78.9),(5,79.8),(13,78),(19,76)],2.1)
front_fold('Inner brow compression',[(-14,73),(-10,75.2),(-3,75),(4,75.6),(10,74.5)],1.8)
front_fold('Left descending forehead fold',[(-23,78),(-24,74),(-22,70),(-24,67)],1.6)
front_fold('Right forked forehead fold',[(19,80),(21,76),(19,73),(23,70)],1.6)
front_fold('Glabellar pinch',[(-4,77),(-5,73),(-4,69),(-5,66)],1.35)
front_fold('Glabellar companion',[(5,76),(6,72),(5,68)],1.15)
front_fold('Left forehead vertical squeeze',[(-19,80),(-18,76),(-19.5,73),(-18,70.5)],1.9,offset=-1.0)
front_fold('Right branched forehead roll',[(17,79),(16,76),(19.5,73.6),(23.5,73)],1.7,offset=-.9)
front_fold('Broken crown pleat',[(-12,84),(-8,82.7),(-3,83.7),(2,82.7)],1.1,offset=-.9)

# Closed squints are apertures cut into the continuous brow, with thick lids.
for s in [-1,1]:
    eye_shape=([(10,68.0),(14,69.3),(18,70.1),(22,71),(24,70.9)] if s==1
        else [(10,67.6),(14,68.2),(18,68.0),(22,67.4),(24,66.4)])
    pts=[(s*x,-20.1+abs(x-17)*.22,z) for x,z in eye_shape]
    stroke('Squint aperture '+str(s),pts,P['eye_aperture'],cuts,depth=5.8,taper=.22)
    stroke('Upper eyelid '+str(s),[(x,y+.9,z+1.35) for x,y,z in pts],1.45,details,depth=1.1,taper=.3)
    stroke('Lower eyelid cushion '+str(s),[(x,y+.9,z-1.15) for x,y,z in pts],1.6,details,depth=1.,taper=.35)

# Folded ears: a padded triangular envelope, not detached ellipsoids.
def ear(s):
    outline=[(24+(x-24)*P['ear_width'],z) for x,z in
        [(24,81),(30,81),(37,78),(37,74),(33,69),(29,65),(26,70),(24,75)]]
    ps=catmull([(s*x,-4.5-(81-z)*.21,z) for x,z in outline+[outline[0]]],6)[:-1]
    center=Vector((s*31,-6,74)); vs=[]; fs=[]; n=len(ps)
    for k in range(9):
        t=k/8
        # front center at -10; edge joined to back.
        for p in ps:
            v=center+(p-center)*(.04+.96*t)
            v.y-=2.7*(1-t*t)
            vs.append(v)
        if k:
            for j in range(n): fs.append(((k-1)*n+j,(k-1)*n+(j+1)%n,k*n+(j+1)%n,k*n+j))
    fs.append(tuple(range(n-1,-1,-1)))
    backidx=len(vs); vs.append((s*31,1.5,74))
    for j in range(n): fs.append((8*n+j,8*n+(j+1)%n,backidx))
    mesh_obj('Folded triangular ear '+str(s),vs,fs)
    stroke('Ear folded leading roll '+str(s),[(s*25,-6.5,80),(s*30,-8,79),
       (s*34,-9.3,76),(s*31,-10.6,70),(s*29,-10.5,67)],2.4,details)
    ell('Closed ear flap '+str(s),(s*31,-7.7,75),(4.8,3.7,6.2),details,rot=(0,s*20,0))
    stroke('Ear short fold crease '+str(s),[(s*26,-7.7,78),(s*27,-10.1,75),
       (s*28,-11.8,72)],.5,cuts,depth=1.8)
for s in [-1,1]: ear(s)

def mouth_z(x):
    t=abs(x)/24
    asym=P['grin_asymmetry']*x/24
    return 47.5+9*t*t+asym, 41.5+12.0*t*t+asym
def mouth_back(x):
    t=abs(x)/24
    front=-33+17.4*t**1.6
    backing=-29+14*t**1.65
    return front+(backing-front)*P['mouth_depth']

# Custom swept smile cutter. Full backing wall securely carries the teeth.
vs=[]; fs=[]; N=100
outline=[]
for i in range(N):
    a=2*math.pi*i/N; x=24*math.cos(a); hi,lo=mouth_z(x)
    z=(hi+lo)/2+(hi-lo)/2*math.sin(a)
    outline.append((x,z))
for rear in [False,True]:
    for x,z in outline: vs.append((x,mouth_back(x) if rear else -47,z))
for i in range(N): fs.append((i,(i+1)%N,(i+1)%N+N,i+N))
fs += [tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]
mouth=mesh_obj('Swept asymmetric smile cavity',vs,fs,cuts)
bpy.context.view_layer.objects.active=mouth; mouth.select_set(True)
bev=mouth.modifiers.new('Rounded mouth recess','BEVEL'); bev.width=.7; bev.segments=3
bpy.ops.object.modifier_apply(modifier=bev.name)

for upper in [True,False]:
    pts=[]
    for i in range(17):
        x=-23.5+i*47/16; hi,lo=mouth_z(x)
        pts.append((x,mouth_back(x)-1.1,hi+.1 if upper else lo-.1))
    stroke('Upper gum' if upper else 'Lower gum',pts,1.25,additions,depth=1.8,taper=.6)
    pairs=P['upper_tooth_pairs'] if upper else P['lower_tooth_pairs']
    for i in range(-pairs,pairs+1):
        x=i*P['tooth_spacing']; hi,lo=mouth_z(x)
        z=hi-1.1 if upper else lo+.95
        canine=upper and abs(i)==5
        height=(P['tooth_height'] if upper else 1.9)*(1.32 if canine else 1)
        if canine:z-=.35
        def crown(v):
            v.x=math.copysign(abs(v.x)**.7,v.x)
            v.z=math.copysign(abs(v.z)**.65,v.z)
            return v
        ell(('Upper' if upper else 'Lower')+' rooted tooth %02d'%(i+8),
            (x,mouth_back(x)-.55,z), (P['tooth_width']/2,P['tooth_projection']-.55,height/2),additions,
            rot=(0,(-1 if upper else 1)*x*.9,0),deform=crown)

# Lip edges frame the tooth rows but the high outer corner is doglike, not human.
for upper in [True,False]:
    pts=[]
    for i in range(15):
        x=-24+i*48/14; hi,lo=mouth_z(x)
        y=-33.0+17.4*(abs(x)/24)**1.6
        pts.append((x,y,hi+1.0 if upper else lo-1.0))
    stroke('Upper pulled lip' if upper else 'Lower grinning lip',pts,1.6 if upper else 1.8,additions,depth=1.1,taper=.7)

# Neck skin folds run into the bust rather than ending as loose ornaments.
for s in [-1,1]:
    stroke('Neck dewlap fold '+str(s),[(s*18,-10.2,31),(s*18,-12.0,24),
       (s*15,-13.1,16),(s*10,-17.5,9)],3.0,details,head=False,depth=.6,taper=.10)

# Apply the photographic head tilt to anatomy, including all cutters and teeth.
pivot=Vector((0,0,59))
rotation=Matrix.Rotation(math.radians(P['head_roll']),4,'Y') @ Matrix.Rotation(math.radians(P['head_pitch']),4,'X') @ Matrix.Rotation(math.radians(P['head_yaw']),4,'Z')
xf=Matrix.Translation(pivot) @ rotation @ Matrix.Translation(-pivot)
for ob in head_objects: ob.matrix_world=xf @ ob.matrix_world

# Gravity-aware, sloping root buttresses. These sit behind the visible crowns.
# They bridge the curved backing wall and start lower at the rear, so crown
# tips are never separate tiny islands in early horizontal printing layers.
root_back=(rotation.to_3x3()@Vector((0,1,0)));root_back.z=0;root_back.normalize()
root_side=Vector((root_back.y,-root_back.x,0))
for tooth in list(additions):
    if 'rooted tooth' not in tooth.name:continue
    c=tooth.matrix_world.translation.copy()
    zmin=min((tooth.matrix_world@v.co).z for v in tooth.data.vertices)
    low=zmin-.25;high=c.z+.65
    rear=c+root_back*P['tooth_root_run']
    rear_low=low-P['tooth_root_run']*P['tooth_root_slope']
    ring=[Vector((c.x,c.y,low)),Vector((c.x,c.y,high)),
          Vector((rear.x,rear.y,high)),Vector((rear.x,rear.y,rear_low))]
    verts=[]
    for sign in [-1,1]:
        for p in ring:verts.append(p+root_side*(sign*P['tooth_width']*.44))
    mesh_obj(tooth.name+' | sloped integral backing',verts,
        [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],additions,False)

def copy_join(objects,name):
    copies=[]
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:
        c=ob.copy(); c.data=ob.data.copy(); bpy.context.scene.collection.objects.link(c)
        copies.append(c); c.select_set(True)
    bpy.context.view_layer.objects.active=copies[0]
    bpy.ops.object.join(); ob=bpy.context.object; ob.name=name
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    return ob
def remesh(ob,size,smooth=0):
    bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('Unified watertight skin %.2f mm'%size,'REMESH')
    mod.mode='VOXEL'; mod.voxel_size=size; mod.use_smooth_shade=True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    if smooth:
        mod=ob.modifiers.new('Relax blended anatomical transitions','SMOOTH');mod.factor=.62;mod.iterations=smooth
        bpy.ops.object.modifier_apply(modifier=mod.name)
def difference(ob,cut):
    bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('True recessed expression','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cut,do_unlink=True)

log('Consolidating continuous skin')
dog=copy_join(parts,'GRINNING DOG | one printable solid')
remesh(dog,.62,65)
log('Conforming forehead, facial and neck skin rolls to the actual skin surface')
tree=BVHTree.FromObject(dog,bpy.context.evaluated_depsgraph_get())
prefixes=('Nasolabial','Squeezed cheek','Outer cheek','Neck dewlap','Outer neck',
          'Crown skin','Broad forehead','Inner brow','Left descending','Right forked',
          'Glabellar','Left forehead','Right branched','Broken crown','Upper eyelid','Lower eyelid')
for ob in details:
    if not ob.name.startswith(prefixes):continue
    inv=ob.matrix_world.inverted();direction=(ob.matrix_world.to_3x3()@Vector((0,1,0))).normalized()
    verts=list(ob.data.vertices);rings=[];offsets=[]
    for start in range(0,len(verts),12):
        ring=verts[start:start+12]
        center=sum((v.co for v in ring),Vector())/len(ring)
        origin=ob.matrix_world@Vector((center.x,-120,center.z))
        hit,normal,index,distance=tree.ray_cast(origin,direction,250)
        shift=0.
        if hit is not None:
            local=inv@hit
            limit=3.0 if ob.name.startswith('Neck') else 4.0
            shift=max(-limit,min(limit,local.y+.8-center.y))
        rings.append(ring);offsets.append(shift)
    offsets=gaussian_filter1d(np.asarray(offsets),2.5,mode='nearest')
    for ring,shift in zip(rings,offsets):
        for v in ring:v.co.y+=float(shift)
    ob.data.update()
log('Blending embedded skin folds into anatomical envelope')
old=dog
dog=copy_join([old]+details,'GRINNING DOG | folded continuous skin')
bpy.data.objects.remove(old,do_unlink=True)
remesh(dog,max(.27,ARGS.voxel*1.15),16)
log('Cutting robust geometric whisker follicles into the muzzle')
tree=BVHTree.FromObject(dog,bpy.context.evaluated_depsgraph_get())
for s in [-1,1]:
    for n,(x,z) in enumerate([(13.5,58),(16,58.6),(17.7,56.7)]):
        origin=xf@Vector((s*x,-120,z));direction=(rotation.to_3x3()@Vector((0,1,0))).normalized()
        hit,normal,index,distance=tree.ray_cast(origin,direction,250)
        if hit is not None:
            pos=xf.inverted()@hit;pos.y-=.42
            pore=ell('Whisker follicle %s %s'%(s,n),pos,(.58,1.15,.58),cuts)
            pore.matrix_world=xf@pore.matrix_world
log('Carving mouth, nostrils, eyes and ear interiors')
cut=copy_join(cuts,'Combined recessed feature tooling')
difference(dog,cut)
log('Integrating lip, gum and rooted tooth geometry')
dog=copy_join([dog]+additions,'GRINNING DOG | one printable solid')
# Remove obsolete intermediate solid, now replaced by its copy.
for ob in list(bpy.context.scene.collection.objects):
    if ob.type=='MESH' and ob!=dog and ob.name not in source.objects:
        bpy.data.objects.remove(ob,do_unlink=True)
remesh(dog,ARGS.voxel,2)

# Trim the voxelized pedestal to a mathematically planar bed contact.
bm=bmesh.new();bm.from_mesh(dog.data)
geom=list(bm.verts)+list(bm.edges)+list(bm.faces)
ret=bmesh.ops.bisect_plane(bm,geom=geom,dist=.00001,plane_co=(0,0,.35),plane_no=(0,0,1),clear_inner=True,clear_outer=False)
boundary=[e for e in bm.edges if e.is_boundary]
if boundary: bmesh.ops.holes_fill(bm,edges=boundary,sides=0)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.to_mesh(dog.data);bm.free()
bottom=min(v.co.z for v in dog.data.vertices); top=max(v.co.z for v in dog.data.vertices)
factor=90/(top-bottom)
for v in dog.data.vertices:
    v.co.z-=bottom;v.co*=factor
dog.data.update()
# Adaptive collapse keeps the 0.2 mm sculpted features while avoiding millions
# of redundant facets on the smooth skull, neck and plinth.
dog.data.calc_loop_triangles()
triangles=len(dog.data.loop_triangles)
if triangles>600000:
    bpy.context.view_layer.objects.active=dog
    dec=dog.modifiers.new('Print-resolution surface optimization','DECIMATE')
    dec.decimate_type='COLLAPSE';dec.ratio=600000/triangles;dec.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=dec.name)
dog.data.update();bpy.context.view_layer.update()
# Collapse can shift the mathematically flat bed by a few ten-thousandths mm.
for v in dog.data.vertices:
    if v.co.z<.003:v.co.z=0
exact_height=max(v.co.z for v in dog.data.vertices)
for v in dog.data.vertices:v.co.z*=90/exact_height
dog.data.update();bpy.context.view_layer.update()
for p in dog.data.polygons:p.use_smooth=True
for ob in source.objects: ob.hide_render=True;ob.hide_set(True)
source.hide_render=True;source.hide_viewport=True

clay=bpy.data.materials.new('Untextured warm grey clay | all facial features geometry');clay.diffuse_color=(.46,.43,.38,1)
clay.use_nodes=True
bs=clay.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.46,.43,.38,1);bs.inputs['Roughness'].default_value=.7
dog.data.materials.clear();dog.data.materials.append(clay)
scene=bpy.context.scene
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.001;scene.unit_settings.length_unit='MILLIMETERS'
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=ARGS.samples
scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=8
scene.render.resolution_x=ARGS.resolution;scene.render.resolution_y=ARGS.resolution;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.world.color=(.2,.2,.2)
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.19,.205,.23,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.45
scene.view_settings.view_transform='Filmic';scene.view_settings.look='Medium High Contrast';scene.view_settings.exposure=-.1

def aim(ob,at):ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,power,size):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size
    ob=bpy.data.objects.new(name,data);stage.objects.link(ob);ob.location=loc;aim(ob,(0,-5,50))
area('Large soft key',(-65,-100,150),180000,65)
area('Soft fill',(90,-60,95),60000,75)
area('Rim light',(25,70,125),160000,65)
bpy.ops.mesh.primitive_plane_add(size=2000, location=(0,0,-.12))
ground=bpy.context.object;ground.name='Studio floor | render only';move_coll(ground,stage)
mat=bpy.data.materials.new('Charcoal studio');mat.diffuse_color=(.075,.087,.105,1);mat.use_nodes=True
mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.075,.087,.105,1)
mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.85;ground.data.materials.append(mat)
camdata=bpy.data.cameras.new('Orthographic inspection camera');cam=bpy.data.objects.new('Orthographic inspection camera',camdata);stage.objects.link(cam)
camdata.type='ORTHO';camdata.ortho_scale=110;camdata.lens=55;camdata.clip_start=.1;camdata.clip_end=2000;scene.camera=cam
VIEWS={'front':((0,-200,82),(0,-2,45)),
       'reference_angle':((58,-195,112),(0,-3,47)),
       'three_quarter':((-140,-180,105),(0,0,45)),
       'side':((220,0,83),(0,0,45))}

bm=bmesh.new();bm.from_mesh(dog.data)
statistics=dict(vertices=len(bm.verts),edges=len(bm.edges),faces=len(bm.faces),
    boundary_edges=sum(e.is_boundary for e in bm.edges),nonmanifold_edges=sum(not e.is_manifold for e in bm.edges),
    volume_mm3=bm.calc_volume(signed=True),dimensions_mm=[float(t) for t in dog.dimensions],
    voxel_mm_before_scaling=ARGS.voxel,final_scale=factor)
bm.free();(OUT/'build_statistics.json').write_text(json.dumps(statistics,indent=2))
(OUT/'parameters.json').write_text(json.dumps(P,indent=2));shutil.copyfile(__file__,OUT/'build.py')
bpy.ops.object.select_all(action='DESELECT');dog.select_set(True);bpy.context.view_layer.objects.active=dog
bpy.ops.export_mesh.stl(filepath=str(ROOT/'grinning_dog.stl'),use_selection=True,use_scene_unit=False,ascii=False)
cam.location=VIEWS['reference_angle'][0];aim(cam,VIEWS['reference_angle'][1])
for screen in bpy.data.screens:
    for area_ in screen.areas:
        if area_.type=='VIEW_3D':
            sp=area_.spaces.active;sp.clip_end=2000;sp.clip_start=.01
            sp.region_3d.view_distance=140;sp.region_3d.view_location=(0,-4,46)
            sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion();sp.region_3d.view_perspective='ORTHO'
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'grinning_dog.blend'))
for view in ([] if ARGS.skip_render else ARGS.views):
    cam.location=VIEWS[view][0];aim(cam,VIEWS[view][1])
    scene.render.filepath=str(OUT/(view+'.png'))
    log('Rendering '+view);bpy.ops.render.render(write_still=True)
    shutil.copyfile(OUT/(view+'.png'),ROOT/'renders'/(view+'.png'))
cam.location=VIEWS['reference_angle'][0];aim(cam,VIEWS['reference_angle'][1])
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'grinning_dog.blend'))
log('BUILD COMPLETE '+json.dumps(statistics))
