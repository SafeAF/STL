# Printing and hybrid assembly

## Establish the physical datums

The wooden hull already exists. Keep its 711.2 x 120.65 x 38.1 mm dimensions. Mark a bow-to-stern centerline on low-tack tape. X=0 is the bow; X increases aft. Port is negative Y; the flat deck is Z=0. The displayed underwater shape is the original approximate reference mesh, not a measured hull scan. Gray hull sides with a natural clear-finished wood deck are a proposed finish.

The builder's added overhead and oblique photos (`hull.jpeg`, `hull2.jpeg`) were reviewed. They support the flat-deck arrangement and bow/stern convention; the photographed stern is somewhat fuller than the conservative reference. The tape lies beside the hull in an oblique image, so it does not replace direct measurements. Keep the stated dimensions until the builder measures otherwise.

Measure real half-breadths at X=43, 67, 104, 145, 195, 231, 280, 305, 365, 425, 455, 475, 530, 575, 614, 652 and 660 mm. Check both sides and deck flatness. Do not average away an actual asymmetric edge. Match the full-size template against these measurements before transferring marks. Move only a small fitting that fails the measured clearance; update its source placement and regenerate the schedule/template. Large deviations require revising the plan before drilling.

Print either the Letter or A4 three-sheet PDF in `templates/` at **Actual size / 100%**, with Fit/Shrink disabled. Measure the 100 mm calibration on every sheet. Overlap neighboring drawing regions by 10 mm and align the registration crosses and centerline. Do not butt the sheet edges together. Gray lines are actual convex base-contact perimeters, not full rotating/overhanging geometry. `mounting_schedule.csv` maps M IDs to parts and station offsets. Crosshairs are optional locating holes, not mandatory fasteners.

## Calibrate first

Print `parts/test_pieces/clearance_coupon.stl`, one `pivot_pin`, one main barrel and one secondary barrel before a production batch. The coupon has three columns: one/two/three raised ticks mean +0.20/+0.35/+0.50 mm **diametral** clearance. The Y=-5 row takes a 4 mm pivot; the Y=+5 row takes a 5 mm barrel peg. Each column's center is 21 mm from its neighbor. Find a sliding fit after cooling, then change `diametral_clearance_mm` in `src/parameters.json` and regenerate. The current nominal hypothesis is +0.35 mm, not a proven fit.

Use a 0.4 mm nozzle with 0.16 mm layers (0.12 mm for bridge details if desired), 0.20 mm first layer, three perimeters, five top/bottom layers and approximately 18% infill. Start around 200 C nozzle/60 C bed for PLA, then use the filament maker's actual guidance. Small features benefit from 15-22 mm/s outside walls and adequate cooling. The provided slicer profile is an inspection starting point; review its machine/start/end settings in your own slicer before printing.

Import STLs as millimeters at 100%. All successor STLs are local print orientations with minimum Z=0. The largest base is 160 x 72 mm, leaving room for a brim on a 220 mm bed. Keep slender barrels vertical, peg down, with a 3-4 mm brim. Print turret bodies, bridge stages, funnel collars and fittings on their flat bases. Lay the radar array flat. Slicer import rotation must not come from assembled-scene object transforms.

The BOM records part-specific support cautions. Use support selectively beneath horizontal rangefinder ends, windlass/reel drums, searchlight bodies, light-AA rods, bridge lips and boat seats. Funnel interiors are open from above and have a 3 mm bottom; do not fill them with unnecessary support. Bridge windows and portholes are shallow recesses, with small bridging roofs. Inspect socket roofs and mantlet undersides. Remove boat-seat supports through the open cockpit. Paint recesses after cleanup. Minimum structural walls are designed around 1.2 mm or greater; raised/engraved fine detail is about 0.8 mm or larger, with some deliberately finer metal stock.

## Main battery and locating interfaces

1. Dry-fit low/high/low barbettes at X=145/231/575, Y=0. Low bases are 7 mm tall; the high base is 26 mm. Their 55 mm diameter footprints are unchanged. Each has two optional 2.35 mm blind locating holes at local X=+/-17. If using pins, drill 2 mm pilot holes only **3 mm** into the wood, using a depth stop. Fit 2 mm rod cut to about 6 mm so half enters the part. Glue-only placement is also acceptable.
2. Each barbette has a 4.35 mm diameter pivot socket 6 mm deep from the top. The turret underside has a matching 6 mm blind socket. Use a printed 4 x 12 mm pin or a deburred metal substitute. Set the turret underside 0.3 mm above the barbette top; wax or sand the bearing face if needed. Glue the pin into one side only. The rendered gap is an assembly target; physically establish it with a removable shim.
3. Three separate solid barrels fit 5.35 mm decorative sockets. Each peg is 5 mm diameter x 4 mm long before its shoulder transition. In the assembly, the peg tip lies at local X=-26.6 (forward turrets); the outward axis is negative X, reversed on Y. This seats the shoulder outside the individual mantlet face. Apply adhesive to the peg, keep excess off armor, and use a parallel three-hole alignment jig.
4. Secondary turrets use twin solid barrels, 3 mm diameter pegs x 3 mm long and 3.35 mm sockets. Their root is at housing-local X=-9.6. Glue these mounts in the shown broadside positions; they do not include rotating pivots. Optional 2 mm locating pins use the same 3 mm wood depth.
5. Test the turret sweep by hand with all nearby fittings dry placed. The model only qualifies the shown fore-and-aft pose. Pivot capability does not imply 360-degree clearance. B's forward barrels pass above A in this pose; restrict rotation wherever fittings or barrels would touch.

