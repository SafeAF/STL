"""Label and juxtapose actual Blender renders; no geometry is illustrated/fabricated."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
font_path='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font=ImageFont.truetype(font_path,22)
board=Image.new('RGB',(1600,1080),'#16232d');d=ImageDraw.Draw(board)
for idx,(folder,label) in enumerate([('baseline','v0.1 - preserved foundation'),('final','v0.2 - generated hybrid display model')]):
    im=Image.open(ROOT/'renders'/folder/'bow_three_quarter.png').convert('RGB').resize((800,500))
    board.paste(im,(idx*800,62));d.text((idx*800+24,22),label,font=font,fill='white')
    overhead=Image.open(ROOT/'renders'/folder/'overhead.png').convert('RGB').resize((800,500))
    board.paste(overhead,(idx*800,562))
board.save(ROOT/'renders/final/comparison_v01_v02.png')
print('Saved actual-render comparison')
