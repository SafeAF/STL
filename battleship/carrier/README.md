# Chooch fleet | CVL 28

A fictional light carrier built from three pieces of wood and four plates of fittings. The [fleet scale and cut list](../README.md#fleet-scale-and-wooden-carrier-dimensions) use the 28-inch battleship as the length of USS Arizona. This gives **1:260.57**. The model uses USS Independence as a size reference. Deck number 28 is a nod to the original wooden ship.

![Carrier built from the same meshes as the prints](renders/carrier.png)

## Pick a print

Load the STL in millimeters at **100%**, keep the supplied orientation and center the whole group. Print each plate once for the full set. [Individual files](parts/) are available for color changes, replacements or squadrons of different sizes.

| Plate | Pieces | What's on it | Size on bed | Estimated filament |
|---|---:|---|---|---:|
| [01 Air wing](plates/01_air_wing.stl) | 12 | 2 spread-wing fighters, 4 folded fighters, 2 Avengers, 2 tractors, a fuel cart and a rescue truck | 148 × 165 mm | 12.88 m |
| [02 Aviation extras](plates/02_aviation_extras.stl) | 26 | Twin-engine visitor, battleship spotter, 1 large and 2 small floats, saddle, 9 gear units and 11 propellers | 183 × 161 mm | 6.62 m |
| [03 Island](plates/03_island.stl) | 23 | Island shelf, island, bridge, flight control, mast, radar, stack shelf, 4 stacks, 4 galleries and 8 searchlight tubs | 194 × 192 mm | 27.07 m |
| [04 Hangar](plates/04_hangar.stl) | 12 | Ribbed double shutter panels for both hangar sides | 190 × 109 mm | 13.45 m |

**Start with plate 01** if you want planes right away. The airframes stand on their flat undersides without gear. For a small trial, print a [fighter](parts/fighter.stl), [gear](parts/gear.stl) and [propeller](parts/propeller.stl). The thin blades and landing gear are optional display details. For handling during play the one-piece airframes are sturdier. Keep loose small parts away from young children.

The inspection slice used the existing [Ender 3 V2 profile](../validation/ender3v2.ini) with a 0.4 mm nozzle, 1.75 mm PLA, 0.16 mm layers, 0.20 mm first layer, three perimeters, 18% infill, 3 mm brim and 45° automatic supports. The estimates include supports and brim. Check your printer's usable area, clips and skirt on plate 03. Use the individual files if needed. Check support access under the cowls, folded wings, wheel arches, stack lips, mast and searchlights. Work slowly around the tiny tips and prop rings. Plate 04 sliced without support. Paint colors in the renders are suggestions.

![Deck vehicles, fighters with wings open and folded](renders/air_wing.png)

## Cut and fit the wood

Use the [Letter cut patterns and placement guide](output/pdf/carrier_patterns.pdf). Print pages 2–4 at actual size in landscape. Confirm the 100 mm bars before taping. Overlap the rectangular frames by 10 mm, matching the crosses. The upper row gives the hull perimeter and dashed hangar rectangle. The lower row gives the deck edge and paint masks. Bow is left, starboard is up. Transfer the paint guides before discarding the template. The elevators and arresting wires are painted flush so you can move the aircraft.

- **Hull** — 728.2 × 83.6 mm maximum outline, ¾ inch thick. Leave the top flat. The plan shows a pointed bow and broad transom.
- **Hangar** — 560 × 61 mm rectangle, 1⅛ inches high. Two layers of ¾ and ⅜ inch stock can be laminated to this height. Center it on the hull, 84.1 mm back from the bow. The two forward corners project about 5.5 mm beyond the hull sides.
- **Flight deck** — 645.7 × 85.4 mm maximum outline, ⅛ inch thick. Use flat plywood, centered 41.25 mm back from the hull bow. Preserve the 12.2 mm overhang beyond each hangar side. A 3½-inch-wide blank covers the maximum width. The woodwork totals 2 inches from bottom to flight surface.

### Side fittings

All X coordinates below are millimeters from the **lower hull bow**. Y is measured from the ship centerline, positive to starboard. Dry-fit shelves **under** the flight deck, sliding the long inboard edge against the hangar side. The aft end of the island shelf has a 3.5 mm gap to the stack shelf. No holes are needed.

| Fitting | X center | Y center | Assembly |
|---|---:|---:|---|
| Island shelf | 313 | +47.175 | 88 mm long, 33.35 mm wide |
| Island base | 313 | +53 | Put its flat base on the exposed shelf |
| Bridge and flight control | 300 | +53 | Stack large then small with roof lips up |
| Mast and radar | 300 | +53 | Foot down, then stand the grid upright on the mast cap with its span across the ship |
| Stack shelf | 412 | +45 | 103 mm long, 29 mm wide |
| Four stacks | 376, 400, 424, 448 | +51.5 | Recesses up, paired pipes aft |
| Gallery shelves | 178, 536 | ±43.5 | Two per side |
| Lamp tubs | 168, 188, 526, 546 | ±50.5 | Two on each gallery, recesses facing the nearer end of the ship |
| Shutters | 132, 231, 320, 411, 491, 593 | Both sides | Center 14.8 mm below the deck underside, ribs out |

![Island and stacks on the starboard side](renders/island.png)

## Assemble the aircraft

The undercarriage prints upside down. Turn the wheels down and place the flat T against the aircraft belly with the long stem toward the tail. Measure forward from the rearmost tip to the wheel axle using the last column below. The gear and propellers are separate glue-on pieces. If you want them removable, use a small dot of repositionable putty. Dry-fit one propeller over each spinner with one blade up. Keep adhesive off the center opening until the ring is seated. The twin uses two propellers.

| Aircraft size reference | Model length | Wing span | Axle from tail |
|---|---:|---:|---:|
| [F6F-5 Hellcat](https://www.history.navy.mil/content/history/museums/nnam/explore/collections/aircraft/f/f6f-5-hellcat.html) | 39.28 mm | 50.10 mm open, 27.22 mm folded | 25.0 mm |
| [TBM Avenger](https://www.history.navy.mil/content/history/museums/nnam/explore/collections/aircraft/t/tbm-avenger.html) | 47.86 mm | 63.36 mm | 30.5 mm |
| [B-25B Mitchell](https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/196310/north-american-b-25b-mitchell/) | 62.00 mm | 78.96 mm | 37.6 mm |
| [OS2U Kingfisher](https://seapower.navy.gov.au/history/units/vought-os2u-kingfisher) | 39.58 mm | 42.01 mm | Floats |

Lengths and open spans follow the published dimensions. Folded panels, wheels, tip floats, propellers, utility vehicles and island details use simplified shapes for printing. The folded wings stand upright to save deck space. The twin is a separate display visitor. The single-float spotter goes on Chooch. Neither is counted among the eight aircraft parked on the carrier.

### Fit the smaller spotter to Chooch

Use the [existing launch track](../flight_deck/parts/launch_track.stl) in place on the aft turret. Choose the original large plane or this smaller one. Both use the same track. If you want to swap them, keep their mountings removable.

1. Center the H-shaped saddle on the track. The long spine runs fore and aft. The crosspieces bridge the two solid edge strips.
2. Center the main float on that spine, thicker upswept end toward the stern. Its two struts point up. Set the airplane on the struts, nose toward the stern, tail about 15.3 mm in from the forward end of the track.
3. Fit a small float under each wing, 14 mm outboard of center, with the strut 3 mm aft of the track midpoint in ship coordinates. Both upswept ends point toward the propeller.
4. Check your actual rigging before fixing anything. The design clears the two modeled stays by 3.66 mm in the shown fore-and-aft pose. Turret travel remains untested.

![Twin-engine visitor and smaller floatplane](renders/visitors.png)

[Overhead parking plan](renders/overhead.png) · [Aft deck](renders/stern.png) · [Editable carrier](models/carrier.blend) · [Assembly coordinates](models/layout.json)

## Verification and rebuild

All 24 individual designs passed the [independent STL checks](validation/stl_integrity.json). [Plate inspection](validation/plates.json) recovered 73 disjoint closed meshes matching the source STLs. All four plate slices and all individual slices produced in-bounds model paths. Each plate piece had extrusion from the first layer to within 0.24 mm of its intended top. The [saved Blender meshes and coordinates](validation/native.json) matched the files. The [static assembly](validation/assembly.json) and [alternative track assembly](validation/spotter.json) passed the stated intersection tolerance. The first propeller ring met the Avenger spinner too tightly in software. [That attempt](validation/assembly_attempt01.json) is retained separately. The final ring has a 4.6 mm opening. The wood, glue joints, support removal, model balance and physical print results have not been tested.

Run from this directory. Use Python 3.11 with manifold3d 4.0.0 and NumPy 2.4.6 for the solids and fit tests, Pillow for Slic3r 1.3.0 previews and [the shared PDF requirements](../src/requirements-pdf.txt) for the drawings. Blender 3.4.1 runs its own Python. Rebuilding replaces generated carrier files here.

```sh
python3 src/build.py
python3 src/plates.py
python3 src/fit.py
blender -b --factory-startup --python-exit-code 1 -t 12 -P src/studio_cv.py -- 1620 36 carrier air_wing visitors overhead island stern
blender -b --factory-startup --python-exit-code 1 -t 4 -P src/check_stls.py
python3 src/slice.py
python3 src/verify.py
python3 src/patterns.py
```
