# Chooch fleet | Destroyer and submarine

Two fully printed waterline models at the [fleet scale of 1:260.57](../README.md#fleet-scale-and-wooden-carrier-dimensions). Print one plate per ship and glue the parts together. Both sit flat on the same surface as the wooden battleship and carrier.

![Assembled destroyer and submarine, rendered from the STL files](renders/escorts.png)

## Choose a plate

**Start with the joint test, then the submarine.** The submarine has three pieces and sliced without supports. Use millimeters at **100%**. Center the complete plate as one group in its supplied orientation. Keep all the flat bases against the bed.

| STL | Pieces | Bed footprint | Estimated 1.75 mm PLA | Supports |
|---|---:|---:|---:|---|
| [00 Joint test](plates/00_joint_test.stl) | 2 | 47 × 20 mm | 1.57 m | None |
| [01 Destroyer](plates/01_destroyer.stl) | 9 | 195 × 186 mm | 68.33 m | Automatic, 45°, including on the model |
| [02 Submarine](plates/02_submarine.stl) | 3 | 188 × 100 mm | 22.92 m | Off |

The inspection slices used an Ender 3 V2, 0.4 mm nozzle, 0.16 mm layers, 0.20 mm first layer, three perimeters, 18% rectilinear infill and a 3 mm brim. Estimates include the brim, skirt and any supports. Check your bed clips and purge line, especially on the destroyer. Its skirt reaches within about 5 mm of the left edge. Use the [individual STLs](parts/) for smaller batches or replacements. Keep the same scale on every piece.

**Test the joint.** Remove the brim, including inside the socket. Place both parts flat and slide the peaked tab into the opening. The two shoulders should meet with both bases flush. Each hull joint uses the same 8 mm tab with 0.32 mm nominal side clearance per side and 0.64 mm extra socket depth. If tight, check for first-layer spread and trim or lightly sand the tab. Keep the mating surfaces free of paint. These are alignment guides for gluing.

![Exploded view of both models, bows at left](renders/assembly.png)

## Assemble the submarine

1. Put the bow with the small deck gun at left. Dry-fit the pointed stern to the bow on a flat surface, check the deck edges and glue the seam.
2. Place the sail (conning tower) across the seam between the four short guide rails and the two end stops. The bridge windows go forward, with the round radar dish aft. The front edge of the base sits 144 mm from the bow.
3. Glue the flat base to both halves. Hold the hull when moving the model. The two thin periscopes are vulnerable to bending.

[Side view of the surfaced submarine](renders/submarine.png)

## Assemble the destroyer

1. Remove supports carefully, especially under the five barrels and around the boats, funnel rims and bridge. Clear the rectangular mast socket behind the bridge. Check that the tab sockets are clean underneath.
2. Dry-fit the bow, twin-funnel middle and stern. Line up the hull sides and decks on a flat surface, then glue both seams.
3. Center one mount on each round pad. From bow to stern, the first **three point forward** and the last **two point aft**. The pad centers are 52, 82, 308, 350 and 382 mm from the bow. Glue in place. The fittings are fixed and decorative.
4. Stand the flat-printed mast upright in the socket, with its grid at the top, crossbar across the ship and raised center rib facing aft. The narrow foot goes in 5 mm, up to the collar. Dry-fit before gluing.

[Side view of the destroyer](renders/destroyer.png) · [Editable Blender model](models/escorts.blend)

## Size alongside the fleet

Length and maximum beam come from the U.S. Navy ship histories below, using 711.2 mm for 608 ft. The profiles, freeboard, heights and fittings are stylized for FDM. The submerged hulls are omitted. Colors are painting suggestions.

| Size reference | Full size length × beam | Assembled length × beam × height | Length in inches |
|---|---|---|---:|
| [USS Fletcher, DD-445](https://www.history.navy.mil/research/histories/ship-histories/danfs/f/fletcher.html) | 376 ft 3 in × 39 ft 8 in | 440.11 × 46.40 × 84.00 mm | 17.33 |
| [USS Gato, SS-212](https://www.history.navy.mil/research/histories/ship-histories/danfs/g/gato-i.html) | 311 ft 9 in × 27 ft 3 in | 364.67 × 31.88 × 57.65 mm | 14.36 |

![Carrier, battleship, destroyer and submarine at common scale](renders/fleet.png)

## Checks and rebuild

- [Binary STL reimport](validation/stl_integrity.json) checked all ten designs for manifold topology, winding, self-intersection candidates, positive volume, bed contact and dimensions. [Plate verification](validation/plates.json) recovered 14 separate pieces and matched each to its source triangles. The [Blender file](validation/native.json) preserves those triangles and poses.
- The [first](validation/attempt01/assembly.json) and [second](validation/assembly_attempt02.json) mast positions intersected the bridge. The socket moved from 132 to 134 and finally 135 mm from the bow. The first joint also drew support under its flat crown. The final peaked design cleared the [test slice](validation/00_joint_test.json). The [final assembly check](validation/assembly.json) found connected parts and no interference above 0.003 mm³, counting gaps below 0.002 mm as contact.
- [Layer sections](validation/sections.json) showed a small new contour under the destroyer muzzle. The [destroyer slice](validation/01_destroyer.json) had [support interface paths](validation/mount_support.json) beneath all five tips. The [submarine slice](validation/02_submarine.json) used the same inspection profile with supports off. All individual parts and plates sliced inside the nominal envelope. Every plate piece had model extrusion from the first layer to within 0.24 mm of its intended top.
- No physical print, joint fit or support removal has been tested. Preview your own slice, especially the small bridges over the submarine's side openings and the supports beneath the destroyer's barrels.

Run from this directory in the fleet checkout. Use Python 3.11 with manifold3d 4.0.0, NumPy 2.4.6 and Pillow, Blender 3.4.1 and Slic3r 1.3.0. These commands overwrite generated escort files. The fleet view reads the released battleship and carrier scenes.

```sh
python3 src/build.py
python3 src/fit.py
blender -b --factory-startup --python-exit-code 1 -t 10 -P src/render.py -- 1800 48 escorts destroyer submarine assembly fleet
blender -b --factory-startup --python-exit-code 1 -t 4 -P src/check.py
python3 src/slice.py
python3 src/verify.py
```
