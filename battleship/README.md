# Chooch-class battleship - v0.2

A fictional WWII-inspired **physical display model** for the existing 28 x 4.75 x 1.5 inch wooden hull. The hull reference remains 711.2 x 120.65 x 38.1 mm. Three triple main turrets, a layered armored bridge, two recessed funnels and twin secondary turrets combine with selected printed fittings and fabricated brass/wire detail. All armament is solid, decorative and nonfunctional.

![Actual generated v0.2 geometry](renders/final/bow_three_quarter.png)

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
