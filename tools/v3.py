# 시트 여러 장을 원래 크기로 세로로 합침
import sys;from PIL import Image
a=[Image.open(f'work/png/{x}.png') for x in sys.argv[1:]]; o=Image.new('RGB',(max(i.width for i in a),sum(i.height for i in a))); y=0
for i in a: o.paste(i,(0,y)); y+=i.height
o.save('work/png/z.png'); print(o.size)
