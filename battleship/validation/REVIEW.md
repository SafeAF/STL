# Development review and test ledger

## Phase 1 - baseline

Opened the existing working Blender file; retained its hash and raw world bounds. Examined all eight supplied ship/model photos; no actual wooden-hull photo is present. Inspected all 16 legacy STLs independently: closed oriented edges, positive volume, no degenerate faces. Rendered and visually inspected all four baseline angles. First lighting pass was overexposed and was replaced by the lower-energy studio pass before the baseline commit. A presentation-only 180-degree rotation aligns the legacy imported scene with the authored layout; source files are untouched.

## Phase 2 - major assemblies

Generated 16 successor part types and the native editable scene. Independent binary-STL round trip passed for all 16: single connected component, manifold edges/vertices, consistent winding, valid stored normals, positive volume, zero duplicate/degenerate faces and zero nonadjacent BVH triangle-intersection candidates. Flat bed contact and Ender 3 V2 envelope checks passed. All deck-mounted major bounding footprints lie inside the approximate reference hull, with minimum conservative clearance 2.055 mm. Receipt: `stl_major_assemblies.json`.

Visually inspected bow quarter, bridge closeup and forward turret closeup. The layered bridge, recessed windows and open funnels are substantially clearer than baseline. The turret roof's intersecting seams look heavy at this scale; simplify them in the next refinement. The missing mast/handling gear is intentional in the major-assemblies checkpoint. No slicing, physical fit or printing has been demonstrated at this checkpoint.

## Phase 3 - deck and hybrid fabrication

Added a bounded selection of windlass, bitts, cleats, hatches, cowl ventilators, skylight, lockers, reels, hollow boats with seats, cradles, davit sockets, searchlights and light AA replicas. Added brass tripod mast/stays/yard, wire ladders/rails, chain links and dark-thread rigging as explicit nonprinted scene geometry. Angled stay sockets follow the actual mast-stay directions. The turret roof now has one restrained seam and an inspection panel, with eased armor edges. Hull side material is gray; the original hull vertices and deck dimensions remain unchanged.

Final inventory: 36 unique printable types, 105 installed printed instances and one additional tolerance coupon. Eighteen rail-style shoes include two thread-stay feet. Printed mast stay feet are separate from the four vertical davit sockets. BOM, endpoint-based metal cut list and assembly instructions distinguish print and nonprint stock. The existing wooden hull never enters the STL inventory.

The first assembly Boolean audit found 24 nonzero solid overlaps: nine main barrel shoulders, eight secondary barrel shoulders, two forward ventilators, one aft skylight and four davit feet. This failed receipt is retained as `assembly_interference_attempt01.json`; the companion successful single-part checks are `stl_full_attempt01.json`. Corrected barrel seating, moved ventilators/skylight, and moved davit uprights clear of cradles. Rechecked the assembled printed solids; no overlap exceeded the 0.05 mm3 numerical threshold. Metal parts and glue are explicitly excluded from that Boolean test. Visual inspection additionally moved ladders outside the armor and lengthened bridge top ties to meet the tower.
