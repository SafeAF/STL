# Grinning Dog — validation and manufacturing notes

Verified locally on 2026-11-25. Final geometry is version 7.

## Reference and artistic decisions

The supplied file was **doghead.jpg**, a 400 × 400 photograph, inspected directly.
`reference.png` was absent. Approximate photographic landmarks and the anatomical
inferences are recorded in [reference_landmarks.json](verification/reference_landmarks.json).

The sculpture preserves the broad forehead, compressed skin rolls, asymmetric
squint, high pulled mouth corner, two rows of small teeth, broad muzzle, rounded
canine nose with curved nostrils, folded ears and thick neck. The head has a 17°
roll, a small yaw and a slight upward pitch. The final mouth contains 13 upper
and 11 lower crown forms, all joined to the backing and jaw. Six recessed whisker
follicles are actual geometry. Every visible part of the dog uses the same
untextured clay material. No photograph textures, painted shadows, normal maps,
external models or image-to-3D services were used.

The rear skull, ear backs, occiput, nape and lower neck were inferred from the
visible broad, short-muzzled anatomy. Hidden dentition and crown spacing are
interpretive. The chain collar was omitted. The silhouette and face are a
stylized caricature; the rear anatomy is deliberately simpler than the face.

## Saved visual refinement

Seven rebuilt versions and **28 actual renders** are retained in `iterations/`.
Each version has front, reference-angle, three-quarter and side PNGs, its modeling
script snapshot, parameters, build statistics and a written review. All four
views of every version were visually inspected. The reference camera was
corrected after the early versions; front and side views are the most consistent
comparisons across the full series.

| Version | Main changes and findings |
|---|---|
| 1 | Anatomical blockout; review found an overly human open grin, round nostrils, cupped ears, separate-looking masses and loose neck folds. |
| 2 | Tighter grin, larger projecting nose, more blending, stronger forehead rolls, fuller jaw and seated neck folds. |
| 3 | Curled canine nostrils, asymmetric eyelids, closed folded ears, stronger tilt and corrected reference viewpoint. |
| 4 | Sloping nasal bridge, continuous muzzle apron, fewer shaped teeth and surface-conforming skin folds; review caught projection spikes. |
| 5 | Smoothed and bounded fold placement, tapered ends, coherent throat and neck, optimized surface; mesh audit passed, slicing found tooth-tip starts. |
| 6 | Deeper crown roots, shallower mouth, seated eyelids, geometric whisker follicles and exact bed/height restoration; five tooth starts remained. |
| 7 | Gravity-aware sloped backing ribs behind crowns; re-rendered, reimported and re-sliced. Zero mouth-region starting islands detected. |

Final renders are 1100 × 1100, Cycles **CPU**, 96 samples. Denoising is disabled
because the installed Blender build lacks OpenImageDenoiser.

- [Front](renders/front.png)
- [Reference angle](renders/reference_angle.png)
- [Three-quarter](renders/three_quarter.png)
- [Side](renders/side.png)

## Units, dimensions and independent STL audit

Blender **3.4.1**, Python 3.11.2. Installed APIs were probed before modeling;
[blender_api.json](verification/blender_api.json) records the supported voxel
remesh, exact Boolean and STL operators. No dependencies were installed.

One model coordinate unit is one millimeter. Scene unit scale is 0.001 meters.
STL export intentionally uses `use_scene_unit=False` so its numeric coordinates
remain millimeters. The base is integrated, its bottom is at **Z = 0**, and the
model is intended to print upright.

A separate factory-startup Blender process imported only the exported binary
STL and checked the imported triangles with BMesh and BVH. It did not inspect the
original modeling object. [Full audit](verification/stl_integrity.json).

| Measurement/check | Final result |
|---|---:|
| Width X | 72.488049 mm |
| Depth Y | 68.733606 mm |
| Height Z | 90.000000 mm |
| Vertices | 299,998 |
| Edges | 900,000 |
| Triangles | 600,000 |
| Connected surface components | 1 |
| Boundary edges | 0 |
| Nonmanifold edges / vertices | 0 / 0 |
| Loose edges / vertices | 0 / 0 |
| Inconsistent winding edges | 0 |
| Degenerate / duplicate faces | 0 / 0 |
| Nonadjacent BVH intersection pairs | 0 |
| Signed enclosed volume | **+179,091.050 mm³** |
| Surface area | 21,336.877 mm² |
| Euler characteristic | -2 |
| Planar bed contact area | 2,315.748 mm² |
| STL file size | 30,000,084 bytes |

The mesh is a single connected, closed, consistently oriented manifold solid.
Its volume is positive and its normals face outward. There are no disconnected
interior shells or residual intersecting construction surfaces. Narrow open gaps
around the dental backings remain part of the exterior. The BVH intersection
check excludes neighboring triangles that share vertices; it is a mesh audit,
not formal CAD-kernel certification.

## Slicing and actual toolpath inspection

**Slic3r 1.3.0** completed full G-code generation. It separately reports one
manifold part; see [slicer_info.txt](verification/slicer_info.txt). The reproducible
[inspection profile](verification/ender3v2.ini) uses:

- Configured 220 × 220 mm bed, 0.4 mm nozzle and 1.75 mm PLA.
- 0.16 mm layers, 0.20 mm first layer, three perimeters, 15% rectilinear infill,
  five top and bottom solid layers.
- 0.42 mm external perimeter width; 0.45 mm ordinary perimeter width.
- Support from the build plate only, 45° threshold, two interface layers and
  0.20 mm contact distance. No raft or brim.

