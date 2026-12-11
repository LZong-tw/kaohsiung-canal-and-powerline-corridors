"""把描線疊到指定年份的校正後舊圖上，裁出範圍輸出檢查圖。
Draw traced lines on a registered map and crop a check image.
用法 Usage: draw_lines_on_map.py <年份> <W> <E> <S> <N> <放大倍率> <輸出檔> <json:color> [...]"""
import sys, json
sys.path.insert(0, "tools")
from PIL import Image, ImageDraw
from geo import overlay, Frame
y = int(sys.argv[1]); W, E, S, N = map(float, sys.argv[2:6]); sc = float(sys.argv[6]); out = sys.argv[7]
o = overlay(y); im = Image.open("maps/" + o["file"]).convert("RGB"); F = Frame(o["bounds"], im.size)
x0, y0 = F.px(W, N); x1, y1 = F.px(E, S)
c = im.crop((int(x0), int(y0), int(x1), int(y1))).resize((int((x1 - x0) * sc), int((y1 - y0) * sc)))
d = ImageDraw.Draw(c)
for spec in sys.argv[8:]:
    path, col = spec.rsplit(":", 1)
    js = json.load(open(path)); lines = js["coordinates"] if "coordinates" in js else js
    if isinstance(lines, dict): lines = list(lines.values())
    if lines and isinstance(lines[0][0], (int, float)): lines = [lines]
    for ln in lines:
        d.line([((F.px(*p)[0] - int(x0)) * sc, (F.px(*p)[1] - int(y0)) * sc) for p in ln], fill=col, width=1)
c.save(out, quality=90); print(out, c.size)
