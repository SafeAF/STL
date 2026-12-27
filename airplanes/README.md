# Four standalone airplanes

[Print all four together](four_planes.stl) · [View the unpainted plate](renders/plate.png) · [Open the Blender scene](models/airplanes.blend)

Each airplane prints in one piece and rests on its own flat underside. No ship, stand or assembly is needed. The models have their gear up and solid hubs in place of propeller blades. The portraits show optional paint schemes at different magnifications. The STLs contain geometry only.

![Mustang, Corsair, Lightning and Flying Fortress with wingspans](renders/lineup.jpg)

## Choose a print

| Single STL | Length × span × height (mm) | Estimated PLA | Close-up |
|---|---:|---:|---|
| [P-51D Mustang](parts/mustang.stl) | 37.72 × 43.28 × 10.45 | 0.88 m | [Bubble canopy and belly scoop](renders/mustang.png) |
| [FG-1D Corsair](parts/corsair.stl) | 39.38 × 47.96 × 11.51 | 1.17 m | [Inverted gull wings](renders/corsair.png) |
| [P-38L Lightning](parts/lightning.stl) | 44.26 × 60.83 × 9.57 | 1.83 m | [Twin booms](renders/lightning.png) |
| [B-17G Flying Fortress](parts/fortress.stl) | 86.95 × 121.36 × 22.61 | 7.41 m | [Four engines and glazed nose](renders/fortress.png) |
| [One of each](four_planes.stl) | 145.26 × 172.39 × 22.61 | 11.24 m | [Relative sizes](renders/plate.png) |

For a quick first trial, print the Mustang. Load in **millimeters at 100%**, keep the supplied orientation and center the file. Keep the four models together when importing the full plate. **Enable supports** under the wings, engine noses and tails. Check access between the Lightning's booms and around the Corsair's wing bends. Remove the support in small sections while holding each wing close to the cut.

The estimates include supports and brim. The [Ender 3 V2 inspection profile](../battleship/validation/ender3v2.ini) uses 1.75 mm PLA, a 0.4 mm nozzle, 0.16 mm layers, a 0.20 mm first layer, three perimeters, 18% fill, a 3 mm brim and 45° automatic supports. Check your own slicer preview before printing. Support removal and physical prints remain untested.

## Scale and verification

The models use the [Chooch fleet scale](../battleship/README.md#fleet-scale-and-wooden-carrier-dimensions) of **1:260.57**. Length and span follow the museum dimensions for the [Mustang](https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/196263/north-american-p-51d-mustang/), [Corsair](https://www.history.navy.mil/content/history/museums/nnam/explore/collections/aircraft/f/fg-1d-corsair.html), [Lightning](https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/196280/lockheed-p-38l-lightning/) and [Flying Fortress](https://planesoffame.org/aircraft/plane-B-17G). Wings, fins and canopy frames are thickened for handling. Other contours and markings are stylized.

Each [individual STL](validation/stl_integrity.json) passed the closed mesh, winding, volume, bed contact and intersection checks. The [combined plate and Blender meshes](validation/plate.json) matched the individual triangles after placement. [Slic3r](validation/slicer_report.json) produced in-bounds paths for all five files and continuous model layers for each airplane through its expected height. Early checks found slivers and overlaps at the control surface ends. The [first export](validation/unsimplified.json) and [initial tip check](validation/first_caps.json) predate the corrected triangulation and nose joint.

## Rebuild

From this directory, use Python 3.11 with manifold3d 4.0.0 and NumPy 2.4.6 for the solids, Blender 3.4.1 for the scene and checks, and Slic3r 1.3.0 with Pillow for inspection. The portrait sheet uses Noto Sans. The scripts reuse the neighboring battleship project's studio material helper, mesh checks and slicer profile. Rebuilding replaces the generated files here.

```sh
python3 src/build.py
blender -b --factory-startup -t 14 --python-exit-code 1 --python src/studio.py -- 1080 64 fortress lightning corsair mustang plate
blender -b --factory-startup -t 8 --python-exit-code 1 --python src/check.py
python3 src/slice.py
python3 src/sheet.py
```
