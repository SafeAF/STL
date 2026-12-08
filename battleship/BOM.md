# Chooch v0.2 bill of materials

All dimensions are millimeters. Inventory is generated from `models/layout.json`. Quantities describe the rendered assembly; print one additional clearance coupon. Optional metal pivot pins replace the three printed pivot pins. The existing wooden hull is reference-only and excluded from the print list. Legacy root-level `parts/*.stl` belong to v0.1 and must not be mixed into this inventory.

| Successor STL | Installed qty | Print bounds X x Y x Z (mm) | Orientation | Support/assembly note |
|---|---:|---|---|---|
| [main_turret](parts/turrets/main_turret.stl) | 3 | 62 x 52 x 22.8 | Flat base down | Socket roofs span 5.35 mm. Inspect bridging; localized support may help mantlet undersides. |
| [main_barrel_solid](parts/turrets/main_barrel_solid.stl) | 9 | 8 x 8 x 52 | Peg down, vertical; 4 mm brim | Solid decorative replica. Adhesive shoulder; no muzzle bore. Slow outer walls. |
| [barbette_low](parts/turrets/barbette_low.stl) | 2 | 55 x 55 x 7 | Flat base down | No supports expected; inspect preview |
| [barbette_high](parts/turrets/barbette_high.stl) | 1 | 55 x 55 x 26 | Flat base down | No supports expected; inspect preview |
| [pivot_pin](parts/turrets/pivot_pin.stl) | 3 | 4 x 4 x 12 | Flat end down; brim | Optional: substitute 4 mm steel/brass pin, deburr ends. Do not glue rotating half. |
| [deckhouse](parts/superstructure/deckhouse.stl) | 1 | 160 x 72 x 15 | Flat base down | No supports expected; inspect preview |
| [conning_level](parts/superstructure/conning_level.stl) | 1 | 50 x 44 x 20 | Flat base down | No supports expected; inspect preview |
| [bridge_level](parts/superstructure/bridge_level.stl) | 1 | 46 x 52 x 26 | Flat base down | Flat bottom; support the underside of outer braces/roof lip if preview requires. |
| [observation_deck](parts/superstructure/observation_deck.stl) | 1 | 56 x 58 x 6.2 | Flat base down | No supports expected; inspect preview |
| [wheelhouse](parts/superstructure/wheelhouse.stl) | 1 | 36 x 36 x 17 | Flat base down | No supports expected; inspect preview |
| [director_pedestal](parts/superstructure/director_pedestal.stl) | 1 | 19 x 19 x 8 | Flat base down | No supports expected; inspect preview |
| [rangefinder](parts/superstructure/rangefinder.stl) | 2 | 17 x 42 x 8.45 | Flat base down | Horizontal optical tube needs localized supports under outboard ends. |
| [aft_director_tower](parts/superstructure/aft_director_tower.stl) | 1 | 38 x 35 x 29 | Flat base down | Roof lip may need localized support. |
| [funnel_open](parts/funnels/funnel_open.stl) | 2 | 32 x 27 x 44 | Flat base down | No supports expected; inspect preview |
| [secondary_turret](parts/turrets/secondary_turret.stl) | 4 | 26 x 22 x 13.5 | Flat base down | Twin decorative sockets; inspect bridging and mantlet undersides. |
| [secondary_barrel_solid](parts/turrets/secondary_barrel_solid.stl) | 8 | 4.2 x 4.2 x 24 | Peg down, vertical; 3 mm brim | Solid decorative barrel; no muzzle bore. |
| [anchor_windlass](parts/deck_fittings/anchor_windlass.stl) | 1 | 22 x 14 x 11 | Flat base down | Localized supports beneath horizontal drum; 2 mm plate on bed. |
| [bollard_pair](parts/deck_fittings/bollard_pair.stl) | 4 | 13 x 8 x 6.7 | Flat base down | No supports expected; inspect preview |
| [mooring_cleat](parts/deck_fittings/mooring_cleat.stl) | 4 | 14 x 7 x 6.5 | Flat base down | Small horn overhangs; inspect bridging. |
| [deck_hatch](parts/deck_fittings/deck_hatch.stl) | 5 | 12 x 10 x 3.15 | Flat base down | No supports expected; inspect preview |
| [cowl_ventilator](parts/deck_fittings/cowl_ventilator.stl) | 4 | 11 x 11 x 13 | Flat base down | No supports expected; inspect preview |
| [skylight](parts/deck_fittings/skylight.stl) | 1 | 20 x 12 x 7 | Flat base down | No supports expected; inspect preview |
| [storage_locker](parts/deck_fittings/storage_locker.stl) | 4 | 14 x 7.5 x 9 | Flat base down | No supports expected; inspect preview |
| [cable_reel](parts/deck_fittings/cable_reel.stl) | 2 | 13 x 10 x 9.5 | Flat base down | Localized support under reel rims. |
| [lifeboat](parts/deck_fittings/lifeboat.stl) | 2 | 38 x 15 x 7 | Flat keel down | Support seat undersides inside cockpit; remove through open top. |
| [boat_cradle](parts/deck_fittings/boat_cradle.stl) | 2 | 28 x 13 x 3.2 | Flat base down | No supports expected; inspect preview |
| [davit_socket](parts/deck_fittings/davit_socket.stl) | 4 | 5 x 5 x 4 | Flat base down | No supports expected; inspect preview |
| [searchlight](parts/deck_fittings/searchlight.stl) | 2 | 9 x 9 x 14.75 | Flat base down | Supports beneath light housing; paint blind lens recess ivory. |
| [light_aa_mount](parts/deck_fittings/light_aa_mount.stl) | 4 | 17 x 12 x 8 | Flat base down | Integral solid decorative barrels need support from bed. Delicate; slow printing. |
| [mast_foot](parts/superstructure/mast_foot.stl) | 1 | 9 x 9 x 5 | Flat base down | No supports expected; inspect preview |
| [mast_platform](parts/superstructure/mast_platform.stl) | 1 | 20 x 20 x 2.4 | Flat base down | No supports expected; inspect preview |
| [tripod_socket](parts/superstructure/tripod_socket.stl) | 2 | 7 x 7 x 5 | Flat base down | Angled 1.6 mm bore for 1.2 mm stay. Ream after printing; marked orientation follows mast. |
| [radar_array](parts/superstructure/radar_array.stl) | 1 | 14 x 28 x 1.744 | Large frame flat on bed | Rotate Y=90 deg in assembly; saddle notch sits against 2 mm mast, glue or lash. |
| [railing_shoe](parts/deck_fittings/railing_shoe.stl) | 18 | 3.6 x 3.6 x 2.4 | Flat base down | Optional glue-on shoe for 0.8 mm brass stanchion; avoids drilling hull edge. |
| [ladder_foot](parts/deck_fittings/ladder_foot.stl) | 2 | 7 x 3.2 x 2.4 | Flat base down | No supports expected; inspect preview |
| [clearance_coupon](parts/test_pieces/clearance_coupon.stl) | 1 test / 0 installed | 64 x 24 x 6.7 | Flat base down | Print one. One/two/three ticks = +0.20/+0.35/+0.50 mm diametral allowance; 4 mm row Y=-5, 5 mm row Y=+5. |