## Superstructure and boats

The deckhouse center is X=365 with a flat roof at Z=15. Four optional locating holes are at world (305,+/-22) and (425,+/-22), 2 mm x 3 mm into wood. The part holes are 2.35 mm diameter x 4 mm deep, giving adhesive/length margin.

Stack the conning level at (309,0,15), bridge level at Z=35, observation deck at Z=61, wheelhouse at (305,0,63.4), director pedestal at Z=80.4 and rangefinder at Z=88.4. The bridge's integral tapered braces support its observation wings. Use the flat bottom of each stage as the adhesive landing; mask these surfaces during painting. The upper tower is deliberately forward of the mast.

Both funnels seat directly on the deckhouse roof at X=365 and 417. Paint the recessed interior black before fitting. Glue on the base collar, keeping glue out of the open throat. External steam pipes and their bracket ties are integral printed geometry.

At X=391, Y=+/-25, glue the boat cradles on Z=15. Their pads reach Z=18.2; the boats' flat keel faces land there. Boat hulls have recessed cockpits and three integral seats. The four davit socket centers are (370,+/-32,15) and (412,+/-32,15); they are clear of the cradles. Cut 1.2 mm brass uprights 14 mm long, insert to Z=16, and run to Z=30. Arms then slope to (379,+/-25,33) or (403,+/-25,33), respectively. Separate 0.35 mm wire/thread drops reach boat tops at Z=25.2. Bend/solder in a jig before inserting into 1.6 mm printed sockets; do not heat the plastic.

The aft director tower is centered at (475,0,0), with its second rangefinder at Z=29. Optional locating pilots are X=465 and 485, Y=0, 2 mm diameter x 3 mm into wood. Final fitting locations and quantities are in the generated layout/BOM, not the old v0.1 README inventory.

## Metal fabrication dimensions

Use `templates/metal_cut_list.csv` as the detailed dimensional instruction set: every straight rod/wire segment has endpoints and net length in millimeters. Add kerf, handling and solder allowance when cutting stock. Endpoints describe the assembled shape, so make bent assemblies from individual segments or calculate your own bend allowances.

- **Tripod mast:** 2 mm brass main rod, 129 mm net, from (340,0,16) to (340,0,145). The printed mast foot sits at (340,0,15), with a 2.35 mm blind socket. Two 1.2 mm stays run from (353,+/-19,16) to (340,0,101), about 88.062 mm each. Their separately printed 7 mm square feet have angled 1.6 mm bores following the actual stay direction. Align each foot's tilt toward the mast before gluing. Ream to size; do not force a leaning rod into a vertical bore.
- **Lookout and radar:** slide the 20 mm platform with its 2.35 mm bore onto the main rod at Z=103. Add a 1 mm yard, 46 mm long at Z=121. The 14 x 28 mm radar frame prints flat, then turns upright at mast station (340,0,133). Its rear saddle fits against the 2 mm rod; lash/glue it in place. For a sheet alternative, cut a 28 mm wide x 14 mm high rectangle from 0.3-0.5 mm brass, retain a 1.8 mm perimeter, two 1.8 mm horizontal webs and a 1.6 mm central vertical spine. Solder to a short split sleeve or lash to the mast. This is an optional hand-fabricated replacement, excluded from the STL counts.
- **Rigging:** two 0.25 mm dark-thread stays run from (340,0,143) to (660,+/-22,1.2). Glue the lower ends into the optional rail-style shoes; tension only enough to remove sag. These are visual rigging, not structural loading of the printed mast foot.
- **Ladders:** 0.8 mm stiles, spaced 4.4 mm center-to-center, with 0.6 mm rungs every 3 mm. Bridge stiles run Z=16 to 35 at X=323.8/328.2, Y=-25; aft stiles run Z=1 to 27 at X=472.8/477.2, Y=-19. Printed feet hold the bottom; 5.5 mm bridge ties and 4 mm aft ties meet the tower. Assemble off-model in a soldering jig. CSV lists every rung and bracket.
- **Railings:** 0.8 mm stanchions sit in 1.0 mm blind holes in 3.6 mm glue-on shoes. Rod endpoints Z=0.8 to 9.4, net length 8.6 mm. Two 0.45 mm rails run at Z=5.3 and 9.0. Each rail follows the measured-in-source hull stations, 4 mm inboard of the approximate edge. Runs intentionally stop near the secondary batteries. Fit the real deck before bending rails; no wood edge holes are required.
- **Anchor chains:** two purchased 26 mm lengths, about 1.5-2 mm link pitch, laid from X about 40 to 66, Y=+/-4, toward the windlass. No printed chain is included.

## Order of finishing and remaining checks

Print the coupon, then one complete turret/base/barrel set and one bridge stage. Establish fit, bridging behavior and cleanup before batch printing. Sand mating faces flat. Prime/paint major parts individually, with muted naval gray bodies, lighter horizontal armor, gunmetal barrels and black recesses. Leave brass restrained or paint most mastwork gray. Clear-finish the wooden deck separately and leave clean adhesive patches.

Dry place the complete model, verify wood-edge clearances and barrel sweeps, then glue barbettes/deckhouse/major fittings, assemble bridge/funnels/boats, and add metalwork last. Complete chain and rigging after handling the model becomes infrequent.

Software manifold, interference and slicing receipts apply to the recorded geometry and shown pose only. Physical print success, socket clearances, paint buildup, metal socket reaming, full rotation limits, actual deck fit and builder visual acceptance remain untested. No flotation, RC, ballast or water-operation capability is designed or claimed.
