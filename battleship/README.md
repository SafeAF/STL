# Chooch-class battleship - v0.2

A fictional WWII-inspired **physical display model** for the existing 28 x 4.75 x 1.5 inch wooden hull. The hull reference remains 711.2 x 120.65 x 38.1 mm. Three triple main turrets, a layered armored bridge, two recessed funnels and twin secondary turrets combine with selected printed fittings and fabricated brass/wire detail. All armament is solid, decorative and nonfunctional.

[Printable STLs](#printable-stls) · [Individual parts](#individual-parts) · [Fleet scale and wood dimensions](#fleet-scale-and-wooden-carrier-dimensions)

![Actual generated v0.2 geometry](renders/final/bow_three_quarter.png)

## Printable STLs

Slice at **100% in millimeters**. For the battleship, print the clearance coupon first, then use the parts list below. For a complete plate, print the linked file **once** and keep the supplied orientation. The individual files let you print spares or split a plate across several jobs.

| Build | STL | Pieces | Contents |
|---|---|---:|---|
| Battleship | [Clearance coupon](parts/test_pieces/clearance_coupon.stl) | 1 | Test the fit before printing the turret sets |
| Battleship | [Aviation refit](flight_deck/complete_set.stl) | 18 | Floatplane, track, crane, motor launch and deck fittings |
| Destroyer and submarine | [Joint test](escorts/plates/00_joint_test.stl) | 2 | One tab and socket to test both ships |
| Destroyer | [Complete destroyer](escorts/plates/01_destroyer.stl) | 9 | Three hull sections, five gun mounts and radar mast |
| Submarine | [Complete submarine](escorts/plates/02_submarine.stl) | 3 | Bow, stern and conning tower |
| Carrier | [01 Air wing](carrier/plates/01_air_wing.stl) | 12 | Eight aircraft and four vehicles |
| Carrier and battleship | [02 Aviation extras](carrier/plates/02_aviation_extras.stl) | 26 | Twin-engine plane, smaller spotter, floats, saddle, landing gear and propellers |
| Carrier | [03 Island](carrier/plates/03_island.stl) | 23 | Bridge, mast, radar, stacks, shelves, galleries and lights |
| Carrier | [04 Hangar](carrier/plates/04_hangar.stl) | 12 | Shutter panels for both sides |

### Individual parts

<details>
<summary>Battleship v0.2 · 105 installed pieces on the wooden hull</summary>

Print each quantity below. Skip the three pivot pins if using metal pins. See the [bill of materials](BOM.md) for print orientations and the [build guide](BUILD.md) for assembly.

| Group | Quantity × STL |
|---|---|
| Main battery | 3 × [main_turret](parts/turrets/main_turret.stl) · 9 × [main_barrel_solid](parts/turrets/main_barrel_solid.stl) · 2 × [barbette_low](parts/turrets/barbette_low.stl) · 1 × [barbette_high](parts/turrets/barbette_high.stl) · 3 × [pivot_pin](parts/turrets/pivot_pin.stl) |
| Secondary battery | 4 × [secondary_turret](parts/turrets/secondary_turret.stl) · 8 × [secondary_barrel_solid](parts/turrets/secondary_barrel_solid.stl) |
| Bridge | 1 × [deckhouse](parts/superstructure/deckhouse.stl) · 1 × [conning_level](parts/superstructure/conning_level.stl) · 1 × [bridge_level](parts/superstructure/bridge_level.stl) · 1 × [observation_deck](parts/superstructure/observation_deck.stl) · 1 × [wheelhouse](parts/superstructure/wheelhouse.stl) |
| Directors and funnels | 1 × [director_pedestal](parts/superstructure/director_pedestal.stl) · 2 × [rangefinder](parts/superstructure/rangefinder.stl) · 1 × [aft_director_tower](parts/superstructure/aft_director_tower.stl) · 2 × [funnel_open](parts/funnels/funnel_open.stl) |
| Mast and radar | 1 × [mast_foot](parts/superstructure/mast_foot.stl) · 1 × [mast_platform](parts/superstructure/mast_platform.stl) · 2 × [tripod_socket](parts/superstructure/tripod_socket.stl) · 1 × [radar_array](parts/superstructure/radar_array.stl) |
| Anchoring and mooring | 1 × [anchor_windlass](parts/deck_fittings/anchor_windlass.stl) · 4 × [bollard_pair](parts/deck_fittings/bollard_pair.stl) · 4 × [mooring_cleat](parts/deck_fittings/mooring_cleat.stl) · 2 × [cable_reel](parts/deck_fittings/cable_reel.stl) |
| Deck fittings | 5 × [deck_hatch](parts/deck_fittings/deck_hatch.stl) · 4 × [cowl_ventilator](parts/deck_fittings/cowl_ventilator.stl) · 1 × [skylight](parts/deck_fittings/skylight.stl) · 4 × [storage_locker](parts/deck_fittings/storage_locker.stl) |
| Boats | 2 × [lifeboat](parts/deck_fittings/lifeboat.stl) · 2 × [boat_cradle](parts/deck_fittings/boat_cradle.stl) · 4 × [davit_socket](parts/deck_fittings/davit_socket.stl) |
| Lights and mounts | 2 × [searchlight](parts/deck_fittings/searchlight.stl) · 4 × [light_aa_mount](parts/deck_fittings/light_aa_mount.stl) |
| Rails and ladders | 18 × [railing_shoe](parts/deck_fittings/railing_shoe.stl) · 2 × [ladder_foot](parts/deck_fittings/ladder_foot.stl) |

</details>

<details>
<summary>Battleship aviation refit · 18 pieces</summary>

These parts are included in the [aviation refit](flight_deck/README.md). The smaller spotter on carrier plate 02 uses the same launch track.

| Group | Quantity × STL |
|---|---|
| Floatplane | 1 × [scout](flight_deck/parts/scout.stl) · 2 × [pontoon](flight_deck/parts/pontoon.stl) · 1 × [propeller](flight_deck/parts/propeller.stl) · 1 × [launch_track](flight_deck/parts/launch_track.stl) |
| Crane and launch | 1 × [crane_base](flight_deck/parts/crane_base.stl) · 1 × [recovery_jib](flight_deck/parts/recovery_jib.stl) · 1 × [launch_hull](flight_deck/parts/launch_hull.stl) · 1 × [launch_cabin](flight_deck/parts/launch_cabin.stl) |
| Deck fittings | 4 × [rescue_float](flight_deck/parts/rescue_float.stl) · 2 × [spark_screen](flight_deck/parts/spark_screen.stl) · 2 × [hawse_lip](flight_deck/parts/hawse_lip.stl) · 1 × [breakwater](flight_deck/parts/breakwater.stl) |

</details>

<details>
<summary>Destroyer, submarine and joint test</summary>

See the [escort guide](escorts/README.md) for support settings and assembly order.

| Group | Quantity × STL |
|---|---|
| Joint test | 1 × [test_tab](escorts/parts/test_tab.stl) · 1 × [test_socket](escorts/parts/test_socket.stl) |
| Destroyer hull | 1 × [dd_bow](escorts/parts/dd_bow.stl) · 1 × [dd_mid](escorts/parts/dd_mid.stl) · 1 × [dd_stern](escorts/parts/dd_stern.stl) |
| Destroyer fittings | 1 × [dd_mast](escorts/parts/dd_mast.stl) · 5 × [dd_mount](escorts/parts/dd_mount.stl) |
| Submarine | 1 × [ss_bow](escorts/parts/ss_bow.stl) · 1 × [ss_stern](escorts/parts/ss_stern.stl) · 1 × [ss_sail](escorts/parts/ss_sail.stl) |

</details>

<details>
<summary>Carrier and aircraft · 73 pieces</summary>

The numbers match the [carrier plates](carrier/README.md). Quantities cover one full set.

| Group | Quantity × STL |
|---|---|
| 01 Aircraft | 2 × [fighter](carrier/parts/fighter.stl) · 2 × [avenger](carrier/parts/avenger.stl) · 4 × [folded](carrier/parts/folded.stl) |
| 01 Vehicles | 2 × [tractor](carrier/parts/tractor.stl) · 1 × [fuel_cart](carrier/parts/fuel_cart.stl) · 1 × [rescue_truck](carrier/parts/rescue_truck.stl) |
| 02 Aircraft and floats | 1 × [twin](carrier/parts/twin.stl) · 1 × [spotter](carrier/parts/spotter.stl) · 1 × [main_float](carrier/parts/main_float.stl) · 2 × [tip_float](carrier/parts/tip_float.stl) · 1 × [saddle](carrier/parts/saddle.stl) |
| 02 Gear and propellers | 9 × [gear](carrier/parts/gear.stl) · 11 × [propeller](carrier/parts/propeller.stl) |
| 03 Island | 1 × [island_shelf](carrier/parts/island_shelf.stl) · 1 × [island](carrier/parts/island.stl) · 1 × [bridge](carrier/parts/bridge.stl) · 1 × [flight_control](carrier/parts/flight_control.stl) · 1 × [mast](carrier/parts/mast.stl) · 1 × [radar](carrier/parts/radar.stl) |
| 03 Stacks and galleries | 1 × [stack_shelf](carrier/parts/stack_shelf.stl) · 4 × [uptake](carrier/parts/uptake.stl) · 4 × [gallery](carrier/parts/gallery.stl) · 8 × [lamp_tub](carrier/parts/lamp_tub.stl) |
| 04 Hangar | 12 × [shutters](carrier/parts/shutters.stl) |

</details>

## Fleet scale and wooden carrier dimensions

**Use 1:260.57 for new ships and aircraft.** The 28-inch Chooch represents the 608-foot overall length listed for [USS Arizona by the U.S. Navy](https://www.history.navy.mil/research/histories/ship-histories/danfs/a/arizona-battleship-no-39-ii.html). The exact divisor is 608 × 12 ÷ 28 = 260 4/7. Multiply full-size feet by **1.16974** for model millimeters, or by **28/608** for model inches. Slice the supplied STL files at **100% in millimeters**.

This scale is based on length. Chooch keeps its original 4¾-inch beam, stylized fittings and three turrets. Arizona's listed 97 ft 1 in beam would scale to 4.47 inches. The [original 72 mm floatplane](flight_deck/README.md) stays available. The new [42 mm spotter](carrier/parts/spotter.stl) is the fleet-scale alternative for that track. Use its floats and saddle from [plate 02](carrier/plates/02_aviation_extras.stl).

### Print the destroyer and submarine

The [escort set](escorts/README.md) adds two fully printed waterline models. Each packs onto one Ender 3 V2 plate at 100% scale. Try the [joint test](escorts/plates/00_joint_test.stl) first, then the [14.36-inch submarine](escorts/plates/02_submarine.stl) or the [17.33-inch destroyer](escorts/plates/01_destroyer.stl). [See all four ships at fleet scale](escorts/renders/fleet.png).

### Build a companion light carrier

The [carrier and air group](carrier/README.md) use a **separate wooden hull**. The model is inspired by [USS Independence, CVL-22](https://www.history.navy.mil/research/histories/ship-histories/danfs/i/independence-iv.html). Her listed length of 622 ft 6 in and beam of 71 ft 6 in set the hull size. The [briefing on the ship's conversion](https://gpsana.org/?p=2881) gives a 552 ft flight deck averaging about 73 ft wide. The model uses that width for the straight middle section. The profile, hangar block, thicknesses and deck number 28 are choices for this fictional wooden build.

Cut **one of each**, using the [full-size Letter patterns and paint plan](carrier/output/pdf/carrier_patterns.pdf). Dimensions are finished length × maximum width × thickness. Start with stock wide enough for the finished shapes. A true 3½-inch-wide board covers both widths.

| Wood piece | Millimeters | Inches | Position measured from hull bow |
|---|---|---|---|
| Lower hull | 728.2 × 83.6 × 19.05 | 28.669 × 3.291 × ¾ | X = 0, pointed bow, broad stern |
| Hangar block | 560 × 61 × 28.575 | 22.047 × 2.402 × 1⅛ | X = 84.10 mm (3.311 in) |
| Flight deck | 645.7 × 85.4 × 3.175 | 25.421 × 3.362 × ⅛ | X = 41.25 mm (1.624 in) |

Center all three pieces on both axes. The finished wooden stack is 2 inches high. The deck overhangs the hangar **12.2 mm on each side** for the printed shelves. Leave those edges square. The front corners of the hangar project slightly beyond the narrowing hull. Dry-fit the shelves before gluing. Print pages 2–4 at actual size and check each 100 mm bar before cutting.

[Start with the eight aircraft and four vehicles](carrier/plates/01_air_wing.stl) · [View the assembled carrier](carrier/renders/carrier.png) · [See the print order and assembly details](carrier/README.md)

## Start here

- Open [models/battleship.blend](models/battleship.blend). The assembled scene includes individually named components, linked editable print masters, actual metal fabrication references, studio lighting and seven cameras. A separate `EXPLODED - assembly order` scene uses the same component meshes.
- Read [DESIGN](DESIGN.md) for the baseline audit, reference observations, design constraints and unresolved hull questions; [BUILD](BUILD.md) for printing, fitting, metal fabrication and assembly; [BOM](BOM.md) for generated quantities, dimensions and orientations; [ROADMAP](ROADMAP.md) for the phased development plan.
- Print the clearance coupon before batches. The [Letter template](templates/deck_placement_letter.pdf) or [A4 template](templates/deck_placement_a4.pdf) transfers deck footprints and optional locating holes at full size. Print at 100% and measure its 100 mm calibration on every sheet.
- See [validation/REVIEW.md](validation/REVIEW.md) for checks, failed/corrected attempts and limits. Software checks do not prove a successful print, physical fit or unrestricted turret rotation.

## File organization

| Location | Purpose |
|---|---|
| `src/parameters.json` | Main stations, clearances, stock diameters, render settings |
| `src/build.py`, `geometry.py`, `fittings.py` | Reproducible Blender Python solids and assembly |
| `models/battleship.blend`, `models/layout.json` | Current editable native model, per-part and placement manifest |
| `parts/turrets`, `superstructure`, `funnels`, `deck_fittings`, `test_pieces` | Current millimeter STLs, one connected print part per file |
| `templates/` | Full-size PDFs, deck mounting schedule, dimensioned metal cut list |
| `renders/baseline`, `major_assemblies`, `final` | Actual geometry renders and comparison |
| `validation/` | Independent STL, assembly, slicer and PDF evidence |
| `generate.cjs`, `make_blend.py`, root OBJ/MTL/layout/checks and `parts/*.stl` | Preserved v0.1 foundation; not the current print inventory |

The original locally edited `battleship.blend` and its `.blend1` backup remain untouched; new work is in `models/`. The v0.1 Node generator writes legacy root outputs including this README, so run it in a scratch copy if revisiting that design. It is not the v0.2 build entrypoint. The old importer also writes the legacy native file; avoid running it over local edits.

Reference photographs were already present/tracked at the starting revision; no new photographs or copies are added by this work. Additional local references and Blender backups are ignored.

## Reproduce

Validated with Blender 3.4.1 and Slic3r 1.3.0. One Blender unit and one STL unit are one millimeter. Blender scene unit scale is 0.001. Source coordinates: bow X=0, X increases aft, port Y<0, deck Z=0.

From the repository root:

```sh
# Geometry, print masters, native assembled/exploded scenes and seven actual renders:
blender -b --factory-startup --python-exit-code 1 -t 8 --python battleship/src/build.py -- --render
# Fresh-process STL round trip and independent printed-part interference audit:
blender -b --factory-startup --python-exit-code 1 -t 4 --python battleship/src/validate.py
blender -b --factory-startup --python-exit-code 1 -t 4 --python battleship/src/check_assembly.py
# BOM and slicer paths. Python requires Pillow for these raster previews:
python3 battleship/src/bom.py
python3 battleship/src/slice_inventory.py
# PDF tools use a regular Python venv with the pinned dependencies:
UV_CACHE_DIR=/tmp/chooch-uv-cache uv venv /tmp/chooch-pdf
UV_CACHE_DIR=/tmp/chooch-uv-cache uv pip install --python /tmp/chooch-pdf/bin/python -r battleship/src/requirements-pdf.txt
/tmp/chooch-pdf/bin/python battleship/src/templates.py
python3 battleship/src/compare.py
python3 battleship/src/verify_delivery.py
```

`--major-only` builds just the major-assembly checkpoint; it intentionally replaces the current generated manifest/native output with that checkpoint. A normal build without `--render` regenerates geometry quickly. Change dimensions/placements in source, rebuild, then rerun affected checks/templates before using new parts. Validate the shown pose again after changes. Blender GUI edits to generated meshes are editable but must be ported to source to survive regeneration.

The slicer script reuses an existing successful receipt only when STL, profile and retained G-code hashes all match; changed/new geometry is sliced afresh. Diagnostic G-code stays local and ignored. Review actual machine settings, support accessibility and preview before sending any G-code to a printer.

## Physical work still open

Actual wooden-hull half-breadths and flatness, printed clearances, support removal, paint thickness, metal drilling/reaming, turret rotation limits and builder acceptance have not been tested. The two builder hull photos added during development support the general arrangement and were reviewed in DESIGN; their perspective cannot establish millimeter fit. Measure and dry fit before drilling or gluing. The first practical step is the small tolerance coupon and one complete turret set.
