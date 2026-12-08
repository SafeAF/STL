"""Small solid-modeling library. Local part coordinates are millimeters, bed Z=0."""
import bpy, bmesh, math, struct
from mathutils import Vector

def activate(ob):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
    bpy.context.view_layer.objects.active=ob

def apply_transform(ob):
    activate(ob); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return ob

def box(size, pos=(0,0,0), mat=None, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    ob=bpy.context.object; ob.dimensions=size
    activate(ob); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat: ob.data.materials.append(mat)
    if bevel:
        mod=ob.modifiers.new('Machined edge bevel','BEVEL'); mod.width=bevel;mod.segments=2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return apply_transform(ob)

def cylinder(d, h, pos=(0,0,0), mat=None, axis='Z', vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=d/2, depth=h, location=pos)
    ob=bpy.context.object
    if axis=='X': ob.rotation_euler.y=math.pi/2
    if axis=='Y': ob.rotation_euler.x=math.pi/2
    if mat: ob.data.materials.append(mat)
    return apply_transform(ob)

def polygon(l,w,c):
    return [(-l/2+c,-w/2),(l/2-c,-w/2),(l/2,-w/2+c),(l/2,w/2-c),
            (l/2-c,w/2),(-l/2+c,w/2),(-l/2,w/2-c),(-l/2,-w/2+c)]

def loft(rows, mat=None, ellipse=False, n=64):
    vertices=[]
    for l,w,z,c in rows:
        points=[(l/2*math.cos(i*2*math.pi/n),w/2*math.sin(i*2*math.pi/n)) for i in range(n)] if ellipse else polygon(l,w,c)
        vertices.extend((x,y,z) for x,y in points)
    n=n if ellipse else 8; faces=[tuple(reversed(range(n)))]
    for k in range(len(rows)-1):
        for j in range(n):
            a=k*n+j;b=k*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    faces.append(tuple((len(rows)-1)*n+j for j in range(n)))
    mesh=bpy.data.meshes.new('Parametric loft');mesh.from_pydata(vertices,[],faces);mesh.update()
    ob=bpy.data.objects.new('loft',mesh);bpy.context.scene.collection.objects.link(ob)
    if mat: ob.data.materials.append(mat)
    return ob

def boolean(base, other, operation='UNION'):
    activate(base)
    # Keep operand materials, including the dark bottoms of geometric recesses.
    for mat in other.data.materials:
        if mat.name not in base.data.materials: base.data.materials.append(mat)
    mod=base.modifiers.new(operation.title(), 'BOOLEAN');mod.operation=operation
    mod.solver='EXACT';mod.object=other
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(other,do_unlink=True)
    return base

def union(base,*others):
    for other in others: boolean(base,other)
    return base

def cut(base,other): return boolean(base,other,'DIFFERENCE')

def bevel_edges(ob,width=.4):
    activate(ob)
    mod=ob.modifiers.new('Armor edge easing','BEVEL');mod.width=width;mod.segments=2
    mod.limit_method='ANGLE';mod.angle_limit=.2
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return ob

def shift(ob, offset):
    for v in ob.data.vertices:v.co+=Vector(offset)
    return ob

def finalize(ob):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    return ob

def export_stl(ob,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    ob.data.calc_loop_triangles()
    with path.open('wb') as f:
        f.write(b'Chooch v0.2 solid display model; mm'.ljust(80,b'\0'))
        f.write(struct.pack('<I',len(ob.data.loop_triangles)))
        for tri in ob.data.loop_triangles:
            coords=[ob.data.vertices[i].co for i in tri.vertices]
            normal=(coords[1]-coords[0]).cross(coords[2]-coords[0]).normalized()
            f.write(struct.pack('<12fH',*normal,*coords[0],*coords[1],*coords[2],0))

def rod_between(name,a,b,d,mat,collection):
    a,b=Vector(a),Vector(b)
    ob=cylinder(d,(b-a).length,mat=mat,vertices=16)
    # cylinder is centered at origin.
    ob.name=name;ob.location=(a+b)/2
    ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    for col in list(ob.users_collection):col.objects.unlink(ob)
    collection.objects.link(ob)
    ob['fabrication']='Metal/wire reference; excluded from STL inventory'
    return ob
