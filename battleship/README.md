# Chooch-class battleship - v0.2

A fictional WWII-inspired **physical display model** for the existing 28 x 4.75 x 1.5 inch wooden hull. The hull reference remains 711.2 x 120.65 x 38.1 mm. Three triple main turrets, a layered armored bridge, two recessed funnels and twin secondary turrets combine with selected printed fittings and fabricated brass/wire detail. All armament is solid, decorative and nonfunctional.

![Actual generated v0.2 geometry](renders/final/bow_three_quarter.png)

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
