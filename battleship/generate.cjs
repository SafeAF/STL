'use strict';
const fs=require('node:fs');
const path=require('node:path');
function build() {
  const L=711.2, B=120.65, H=38.1, files={}, parts={}, layout=[], checks=[];
  const nfmt=n=>Number(n.toFixed(5)).toString();
  const vfmt=v=>v.map(nfmt).join(" ");
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const sub=(a,b)=>a.map((x,i)=>x-b[i]);
  const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
  function loft(rings) {
    const n=rings[0].length, v=rings.flat(), f=[];
    for(let j=1;j<n-1;j++) f.push([0,j+1,j]);
    for(let k=0;k<rings.length-1;k++) for(let j=0;j<n;j++){
      let a=k*n+j,b=k*n+(j+1)%n,c=b+n,d=a+n;f.push([a,b,c],[a,c,d]);
    }
    let t=(rings.length-1)*n;
    for(let j=1;j<n-1;j++) f.push([t,t+j,t+j+1]);
    return {v,f};
  }
  const chamfer=(l,w,c)=>[[-l/2+c,-w/2],[l/2-c,-w/2],[l/2,-w/2+c],[l/2,w/2-c],[l/2-c,w/2],[-l/2+c,w/2],[-l/2,w/2-c],[-l/2,-w/2+c]];
  const ellipse=(l,w,n=24)=>Array.from({length:n},(_,i)=>[l/2*Math.cos(i*2*Math.PI/n),w/2*Math.sin(i*2*Math.PI/n)]);
  const ring=(p,z)=>p.map(([x,y])=>[x,y,z]);
  const shape=(rows,fn)=>loft(rows.map(([l,w,z,c])=>ring(fn(l,w,c),z)));
  const ch=rows=>shape(rows,chamfer);
  const el=rows=>shape(rows,(l,w)=>ellipse(l,w));
  function validate(name,m){
    let edge=new Map(),vol=0;
    for(const f of m.f){
      const [a,b,c]=f.map(i=>m.v[i]);const nn=cross(sub(b,a),sub(c,a));
      if(Math.hypot(...nn)<1e-8)throw Error(name+" degenerate face");
      vol+=dot(a,cross(b,c))/6;
      for(let j=0;j<3;j++){let p=f[j],q=f[(j+1)%3],key=[Math.min(p,q),Math.max(p,q)].join(":");let e=edge.get(key)||[0,0];e[0]++;e[1]+=p<q?1:-1;edge.set(key,e);}
    }
    if(vol<=0||[...edge.values()].some(e=>e[0]!==2||e[1]!==0))throw Error(name+" not closed/oriented "+vol);
    let dims=[0,1,2].map(i=>Math.max(...m.v.map(v=>v[i]))-Math.min(...m.v.map(v=>v[i])));
    checks.push({name,triangles:m.f.length,dimensions_mm:dims.map(x=>+nfmt(x)),volume_mm3:+vol.toFixed(2)});
    return dims;
  }
  function stl(name,m){
    return `solid ${name}\n`+m.f.map(f=>{let [a,b,c]=f.map(i=>m.v[i]);let nn=cross(sub(b,a),sub(c,a)),s=Math.hypot(...nn);return `facet normal ${vfmt(nn.map(x=>x/s))}\n outer loop\n  vertex ${vfmt(a)}\n  vertex ${vfmt(b)}\n  vertex ${vfmt(c)}\n endloop\nendfacet`;}).join("\n")+`\nendsolid ${name}\n`;
  }
  function part(name,m){
    let d=validate(name,m);if(d[0]>220||d[1]>220||d[2]>250)throw Error("print size");
    if(Math.abs(Math.min(...m.v.map(v=>v[2])))>1e-7)throw Error("not on bed");
    parts[name]=m;files["parts/"+name+".stl"]=stl(name,m);
  }
  // Main gun replicas are solid, nonfunctional decorative rods; separate for easy vertical printing.
  part("main_turret",ch([[60,52,0,7],[60,52,3,7],[56,49,16,7],[47,43,20,7]]));
  part("main_barrel",el([[8,8,0],[8,8,10],[6,6,12],[4.6,4.6,46],[4.6,4.6,49]]));
  part("barbette_low",el([[55,55,0],[55,55,5],[52,52,7]]));
  part("barbette_high",el([[55,55,0],[55,55,24],[52,52,26]]));
  part("deckhouse",ch([[160,72,0,14],[160,72,3,14],[154,68,15,13]]));
  part("bridge_tower",ch([[48,44,0,7],[48,44,13,7],[39,36,16,6],[39,36,35,6],[44,42,37,6],[44,42,40,6],[38,36,43,6]]));
  part("bridge_cap",ch([[52,50,0,8],[52,50,4,8],[48,46,11,8],[54,52,13,8],[54,52,16,8]]));
  part("funnel",el([[32,26,0],[32,26,4],[25,20,7],[25,20,37],[30,25,40],[30,25,44]]));
  part("aft_director",ch([[35,33,0,5],[35,33,4,5],[29,27,8,5],[29,27,22,5],[36,32,25,5],[36,32,28,5]]));
  part("secondary_turret",ch([[24,20,0,4],[24,20,3,4],[22,18,10,4],[18,16,12,4]]));
  part("secondary_barrel",el([[4.5,4.5,0],[4.5,4.5,5],[3,3,7],[2.7,2.7,23]]));
  part("lifeboat",ch([[25,9,0,3],[31,13,4,5],[34,14,6,5]]));
  part("ventilator",el([[12,12,0],[12,12,3],[7,7,5],[7,7,10],[11,11,12],[11,11,14]]));
  part("mast_platform",el([[23,23,0],[23,23,3],[21,21,5]]));
  part("mast_rod",el([[4,4,0],[4,4,50],[3,3,56]]));
  part("rangefinder",ch([[10,33,0,2],[10,33,5,2],[8,31,7,2]]));
  // Symmetrized planform traced approximately from overhead photograph, scaled to measured dimensions.
  const stations=[[0,0],[.025,.23],[.05,.38],[.10,.60],[.15,.77],[.20,.89],[.25,.96],[.32,.99],[.42,1],[.50,1],[.60,.99],[.70,.97],[.76,.94],[.82,.85],[.87,.70],[.92,.50],[.96,.30],[.985,.13],[1,0]];
  const outline=[[0,0],...stations.slice(1,-1).map(([x,w])=>[x*L,-w*B/2]),[L,0],...stations.slice(1,-1).reverse().map(([x,w])=>[x*L,w*B/2])];
  // Convex station outline, flat deck z=0, simplified underbody taper; reference only.
  const hull=loft([outline.map(([x,y])=>[L/2+(x-L/2)*.975,y*.72,-H]),outline.map(([x,y])=>[x,y,-H+10]),ring(outline,0)]);
  validate("wood_hull_reference",hull);
  function place(name,id,x,y,z,orientation="up",material="gray"){
    layout.push({id,part:name,x,y,z,orientation,material});
  }
  const main=[["A",145,7,"forward"],["B",231,26,"forward"],["Y",575,7,"aft"]];
  for(const [id,x,z,dir] of main){
    place(z===26?"barbette_high":"barbette_low",id+"_base",x,0,0);
    place("main_turret",id+"_housing",x,0,z,dir==="aft"?"reverse":"up");
    for(let i=-1;i<=1;i++)place("main_barrel",id+"_barrel_"+(i+2),x+(dir==="aft"?28:-28),i*13,z+10,dir);
  }
  place("deckhouse","main_deckhouse",365,0,0);
  place("bridge_tower","bridge_tower",309,0,15);
  place("bridge_cap","bridge_cap",309,0,58);
  place("rangefinder","bridge_rangefinder",309,0,74);
  place("funnel","forward_funnel",365,0,15);
  place("funnel","aft_funnel",417,0,15);
  place("aft_director","aft_director",475,0,0);
  place("rangefinder","aft_rangefinder",475,0,28);
  place("mast_rod","mast",338,0,15);
  place("mast_platform","lookout",338,0,65);
  for(const x of [280,455])for(const side of [-1,1]){
    const id="secondary_"+x+"_"+(side<0?"P":"S");
    place("secondary_turret",id,x,side*43,0);
    place("secondary_barrel",id+"_barrel",x,side*52,6,side<0?"port":"starboard");
  }
  for(const side of [-1,1]){
    place("lifeboat","boat_"+side,395,side*26,15,"up","boat");
    for(const x of [89,520])place("ventilator","vent_"+x+"_"+side,x,side*18,0);
  }
  function rotate([x,y,z],dir){
    if(dir==="forward")return [-z,y,x];
    if(dir==="aft")return [z,y,-x];
    if(dir==="port")return [x,-z,y];
    if(dir==="starboard")return [x,z,-y];
    if(dir==="reverse")return [-x,-y,z];
    return [x,y,z];
  }
  let obj="# Decorative battleship assembly, coordinates in millimeters, deck Z=0; bow X=0\nmtllib battleship.mtl\n", offset=1;
  function addObj(id,m,mat,fn){
    obj+=`o ${id}\nusemtl ${mat}\n`+m.v.map(v=>"v "+vfmt(fn(v))).join("\n")+"\n"+m.f.map(f=>"f "+f.map(i=>i+offset).join(" ")).join("\n")+"\n";offset+=m.v.length;
  }
  addObj("wood_hull_reference",hull,"wood",v=>v);
  for(const p of layout)addObj(p.id,parts[p.part],p.material,v=>rotate(v,p.orientation).map((n,i)=>n+[p.x,p.y,p.z][i]));
  files["battleship.obj"]=obj;
  files["battleship.mtl"]="newmtl wood\nKd 0.71 0.47 0.25\nKa 0.2 0.14 0.08\nNs 18\n\nnewmtl gray\nKd 0.36 0.40 0.43\nKa 0.10 0.11 0.12\nNs 30\n\nnewmtl boat\nKd 0.69 0.54 0.33\nKa 0.20 0.15 0.09\nNs 15\n";
  files["layout.json"]=JSON.stringify({units:"mm",hull:{length:L,beam:B,depth:H,stations},instances:layout},null,2)+"\n";
  files["mesh_checks.json"]=JSON.stringify(checks,null,2)+"\n";
  const bom=Object.keys(parts).map(p=>`| ${p} | ${layout.filter(i=>i.part===p).length} | ${checks.find(c=>c.name===p).dimensions_mm.join(" × ")} |`).join("\n");
  files["README.md"]=`# Chooch-class battleship — v0.1\n\nA fictional, nonfunctional WWII-inspired display model using the existing carved wooden hull and printed deck fittings. All dimensions are in millimeters. Hull: 711.2 × 120.65 × 38.1 (28 × 4.75 × 1.5 inches). Bow is the pointed upper end of the overhead reference photograph; X is distance aft of bow, Y is transverse, Z=0 is the wood deck. The more rounded end is treated as the stern. The hull reference is symmetrized from the photograph, not a measured scan; the underwater profile is an approximation. Do not print the wooden hull.\n\n## Files\n\n- \`battleship.obj\` + \`battleship.mtl\`: assembled editable mesh, separate named objects, color materials. Raw OBJ coordinates are in mm.\n- \`make_blend.py\`: Blender importer that creates a native scene with separate components and correctly scaled metric units.\n- \`parts/*.stl\`: individual closed meshes, millimeter coordinates, base at Z=0, intended for FDM slicing.\n- \`layout.json\`: station offsets and exact placement coordinates.\n- \`generate.cjs\`: reproducible Node.js geometry source; no dependencies.\n- \`mesh_checks.json\`: geometric validation results (oriented closed edges, positive signed volume, nondegenerate triangles, bounding dimensions). This is not a slicer or physical print test.\n\n## On Debian\n\n\`\`\`sh\ncd battleship\nblender -b --factory-startup --python make_blend.py\n# Open battleship.blend in Blender.\n# Regenerate meshes after modifying parameters:\nnode generate.cjs\n\`\`\`\n\n## Print list\n\n| STL | Quantity | Bounding dimensions (mm) |\n|---|---:|---|\n${bom}\n\nAll individual parts fit a nominal 220 × 220 × 250 mm Ender 3 V2 envelope. Import at 100% scale. Start with one turret and one barrel as a test. Suggested 0.4 mm nozzle, 0.16–0.20 mm layers, 3 walls, 15–20% infill; use a brim for slender parts and inspect overhangs in slicer. Print barrels upright or substitute solid brass rod. All armament is purely cosmetic, solid and nonfunctional. Barrel-to-turret joins are flat glue joints, not mechanically keyed. Turrets sit on separate barbettes; v0.1 uses fixed glue placement rather than rotation hardware. Lifeboats and funnels are solid stylized pieces, not hollow detailed replicas.\n\n## Layout and assembly\n\n1. Measure the hull centerline and deck width at each station in \`layout.json\`; especially around 145, 231, 280, 455, and 575 mm from bow. The image is not orthorectified and cannot establish exact edge clearances. Dry fit before drilling or gluing.\n2. Mark centerline; locate A (145 mm), B (231 mm), Y (575 mm). Glue low/high/low barbette in that order. B is raised 19 mm relative to A. Glue triple solid barrels at the front faces of A/B and rear face of Y. Use the assembly model as reference.\n3. Center the 160 mm deckhouse at X=365 mm; bridge at X=309, funnels at X=365 and 417, aft director at X=475. Fit small side turrets at X=280/455, Y=±43. Secondary barrel tips may project over the edge intentionally; check housing clearance before assembly.\n4. Add mast, rangefinders, boats, vents. Optional brass-wire rails and anchor chains can be fabricated separately. Use epoxy or CA on clean unfinished wood/printed plastic. Paint hull sides gray and leave deck natural, or paint entire hull; mask bonding surfaces.\n5. No flotation, stability, watertightness, structural strength, slicer behavior or fit testing has been performed. Display model only; if adapting for water, evaluate separately.\n\n## Next iteration\n\nRefine the actual station widths using calipers/tape; add recessed bridge windows, detailed open funnels, hatches, anchor fittings, printed drilling template, optional keyed barrel sockets and turret rotation. This is an initial modular mockup, not a historically exact ship.\n`;
  files["make_blend.py"]=`"""Import the generated OBJ and save a native metric Blender scene."""
from pathlib import Path
import bpy
from mathutils import Vector
root = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
# OBJ importer uses Y-up conventions by default; preserve the authored Z-up axes.
if hasattr(bpy.ops.wm, "obj_import"):
    bpy.ops.wm.obj_import(filepath=str(root / "battleship.obj"), forward_axis='NEGATIVE_Y', up_axis='Z')
else:
    bpy.ops.import_scene.obj(filepath=str(root / "battleship.obj"), axis_forward='-Y', axis_up='Z')
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'MILLIMETERS'
scene.unit_settings.scale_length = 0.001
# One Blender unit = one mm, as in the source geometry.
for obj in scene.objects:
    obj.select_set(False)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            r = area.spaces.active.region_3d
            r.view_location = Vector((355.6, 0, 15))
            r.view_distance = 920
            r.view_rotation = Vector((0.6, -1, 0.7)).to_track_quat('Z','Y')
            r.view_perspective = 'ORTHO'
            area.spaces.active.clip_end = 10000
            area.spaces.active.shading.color_type = 'MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(root / "battleship.blend"))
`;
  return {files,checks,layout};
}
const {files}=build();
for(const [name,body] of Object.entries(files)){const p=path.join(__dirname,name);fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,body);}
console.log('Generated '+Object.keys(files).length+' files');
