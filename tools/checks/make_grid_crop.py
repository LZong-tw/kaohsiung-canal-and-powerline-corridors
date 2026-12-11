"""在一張 Web Mercator 裁切圖上裁出指定範圍並畫經緯度格線，供人工讀座標（第一輪用）。
Crop a Web Mercator image to a box and draw a lon/lat grid for reading coordinates by eye (used in round 1).

用法 Usage: make_grid_crop.py src.png W E S N cW cE cS cN step out.jpg [scale]"""
import sys, math
from PIL import Image, ImageDraw
src=sys.argv[1]; W,E,S,N=map(float,sys.argv[2:6]); cW,cE,cS,cN=map(float,sys.argv[6:10]); step=float(sys.argv[10]); out=sys.argv[11]; sc=float(sys.argv[12]) if len(sys.argv)>12 else 1
im=Image.open(src).convert('RGB')
def my(lat): return math.log(math.tan(math.pi/4+math.radians(lat)/2))
def px(lon,lat):
    x=(lon-W)/(E-W)*im.width; y=(my(N)-my(lat))/(my(N)-my(S))*im.height; return x,y
x0,y0=px(cW,cN); x1,y1=px(cE,cS)
c=im.crop((int(x0),int(y0),int(x1),int(y1))); c=c.resize((int(c.width*sc),int(c.height*sc)))
d=ImageDraw.Draw(c)
def cpx(lon,lat):
    x,y=px(lon,lat); return (x-int(x0))*sc,(y-int(y0))*sc
lon=math.ceil(cW/step)*step
while lon<cE:
    x,_=cpx(lon,cN); d.line([(x,0),(x,c.height)],fill=(0,160,0),width=1); d.text((x+2,2),f"{lon:.3f}",fill=(0,120,0)); lon+=step
lat=math.ceil(cS/step)*step
while lat<cN:
    _,y=cpx(cW,lat); d.line([(0,y),(c.width,y)],fill=(0,160,0),width=1); d.text((2,y+2),f"{lat:.3f}",fill=(0,120,0)); lat+=step
c.save(out,quality=90); print(c.size)
