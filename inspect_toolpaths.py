"""Inspect Slic3r's actual extrusion paths; no third-party packages installed.
Usage: python3 inspect_toolpaths.py verification/grinning_dog_pass05.gcode
Raster island checks are an inspection aid, not physical print certification.
"""
import sys, re, json, math
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import label, binary_dilation
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

ROOT=Path(__file__).resolve().parent
PATH=ROOT/(sys.argv[1] if len(sys.argv)>1 else 'verification/grinning_dog.gcode')
DEST=PATH.with_suffix('')
xyz=np.zeros(3);e=0.;absolute=True;relative_e=False;layers=defaultdict(list)
volumes=defaultdict(float);counts=defaultdict(int);bad=0
for line in PATH.open():
    code,_,comment=line.strip().partition(';');fields=code.split()
    if not fields:continue
    op=fields[0]
    if op=='G90':absolute=True;continue
    if op=='G91':absolute=False;continue
    if op=='M82':relative_e=False;continue
    if op=='M83':relative_e=True;continue
    vals={a[0]:float(a[1:]) for a in fields[1:] if len(a)>1 and a[0] in 'XYZEF'}
    if op=='G92':
        if 'E' in vals:e=vals['E']
        continue
    if op not in ['G0','G1']:continue
    nxt=xyz.copy()
    for j,k in enumerate('XYZ'):
        if k in vals:nxt[j]=vals[k]+(0 if absolute else xyz[j])
    de=vals.get('E',0) if relative_e else vals.get('E',e)-e
    if 'E' in vals:e=vals['E'] if not relative_e else e+vals['E']
    if de>0 and np.linalg.norm(nxt[:2]-xyz[:2])>.001:
        kind=('support' if 'support' in comment else 'skirt' if 'skirt' in comment else
              'external' if 'external perimeter' in comment else 'perimeter' if 'perimeter' in comment else 'infill')
        row=(float(xyz[0]),float(xyz[1]),float(nxt[0]),float(nxt[1]),kind)
        layers[round(float(nxt[2]),4)].append(row)
        volumes[kind]+=de*math.pi*(1.75/2)**2;counts[kind]+=1
        if not np.all(np.isfinite(nxt)) or not(0<=min(nxt[:2]) and max(nxt[:2])<=220 and 0<=nxt[2]<=90.2):bad+=1
    xyz=nxt

zs=sorted(layers);model_zs=[z for z in zs if any(r[4] not in ['support','skirt'] for r in layers[z])]
pitch=.12;origin=60.;shape=(850,850)
prev=np.zeros(shape,dtype=bool);events=[];max_islands=0;area_events=[]
island_counts=[]
for z in model_zs:
    im=Image.new('1',shape[::-1]);draw=ImageDraw.Draw(im)
    for x0,y0,x1,y1,kind in layers[z]:
        if kind in ['support','skirt']:continue
        draw.line((round((x0-origin)/pitch),round((y0-origin)/pitch),round((x1-origin)/pitch),round((y1-origin)/pitch)),fill=1,width=4)
    mask=np.asarray(im,dtype=bool)
    cc,n=label(mask,structure=np.ones((3,3)))
    sizes=np.bincount(cc.ravel());valid=np.where(sizes>=int(.2/pitch**2))[0];valid=valid[valid!=0]
    max_islands=max(max_islands,len(valid));island_counts.append((z,len(valid)))
    if z!=model_zs[0]:
        supported=binary_dilation(prev,iterations=3)
        touched=set(np.unique(cc[supported]));unanchored=[int(i) for i in valid if i not in touched]
        support_mask=None
        if unanchored:
            sim=Image.new('1',shape[::-1]);sd=ImageDraw.Draw(sim)
            for sz in zs:
                if .12<=z-sz<=.52:
                    for x0,y0,x1,y1,kind in layers[sz]:
                        if kind=='support':sd.line((round((x0-origin)/pitch),round((y0-origin)/pitch),round((x1-origin)/pitch),round((y1-origin)/pitch)),fill=1,width=4)
            support_mask=binary_dilation(np.asarray(sim,dtype=bool),iterations=3)
        for i in unanchored:
            ys,xs=np.where(cc==i);cx=float(xs.mean()*pitch+origin);cy=float(ys.mean()*pitch+origin)
            events.append(dict(z_mm=z,x_bed_mm=cx,y_bed_mm=cy,area_mm2=float(sizes[i]*pitch*pitch),
                support_paths_beneath_within_0_52_mm=bool(np.any((cc==i)&support_mask))))
    prev=mask

