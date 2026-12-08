# Chooch-class battleship — v0.1

A fictional, nonfunctional WWII-inspired display model using the existing carved wooden hull and printed deck fittings. All dimensions are in millimeters. Hull: 711.2 × 120.65 × 38.1 (28 × 4.75 × 1.5 inches). Bow is the pointed upper end of the overhead reference photograph; X is distance aft of bow, Y is transverse, Z=0 is the wood deck. The more rounded end is treated as the stern. The hull reference is symmetrized from the photograph, not a measured scan; the underwater profile is an approximation. Do not print the wooden hull.

## Files

- `battleship.obj` + `battleship.mtl`: assembled editable mesh, separate named objects, color materials. Raw OBJ coordinates are in mm.
- `make_blend.py`: Blender importer that creates a native scene with separate components and correctly scaled metric units.
- `parts/*.stl`: individual closed meshes, millimeter coordinates, base at Z=0, intended for FDM slicing.
- `layout.json`: station offsets and exact placement coordinates.
- `generate.cjs`: reproducible Node.js geometry source; no dependencies.
- `mesh_checks.json`: geometric validation results (oriented closed edges, positive signed volume, nondegenerate triangles, bounding dimensions). This is not a slicer or physical print test.

## On Debian

```sh
cd battleship
blender -b --factory-startup --python make_blend.py
# Open battleship.blend in Blender.
# Regenerate meshes after modifying parameters:
node generate.cjs
```

## Print list

| STL | Quantity | Bounding dimensions (mm) |
|---|---:|---|
| main_turret | 3 | 60 × 52 × 20 |
| main_barrel | 9 | 8 × 8 × 49 |
| barbette_low | 2 | 55 × 55 × 7 |
| barbette_high | 1 | 55 × 55 × 26 |
| deckhouse | 1 | 160 × 72 × 15 |
| bridge_tower | 1 | 48 × 44 × 43 |
| bridge_cap | 1 | 54 × 52 × 16 |
| funnel | 2 | 32 × 26 × 44 |
| aft_director | 1 | 36 × 33 × 28 |
| secondary_turret | 4 | 24 × 20 × 12 |
| secondary_barrel | 4 | 4.5 × 4.5 × 23 |
| lifeboat | 2 | 34 × 14 × 6 |
| ventilator | 4 | 12 × 12 × 14 |
| mast_platform | 1 | 23 × 23 × 5 |
| mast_rod | 1 | 4 × 4 × 56 |
| rangefinder | 2 | 10 × 33 × 7 |

All individual parts fit a nominal 220 × 220 × 250 mm Ender 3 V2 envelope. Import at 100% scale. Start with one turret and one barrel as a test. Suggested 0.4 mm nozzle, 0.16–0.20 mm layers, 3 walls, 15–20% infill; use a brim for slender parts and inspect overhangs in slicer. Print barrels upright or substitute solid brass rod. All armament is purely cosmetic, solid and nonfunctional. Barrel-to-turret joins are flat glue joints, not mechanically keyed. Turrets sit on separate barbettes; v0.1 uses fixed glue placement rather than rotation hardware. Lifeboats and funnels are solid stylized pieces, not hollow detailed replicas.

## Layout and assembly

1. Measure the hull centerline and deck width at each station in `layout.json`; especially around 145, 231, 280, 455, and 575 mm from bow. The image is not orthorectified and cannot establish exact edge clearances. Dry fit before drilling or gluing.
2. Mark centerline; locate A (145 mm), B (231 mm), Y (575 mm). Glue low/high/low barbette in that order. B is raised 19 mm relative to A. Glue triple solid barrels at the front faces of A/B and rear face of Y. Use the assembly model as reference.
3. Center the 160 mm deckhouse at X=365 mm; bridge at X=309, funnels at X=365 and 417, aft director at X=475. Fit small side turrets at X=280/455, Y=±43. Secondary barrel tips may project over the edge intentionally; check housing clearance before assembly.
4. Add mast, rangefinders, boats, vents. Optional brass-wire rails and anchor chains can be fabricated separately. Use epoxy or CA on clean unfinished wood/printed plastic. Paint hull sides gray and leave deck natural, or paint entire hull; mask bonding surfaces.
5. No flotation, stability, watertightness, structural strength, slicer behavior or fit testing has been performed. Display model only; if adapting for water, evaluate separately.

## Next iteration

Refine the actual station widths using calipers/tape; add recessed bridge windows, detailed open funnels, hatches, anchor fittings, printed drilling template, optional keyed barrel sockets and turret rotation. This is an initial modular mockup, not a historically exact ship.
