"""Render the delivered native file in a fresh process, without regenerating it."""
import bpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from studio import render_views
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'models/battleship.blend'))
names=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['bow_three_quarter','stern_three_quarter','port_elevation','overhead','bridge_closeup','turrets_closeup','exploded']
render_views(ROOT/'renders/final',[n for n in names if n!='exploded'])
if 'exploded' in names:
    bpy.context.window.scene=bpy.data.scenes['EXPLODED - assembly order']
    bpy.context.scene.render.filepath=str(ROOT/'renders/final/exploded.png')
    bpy.ops.render.render(write_still=True)