modelvol=sum(v for k,v in volumes.items() if k not in ['support','skirt'])
report=dict(gcode=str(PATH.relative_to(ROOT)),all_extrusion_heights=len(zs),model_layers=len(model_zs),first_extrusion_z_mm=zs[0],last_extrusion_z_mm=zs[-1],
    extrusion_segment_counts=dict(counts),extruded_volume_mm3=dict(volumes),
    support_fraction_of_model_volume=volumes['support']/modelvol,
    nonfinite_or_out_of_envelope_extrusions=bad,
    raster_island_method='Consecutive model layers only (support-only heights skipped). Actual strokes at 0.12 mm, nominal bead 0.48 mm, 8-connectivity; islands >=0.2 mm2; previous-model-layer contact within 0.36 mm. Diagnostic only.',
    max_separate_model_regions_per_layer=max_islands,
    new_regions_without_previous_model_contact=events,
    new_regions_without_model_or_nearby_support_contact=sum(not e['support_paths_beneath_within_0_52_mm'] for e in events),
    mouth_region_new_starts=sum(38<=e['z_mm']<=57.5 and 96<=e['x_bed_mm']<=138 and e['y_bed_mm']<105 for e in events),
    note='Separate regions in a horizontal layer can belong to a single connected 3D solid. This check excludes supports and detects potential unsupported starts, not 3D disconnected shells.')
DEST.with_name(DEST.name+'_analysis.json').write_text(json.dumps(report,indent=2))

colors={'support':'#e49a30','external':'#173f5f','perimeter':'#52889f','infill':'#9caeb6','skirt':'#d7d7d7'}
fig,axes=plt.subplots(2,3,figsize=(15,10),layout='constrained')
targets=[.2,38,44,50,58,72]
for ax,target in zip(axes.flat,targets):
    z=min(model_zs,key=lambda zz:abs(zz-target));rows=list(layers[z])
    support_zs=[zz for zz in zs if any(r[4]=='support' for r in layers[zz])]
    if support_zs:
        sz=min(support_zs,key=lambda zz:abs(zz-z))
        if sz!=z and abs(sz-z)<=.16:rows.extend(r for r in layers[sz] if r[4]=='support')
    for kind in ['infill','perimeter','external','support','skirt']:
        seg=[[(r[0],r[1]),(r[2],r[3])] for r in rows if r[4]==kind]
        if seg:ax.add_collection(LineCollection(seg,colors=colors[kind],linewidths=.6 if kind=='support' else .5))
    ax.set_xlim(65,155);ax.set_ylim(65,155);ax.set_aspect('equal');ax.set_title(f'Z = {z:.2f} mm');ax.set_xlabel('Bed X (mm)');ax.set_ylabel('Bed Y (mm)')
fig.suptitle('Actual model-layer paths (blue/grey); nearest support height (orange)',fontsize=15)
fig.savefig(DEST.with_name(DEST.name+'_layers.png'),dpi=160);plt.close(fig)
fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
for ax,target in zip(axes.flat,[44,47.5,51,55]):
    z=min(model_zs,key=lambda zz:abs(zz-target))
    rows=layers[z]
    seg=[[(r[0],r[1]),(r[2],r[3])] for r in rows if r[4] not in ['support','skirt']]
    ax.add_collection(LineCollection(seg,colors='#173f5f',linewidths=.75))
    ax.set_xlim(96,137);ax.set_ylim(80,106);ax.set_aspect('equal')
    ax.set_title(f'Mouth region at Z = {z:.2f} mm');ax.set_xlabel('Bed X (mm)');ax.set_ylabel('Bed Y (mm)')
fig.suptitle('Actual extrusion paths through lips and rooted tooth crowns')
fig.savefig(DEST.with_name(DEST.name+'_teeth.png'),dpi=180);plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(13,8),layout='constrained')
for ax,axis in zip(axs,[0,1]):
    for kind in ['perimeter','support']:
        seg=[]
        for z,rows in layers.items():
            for r in rows:
                if r[4]==kind:seg.append([(r[axis],z),(r[axis+2],z)])
        ax.add_collection(LineCollection(seg,colors=colors[kind],linewidths=.18,alpha=.55 if kind=='support' else .7))
    ax.set_xlim(65,155);ax.set_ylim(0,92);ax.set_aspect('equal');ax.set_xlabel('Bed '+('X' if axis==0 else 'Y')+' (mm)');ax.set_ylabel('Z (mm)')
    ax.set_title('Front projection' if axis==0 else 'Side projection')
fig.suptitle('Extrusion paths projected: exterior blue, support orange')
fig.savefig(DEST.with_name(DEST.name+'_supports.png'),dpi=160);plt.close(fig)
print(json.dumps({k:v for k,v in report.items() if k!='new_regions_without_previous_model_contact'},indent=2))
print('POTENTIAL_UNSUPPORTED_STARTS',len(events),events[:40])
