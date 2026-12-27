"""Lay out the four rendered portraits and their measured spans."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
parts = json.loads((root/'models/layout.json').read_text())['parts']
renders = root/'renders'
ink = '#172e3d'
white = '#fcf9f3'
board = Image.new('RGB',(1784,1524),white)
draw = ImageDraw.Draw(board)


def label(x,y,s,size,style='CondensedBold',color=ink,anchor='lm'):
    font = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-'+style+'.ttf',size)
    draw.text((x,y),s,fill=color,font=font,anchor=anchor)


draw.rectangle((0,0,1783,108),fill=ink)
label(34,52,'CHOOCH    /    AIRCRAFT',44,color=white)
label(1750,54,'1 : 260.57     •     ONE-PIECE MODELS',30,'Bold','#ffce6c','rm')
for i,(name,code,title) in enumerate([('mustang','P-51D','Mustang'),('corsair','FG-1D','Corsair'),
                                      ('lightning','P-38L','Lightning'),('fortress','B-17G','Flying Fortress')]):
    x,y = 28+(i%2)*876,137+(i//2)*693
    photo = Image.open(renders/(name+'.png'))
    board.paste(photo.resize((852,627),Image.Resampling.LANCZOS),(x,y))
    label(x,y+657,code,34,color='#9f3926')
    label(x+119,y+657,title,34)
    span = parts[name]['dimensions_mm'][1]
    label(x+849,y+657,f'{span:.1f} mm span',26,'Medium',ink,'rm')
board.save(renders/'lineup.jpg',quality=93,subsampling=0)