## Nonprinted stock

Cut lengths below are net modeled lengths, without kerf, trial bends or soldering allowance. Buy at least 25% extra rod/wire and make a jig. Individual endpoints and lengths are in [metal_cut_list.csv](templates/metal_cut_list.csv). Coordinates are assembled positions, not bend-flat development.

| Stock | Net quantity/length | Suggested purchase |
|---|---:|---|
| Existing wooden hull | 1, 711.2 x 120.65 x 38.1 | Already fabricated; measure before drilling |
| Steel or brass turret pivot, diameter 4 | 3 x 12 | Optional substitute for printed pins |
| Locating dowels/rod, diameter 2 | 16 x about 6 | Optional; 3 mm into wood plus 3 mm part engagement; dry fit first |
| brass rod, diameter 0.8 | 24 pieces, 246.6 mm net | >= 308 mm plus working allowance |
| brass rod, diameter 1 | 1 pieces, 46.0 mm net | >= 58 mm plus working allowance |
| brass rod, diameter 1.2 | 10 pieces, 279.3 mm net | >= 349 mm plus working allowance |
| brass rod, diameter 2 | 1 pieces, 129.0 mm net | >= 161 mm plus working allowance |
| brass wire, diameter 0.45 | 20 pieces, 1236.4 mm net | >= 1546 mm plus working allowance |
| brass wire, diameter 0.6 | 14 pieces, 61.6 mm net | >= 77 mm plus working allowance |
| dark thread, diameter 0.25 | 2 pieces, 701.4 mm net | >= 877 mm plus working allowance |
| wire/thread, diameter 0.35 | 4 pieces, 31.2 mm net | >= 39 mm plus working allowance |
| Miniature anchor chain | 2 x 26 mm, 1.5-2 mm link pitch | 100 mm length gives handling allowance |
| Optional thin brass sheet | 0.3-0.5 mm, about 30 x 40 | Alternate radar frame, described in BUILD |
| Adhesive | Small quantities | Epoxy for wood-to-plastic; CA for test-fitted small fittings |
| PLA/PLA+ | Slice mass depends on support/infill and material | Three walls, 0.16 mm layers, 18% infill starting point |
| Finishing | Primer, naval gray, gunmetal, matte black, wood clear finish | Mask all moving/mating surfaces |
| Solder/flux | Small quantity | Assemble brass off the model in a jig; clean before painting |

No hardware is powered. All barrels and small gun representations are solid, decorative and nonfunctional.
