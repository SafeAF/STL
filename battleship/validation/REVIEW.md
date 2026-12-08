# Development review and test ledger

## Phase 1 - baseline

Opened the existing working Blender file; retained its hash and raw world bounds. Examined all eight supplied ship/model photos; no actual wooden-hull photo is present. Inspected all 16 legacy STLs independently: closed oriented edges, positive volume, no degenerate faces. Rendered and visually inspected all four baseline angles. First lighting pass was overexposed and was replaced by the lower-energy studio pass before the baseline commit. A presentation-only 180-degree rotation aligns the legacy imported scene with the authored layout; source files are untouched.

## Phase 2 - major assemblies

Generated 16 successor part types and the native editable scene. Independent binary-STL round trip passed for all 16: single connected component, manifold edges/vertices, consistent winding, valid stored normals, positive volume, zero duplicate/degenerate faces and zero nonadjacent BVH triangle-intersection candidates. Flat bed contact and Ender 3 V2 envelope checks passed. All deck-mounted major bounding footprints lie inside the approximate reference hull, with minimum conservative clearance 2.055 mm. Receipt: `stl_major_assemblies.json`.

Visually inspected bow quarter, bridge closeup and forward turret closeup. The layered bridge, recessed windows and open funnels are substantially clearer than baseline. The turret roof's intersecting seams look heavy at this scale; simplify them in the next refinement. The missing mast/handling gear is intentional in the major-assemblies checkpoint. No slicing, physical fit or printing has been demonstrated at this checkpoint.
