# Chooch-class design and baseline audit

## Foundation and authority

Audit dated 2026-12-08. Started from `4185f6d` on `main` (two existing commits beyond `origin/main`); original procedural design is `eac248a`. Development branch: `chooch-development-v02`. The existing locally edited `battleship.blend` and its untracked `.blend1` backup are preserved byte-for-byte. Their hashes and measured scene bounds are in `validation/baseline_scene.json`. New output goes to `models/battleship.blend`; original Node generator, OBJ, STL files and layout remain the v0.1 source of record.

The wooden hull remains 711.2 x 120.65 x 38.1 mm, deck Z=0. X runs aft from bow; Y negative is port. The working Blender import has negative X/Y coordinates, a 180-degree Z rotation relative to the authored OBJ. Baseline presentation rotates meshes back in memory only. No geometry is changed for the comparison.

## Phase 1 observations before geometry development

Opened the existing native Blender scene headlessly in Blender 3.4.1, inspected named mesh bounds, and rendered bow/stern quarters, elevation and overhead. See `renders/baseline/` and the audit JSON.

- The long, narrow wooden hull and three main battery stations form a useful foundation. Retain A=145, B=231, Y=575 mm; retain two funnels and the central deckhouse footprint.
- The turret armor is closed but extremely plain. Main barrels enter the housing by about 2 mm, giving glue overlap without an alignment socket. There is no rotating pivot interface.
- B barrel underside is Z=32 mm and A roof is Z=27 mm: 5 mm nominal vertical clearance in the shown fore-and-aft arrangement. Rotation remains physically restricted by neighboring fittings.
- The main deckhouse top tapers inward; bridge-tower lower corners slightly overhang that upper surface. Bridge cap projects beyond its tower with no explicit wing supports. Replace these ambiguous joints with engineered landing faces/supports.
- Funnels have closed flat tops and no visual depth. Lifeboats are solid blocks without seats or handling gear. The mast terminates within/just above the lookout disk and lacks a plausible radar/yard arrangement.
- Secondary barrels extend to Y=+/-75 mm beyond the maximum hull half-beam 60.325 mm. This is intentional armament overhang, distinct from a housing or mounting foot overhanging the deck. Keep deck-mounted footprints inside the approximate hull outline.
- No gross isolated floating major assembly is apparent in the aligned views. Existing face/edge checks do not establish assembled interference, slicer success or actual hull fit.
- The vast stretches of open wooden deck suit the hybrid display model. Add selected fittings around mooring, access and boat handling zones rather than covering the wood with arbitrary detail.

## Reference review

All eight initially supplied images were visually examined. They show completed full-size ships and scale models; none showed the builder's actual wooden hull at the initial audit. Existing photographs were already tracked at the starting revision; this work adds no reference photographs and does not duplicate them into deliverables.

`0_QikvYQhmtoHKbfVq.jpg` provides the clearest turret armor, independent mantlets, bridge-window recesses, portholes, doors and open platform supports. The long-name image starting `zY4wMF` shows the value of stepped bridge wings, spare deck space, boat cradles and fine metal mastwork. The image starting `d5Xr0` shows separated funnels, their rims and boat handling around a low deckhouse. Queen Elizabeth's photograph supports layered fire control and narrow mastwork; the New Jersey/Iowa views support a compact armored center, open foredeck and restrained proportions. These are visual influences for a fictional ship, not a claim of historical accuracy or exact scale.

### Builder hull photographs added during development

The user subsequently supplied the local files `references/hull.jpeg` and `references/hull2.jpeg` (described in chat as hull.jpg/hull1.jpg). Both were visually inspected before delivery. The overhead view confirms a broad, uninterrupted wooden deck, a pointed upper bow and rounder lower stern. Its general width distribution supports the preserved layout. The photographed stern appears fuller than the simplified reference, particularly near its tip; retaining the narrower reference is conservative for nearby deck fittings. The oblique view shows substantial solid wood stock, softened edges and a flat-looking top; the modeled underbody remains schematic.

`validation/hull_photo_review.json` records source hashes and coarse normalized silhouette samples, without committing photo pixels. The trace is affected by perspective, tilt, color threshold and tape parallax; it cannot establish millimeter clearances or override the user's 711.2 x 120.65 x 38.1 mm dimensions. No hull geometry or main station moved. Measure actual half-breadths and deck flatness before transferring the template. These two builder photos remain ignored and are not embedded in generated PDFs or comparison renders.

## Design rules for the successor

- Preserve the hull reference vertices and all three main battery station centers. Retain the 160 x 72 mm deckhouse envelope, refining its roof landing and surface details.
- Use chamfered sloping turret armor with three separate solid decorative barrels, recessed sockets, rear access hatch and roof seams. Barbettes receive interchangeable printed or metal 4 mm pivot pins.
- Make the bridge a stack of distinct printable architectural stages: armored lower conning level, windowed bridge, supported observation wings, wheelhouse and director. Recesses are geometry; dark recess paint is a material assignment, not a substitute for modeling.
- Use genuinely recessed funnel interiors, a >=1.2 mm rim, collars and external steam pipes. No hidden functional bore is used in any decorative armament.
- Keep thin railings, ladders, tripod mast stays, yards and rigging in brass/wire. Show their actual intended fabrication geometry in Blender and distinguish it from printed inventory.
- Design print structures primarily >=1.2 mm and engraved/raised features >=0.8 mm; decorative barrel tips >=2.4 mm. Small details can be omitted during finishing. Print test coupons first.
- All fit clearances are parametric hypotheses. No slicer, mesh check, drawing or render proves a successful print or fit to wood.

## Unresolved fit questions

Actual half-breadths at the mounting stations, deck flatness, wood grain direction and available drilling depth are unmeasured. Confirm these before drilling. Check rotating turret sweeps manually, especially B above A and the aft fittings. Ream/adjust holes only after printing the tolerance coupon. No rail hole pattern should be transferred blindly to a photograph-derived edge.
