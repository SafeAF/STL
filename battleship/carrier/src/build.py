"""World coordinates from the bow, starboard positive, flight deck at Z=0."""
import air
from solids import place,layout

air.build()
for x,y,name in [(112,0,'fighter'),(176,0,'fighter'),(234,-23,'folded'),(290,-23,'folded'),
                 (346,-23,'folded'),(402,-23,'folded'),(493,0,'avenger'),(565,0,'avenger')]:
    place(name,x,y,5.6)
    place('gear',x,y,5.6,(180,0,0))
for x,y,name in [(238,21,'tractor'),(269,21,'fuel_cart'),(340,21,'rescue_truck'),(410,21,'tractor')]:
    place(name,x,y,0)
# Separate display areas above the studio table, outside the carrier envelope.
place('twin',270,-144,5.6)
place('gear',270,-144,5.6,(180,0,0))
place('saddle',365,-144,0)
place('main_float',365,-144,1.6)
place('spotter',365,-144,9.68)
for s in (-1,1):
    place('tip_float',362,-144+s*14,4.68)
from solids import poses,parts
air.propellers()
for row in list(poses):
    name = row["part"]
    if name not in ("fighter","folded","avenger","twin","spotter"):
        continue
    x,y,z = row["position_mm"]
    length,span,h = parts[name]["dimensions_mm"]
    dx = dict(fighter=47.2,folded=47.2,avenger=58.2,twin=59,spotter=44.2)[name]
    dz = dict(fighter=11.45,folded=18,avenger=11.2,twin=11.95,spotter=10.6)[name]
    start = dict(avenger=25.8,spotter=20.8).get(name,21.8)
    for offset in ([-14*span/88,14*span/88] if name=="twin" else [0]):
        place("propeller",x-start*length/dx,y+offset,z+4.15*h/dz,(0,-90,0))

import ship
ship.build()
layout()
