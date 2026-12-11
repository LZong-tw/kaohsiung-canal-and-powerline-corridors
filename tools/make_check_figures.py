"""把 data/corridors.geojson 疊回 1989、1945 舊圖，輸出 figures/ 的套疊檢查圖。Overlay the traced GeoJSON on the 1989 and 1945 maps as a check."""
import json, math, pathlib
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parent.parent
ov = {o["year"]: o for o in json.loads((ROOT/"maps/overlays.json").read_text())}
COL = {"canal":"red","canal_end":"red","stream":"magenta","powerline":"lime","context_rail":"black","landmark":"blue"}
NAMES = {1989:"描線與1989經建版套疊檢查.jpg", 1945:"描線與1945美軍市街圖套疊檢查.jpg"}
def my(lat): return math.log(math.tan(math.pi/4 + math.radians(lat)/2))
for yr, out in NAMES.items():
    o = ov[yr]; (S, W), (N, E) = o["bounds"]
    im = Image.open(ROOT/"maps"/o["file"]).convert("RGB"); w, h = im.size
    px = lambda lon, lat: ((lon-W)/(E-W)*w, (my(N)-my(lat))/(my(N)-my(S))*h)
    d = ImageDraw.Draw(im)
    for f in json.loads((ROOT/"data/corridors.geojson").read_text())["features"]:
        c = COL[f["properties"]["kind"]]; g = f["geometry"]
        if g["type"] == "LineString": d.line([px(*p) for p in g["coordinates"]], fill=c, width=3)
        else:
            x, y = px(*g["coordinates"]); d.ellipse([x-7, y-7, x+7, y+7], outline=c, width=3)
    im.crop((int(w*.2), 0, int(w*.75), int(h*.9))).save(ROOT/"figures"/out, quality=80)
    print(out)