| Toolpath result | Final result |
|---|---:|
| Model layers | 562 |
| First / last model extrusion height | 0.20 / 89.96 mm |
| Model extrusion volume | 51.564 cm³ |
| Support extrusion volume | 12.786 cm³ |
| Support volume relative to model volume | 24.80% |
| Maximum separate model regions in a horizontal layer | 2 |
| New mouth-region starting islands | **0** |
| Starts without previous model or nearby support contact | **0** |
| Nonfinite or out-of-bed extrusion segments | 0 |

Slic3r reports **26,762.7 mm of filament, approximately 64.4 cm³**, including
support and skirt. Support remains substantial: roughly one fifth of total
extruded material. It is concentrated beneath the forward head and the ear.
The earlier all-support profile used about 17.04 cm³ of support; the final
build-plate-only profile uses 12.79 cm³.

Actual generated extrusion paths were parsed and plotted, then the layer,
mouth-detail and support images were visually inspected:

- [Layer paths](verification/grinning_dog_layers.png)
- [Tooth and lip paths](verification/grinning_dog_teeth.png)
- [Support projections](verification/grinning_dog_supports.png)
- [Machine-readable path analysis](verification/grinning_dog_analysis.json)
- [Generated inspection G-code](verification/grinning_dog.gcode)

The initial slicing review found ten tooth-tip starts in version 5 and five in
version 6. The sloped root ribs remove those starts in version 7. The sole new
separate region is the ear tip at **Z = 57.80 mm**; actual support paths were found
beneath it. The overall 3D STL is still one connected component. Visible crown
and lip details remain represented by perimeter paths; no broad facial region
is missing from the slice.

The layer-start diagnostic rasterizes extrusion strokes at 0.12 mm, uses a
nominal 0.48 mm bead, 8-connectivity, a 0.20 mm² minimum region and a 0.36 mm
previous-layer contact tolerance. It skips support-only heights when comparing
model layers. Support contact is checked in a 0.12–0.52 mm vertical window under
new regions. This detects potentially suspended starts; it does not certify every
overhang, resolve features below the stated thresholds or substitute for a
physical print.

Slic3r's optional SVG exporter failed with its installed legacy Polygon::Ref API
error. The error is retained in `verification/svg_pass05.log`; the incomplete SVG
was discarded. Full G-code generation and direct toolpath inspection succeeded.

## Printability and remaining limitations

The flat plinth is about 64 × 52 mm and approximately 5 mm high. Large facial
folds span several millimeters. Crown width is nominally 1.9 mm, with short
visible projection and approximately 1.67 mm wide backing ribs. The ribs descend
rearward at a vertical/horizontal ratio of 1.1, so they grow from the backing and
jaw rather than begin as isolated tips. Ear flaps are folded against the head.

**Supports are required.** Their removal beneath the forward muzzle, chin and
ear can leave marks. The print has not been physically tested on an Ender 3 V2.
The included G-code is inspection output with generic PLA settings, not a test of
your printer's calibration, material, bed adhesion or support removability.

Tooth backings are fuller than the photograph and some are visible in the grin.
This is a deliberate manufacturing compromise. Fine eye creases, narrow dental
gaps and the 1.16 mm nominal whisker recesses may soften or partially close with
a 0.4 mm nozzle. No exhaustive minimum-wall or mechanical strength analysis was
performed. Hidden anatomy and tooth arrangement are inferred; exact likeness
remains an artistic interpretation of one low-resolution photograph. Fur,
pigmentation and the chain collar are omitted.

## Rebuilding and editing

`grinning_dog.blend` contains the final printable mesh plus hidden editable
construction objects in **SOURCE**. Enable that collection and unhide its objects
to inspect the anatomical masses, folds, cutters and crowns. The final mesh is
baked and directly editable; edits to source objects do not automatically update
it. Use the parameters in `build.py` and rebuild for reproducible changes.

The controls include head and muzzle proportions, brow weight, eye aperture,
wrinkle size/depth, grin asymmetry, head pose, nose width, ear width, mouth depth,
tooth counts/spacing/size/projection and backing run/slope. Skin is blended with
voxel remeshing, recessed features are true Boolean cuts, and the final 0.20 mm
voxel surface is optimized to 600,000 triangles.

Run from this project directory:

```bash
XDG_CACHE_HOME="$PWD/verification/cache" blender -b --factory-startup -t 8 --python build.py -- --pass 7 --voxel 0.20 --resolution 1100 --samples 96
XDG_CACHE_HOME="$PWD/verification/cache" blender -b --factory-startup -t 8 --python verify_stl.py
slic3r --no-gui --datadir verification/slic3r_data --load verification/ender3v2.ini --print-center 110,110 -o verification/grinning_dog.gcode grinning_dog.stl
MPLCONFIGDIR="$PWD/verification/matplotlib" python3 inspect_toolpaths.py verification/grinning_dog.gcode
```

For rendering an existing project without rebuilding:

```bash
XDG_CACHE_HOME="$PWD/verification/cache" blender -b grinning_dog.blend -t 8 --python render_views.py -- --directory renders --resolution 1100 --samples 96
```

[Artifact SHA-256 hashes](verification/artifacts.sha256) and
[deliverable inventory](verification/deliverable_inventory.json) tie the final
files to this audit. All seven sets of four PNGs were checked for readability;
`renders/` is byte-identical to the version 7 images. All generated artifacts
remain inside this project directory.
