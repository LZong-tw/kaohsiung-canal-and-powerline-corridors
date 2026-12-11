"""產生 figures/ 下的校正與描線檢查圖。Generate the registration and tracing check figures under figures/.

舊圖校正檢查：在校正後的舊圖上疊臨港線專案的鐵道線（藍），看鐵道符號是否落在線上。
描線檢查：把新河道（藍）、舊河線（紅，含一路到愛河的下游段）疊到各年圖與 OSM 上。
Registration checks: railways from the harbour project (blue) over each registered map.
Tracing checks: new channel (blue) and old channel (red, including the lower reach to the Love River) over each map and OSM."""
import sys, json, os
sys.path.insert(0, "tools")
from PIL import Image, ImageDraw
from geo import overlay, Frame

RAIL = json.load(open("data/intermediate/context_railways_from_harbour_project.json"))["lines"]
CANAL = json.load(open("data/intermediate/canal_1989_traced.json"))["coordinates"]
S45 = json.load(open("data/intermediate/stream_1945_traced.json"))
LOW = json.load(open("data/intermediate/stream_lower_reach_to_love_river_traced.json"))["sections"]
OLD = [S45["main"], S45["east"], S45["south"], S45["south_right"]] + [LOW[k] for k in ("link_1945", "channel_1945", "hidden_1955", "mouth_1945")]

def crop(year, W, E, S, N, sc):
    o = overlay(year); im = Image.open("maps/" + o["file"]).convert("RGB"); F = Frame(o["bounds"], im.size)
    x0, y0 = F.px(W, N); x1, y1 = F.px(E, S)
    c = im.crop((int(x0), int(y0), int(x1), int(y1))).resize((int((x1 - x0) * sc), int((y1 - y0) * sc)), Image.LANCZOS)
    tf = lambda p: ((F.px(*p)[0] - int(x0)) * sc, (F.px(*p)[1] - int(y0)) * sc)
    return c, ImageDraw.Draw(c), tf

def draw(d, tf, lines, col, w=2):
    for ln in lines: d.line([tf(p) for p in ln], fill=col, width=w)

os.makedirs("figures/舊圖校正檢查", exist_ok=True); os.makedirs("figures/描線檢查", exist_ok=True)
NAMES = {1942: "1942日治地形圖", 1945: "1945美軍市街圖", 1955: "1955美軍地形圖", 1966: "1966美軍地形圖", 1989: "1989經建版"}
SPOTS = [("北端屏東線與凱旋路線分岔", 120.3175, 22.6385), ("南段凱旋路線", 120.3250, 22.6175), ("西段縱貫線與第一臨港線", 120.2950, 22.6390)]
for y, nm in NAMES.items():
    tiles = []
    for label, lo, la in SPOTS:
        c, d, tf = crop(y, lo - .0025, lo + .0025, la - .0023, la + .0023, 2.5)
        draw(d, tf, [v["coordinates"] for v in RAIL.values()], (0, 60, 255), 2)
        d.text((8, 8), label, fill=(200, 0, 0)); tiles.append(c)
    W = sum(t.width for t in tiles) + 10 * (len(tiles) - 1); H = max(t.height for t in tiles)
    out = Image.new("RGB", (W, H), "white"); x = 0
    for t in tiles: out.paste(t, (x, 0)); x += t.width + 10
    out.save(f"figures/舊圖校正檢查/{nm}_校正後疊鐵道線.jpg", quality=85)

for y, nm in list(NAMES.items()) + [(2024, "現代OSM")]:
    c, d, tf = crop(y, 120.280, 120.336, 22.619, 22.640, 1.4 if y != 2024 else 2.8)
    draw(d, tf, [CANAL], (0, 60, 255), 2)
    draw(d, tf, OLD, (230, 0, 0), 2)
    draw(d, tf, [S45["south_gap"]], (230, 120, 0), 1)
    c.save(f"figures/描線檢查/新河道與舊河線_疊{nm}.jpg", quality=85)
for nm, box, y in [("新河道東段_民族路至三多路_疊1989經建版", (120.313, 120.333, 22.622, 22.6375), 1989),
                   ("新河道西段_愛河至民族路_疊1989經建版", (120.286, 120.315, 22.631, 22.639), 1989),
                   ("舊河線_五塊厝一帶_疊1945美軍市街圖", (120.312, 120.336, 22.621, 22.638), 1945),
                   ("舊河線_五塊厝一帶_疊1942日治地形圖互證", (120.312, 120.336, 22.621, 22.638), 1942),
                   ("舊河線南支_1945圖幅接縫處", (120.320, 120.334, 22.6235, 22.6335), 1945),
                   ("舊河線下游段_本流段西端接寬河道_疊1945美軍市街圖", (120.3095, 120.3175, 22.6325, 22.6385), 1945),
                   ("舊河線下游段_寬河道至愛河匯流口_疊1945美軍市街圖", (120.284, 120.300, 22.6305, 22.6375), 1945),
                   ("舊河線下游段_寬河道至愛河匯流口_疊1955美軍地形圖", (120.284, 120.300, 22.6305, 22.6375), 1955),
                   ("舊河線下游段_寬河道至愛河匯流口_疊1942日治地形圖互證", (120.284, 120.300, 22.6305, 22.6375), 1942)]:
    c, d, tf = crop(y, *box, 2.2 if y != 1955 else 4.4)
    draw(d, tf, [CANAL], (0, 60, 255), 1)
    draw(d, tf, OLD, (230, 0, 0), 1)
    draw(d, tf, [S45["south_gap"]], (230, 120, 0), 1)
    c.save(f"figures/描線檢查/{nm}.jpg", quality=85)
print("ok")
