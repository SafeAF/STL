# Chooch | Aviation refit

An 18-piece add-on for the [v0.2 Chooch battleship](../README.md) on the 28-inch wooden hull. A twin-float scout rides on the aft turret, with a recovery crane to port and a cabin launch to starboard. The plane, crane and track are static display pieces. Every addition glues on. Keep your original hull, turrets and deck fittings.

![Scout aircraft and port recovery crane](renders/aviation.png)

## Print

Open [complete_set.stl](complete_set.stl) at **100% in millimeters**. The 177.3 × 147 × 15.5 mm plate has all the quantities below, with at least 10 mm between bounding boxes. Keep the supplied orientation and center the group on the bed. For individual colors or spares use [parts](parts/) instead. The renders show a suggested paint scheme. STLs contain geometry alone.

For a quick trial, print one [spark screen](parts/spark_screen.stl) and rest it on a funnel. The oval should follow the rim without covering the steam pipes. Try the [track](parts/launch_track.stl) on the aft turret before attaching the aircraft.

The Ender 3 V2 inspection slice used 1.75 mm PLA, a 0.4 mm nozzle, 0.16 mm layers with a 0.20 mm first layer, three perimeters, 18% infill, a 3 mm brim and 45° automatic supports. The plate estimate is **9.97 m of filament** including the brim and supports. Inspect your own preview before printing. Check the track feet, pontoon tips, aircraft nose, pedestal cap and cabin roof for support access. Clear all glue faces before assembly.

| Area | STL names and counts | Detail to look for |
|---|---|---|
| Aft turret | 1 launch_track, 2 pontoon, 1 scout, 1 propeller | 72 mm wingspan, framed canopy, raised roundels and aileron grooves |
| Port quarter | 1 crane_base, 1 recovery_jib | Pierced truss, winch, sheave and hanging block |
| Starboard quarter | 1 launch_hull, 1 launch_cabin | Recessed cockpit, seats, cabin glazing and roof light |
| Amidships | 4 rescue_float, 2 spark_screen | Slatted rafts with lashings and open funnel grilles |
| Bow | 2 hawse_lip, 1 breakwater | Oval chain entries and a reinforced spray shield |

## Fit

Print the [placement guide](output/pdf/placement.pdf) on landscape US Letter at actual size. Measure every 100 mm bar. Join the three deck tiles with 10 mm overlaps. Teal shows the actual contact faces of the new deck pieces. Gray outlines come from v0.2. Use the template alongside an already fitted deck, or cut out the gray obstacles. X is measured aft from the bow in millimeters. Port is negative Y.

1. **Bow.** Center the two oval lips at X 33.3, Y ±4. Lead the existing chain ends up to them. Paint the exposed wood inside each opening dark for depth. The breakwater points toward the bow at X 79, with the ribs facing aft. Test under the forward barrels.
2. **Amidships.** Set a raft on each side at X 317 and 385, Y ±45. Keep them parallel to the hull. The screen crossbars run fore and aft, raised side up, at X 365 and 417. Paint the recesses charcoal before gluing.
3. **Crane.** Set the pedestal at X 519, Y -39, long cap axis fore and aft. Stand the flat-printed jib on its short straight base, centered on the cap. The pulleys face outboard and the hook block hangs toward the stern.
4. **Motor launch.** Put its center at X 526, Y +39, pointed end toward the bow. Set the cabin center 3 mm forward of the launch center, paired windshield recesses forward and the roof lamp aft.
5. **Track.** Flip the print feet down. Center the 70 mm track over the aft turret at X 575. The flat feet land 17 mm each side of the pivot along the ship’s length. Check that both sit flat with the raised hatch between them.
6. **Scout.** Set the two flat keel centers 12 mm apart on the long edges of the track. Their 34 mm flat bottoms start and end over the two track supports. The upswept pontoon tips and aircraft nose point aft. Glue the underside of the wing to all four struts, with the aircraft tail 8 mm in from the forward end of the track. Center the propeller on the round nose pad, spinner out. The wing passes **above** the two aft stays in the modeled position. Dry-fit the whole unit with your rigging in place before fixing it. Keep it removable if you want to turn the turret.

These are small, delicate parts for display. Keep loose parts away from young children. Physical printing, support removal, wood fit and turret travel remain untested.

![Complete ship with the new fittings](renders/ship.png)

[Cabin launch](renders/launch.png) · [Rafts and screens](renders/amidships.png) · [Foredeck](renders/bow.png) · [Editable Blender assembly](models/refit.blend) · [Dimensions and placements](models/layout.json)

## Checks and reproduction

The saved refit starts from the v0.2 assembly at 3a6c271. Collections beginning with REFIT contain the additions and hidden print masters. The hull and legacy parts are references for placement and are excluded from the print set.

Run from this directory with Blender 3.4.1, Slic3r 1.3.0 and Python 3 with Pillow. For the guide, use a Python environment with [the base kit's pinned PDF packages](../src/requirements-pdf.txt). Rebuilding replaces generated files here, including the native refit.

```sh
blender -b --factory-startup --python-exit-code 1 -t 8 -P src/build.py
blender -b --factory-startup --python-exit-code 1 -t 8 -P src/check.py
python3 src/plate.py
python3 src/verify.py
blender -b --factory-startup --python-exit-code 1 -t 12 -P src/render.py -- 1600 48 aviation ship amidships launch bow
python3 src/guide.py
```

- [STL audit](validation/stl_integrity.json) covers independent binary reimport, connectivity, topology, dimensions, positive volume, nonadjacent BVH intersections and deck footprints. All 12 types passed. The smallest modeled deck margin is 8.27 mm, measured conservatively from the contact bounding boxes to the schematic hull.
- [Assembly audit](validation/assembly.json) compares all additions to each other and to the existing 105 printed instances and 106 fabrication references. It checks the displayed pose only. All 20 candidate pairs had zero measured overlap. Touching glue faces are allowed.
- [Slicer audit](validation/slicer_report.json) covers the individual parts and combined plate. Commands use paths relative to a temporary workspace that maps the original profile to validation/ender3v2.ini. The plate has model paths from the first layer to within 0.24 mm of each part's top and all extrusion lies inside the nominal bed. Diagnostic G-code stays local. [Plate audit](validation/plate.json) verifies 18 disjoint closed pieces and matches each against its individual file after translation.
- Earlier STL checks are retained as stl_attempt01 through 05. Screen geometry, breakwater ribs, raft straps and the cowling seam were revised to remove open edges, slivers and normal errors. The first assembly check flagged a propeller orientation error and two chain clashes. Rotating the blade in its print plane and moving both hawse lips forward cleared those intersections. The batch render was interrupted on the bow view, which was rerendered separately from the final saved assembly.
