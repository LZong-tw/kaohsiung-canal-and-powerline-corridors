"""從中研院「臺灣百年歷史地圖」圖磚快取拼出舊圖原圖，另從 OSM 圖磚拼出現代底圖。
Stitch the raw old maps from the Academia Sinica tile cache, and a modern base from cached OSM tiles.

用法 Usage:
  python3 tools/make_overlays.py <臨港線 repo 路徑 / path to kaohsiung-harbour-rail-map>
輸出 Output:
  maps/raw/<年份>_<圖名>.jpg（未校正原圖 / unregistered）、maps/2024_OpenStreetMap.jpg、maps/overlays.json
  舊圖的校正由 tools/register_maps.py 處理。Registration is done by tools/register_maps.py.

圖磚是 Web Mercator，裁出的影像在 Leaflet 用 imageOverlay 以四角經緯度放置即可。
Tiles are Web Mercator, so a crop can be placed in Leaflet by its corner coordinates.
"""
import json, math, os, sys
from PIL import Image

REPO = sys.argv[1]
W, E, S, N = 120.278, 120.346, 22.614, 22.644  # 範圍 / extent（西界延到愛河以西，含幸福川天然河道的出口 / west edge extended past the Love River to include the natural mouth）
LAYERS = [
    # (年份, 圖層, 副檔名, 縮放, 標題, 英文標題, 校正搜尋的先驗偏移 [往東 m, 往南 m])
    (1942, "JM25K_1942", "png", 16, "1942 日治二萬五千分一地形圖（昭和修正版）",
     "1942 Japanese-era 1:25,000 topographic map (Showa revision)", (33, 33)),
    (1945, "AMCityPlan_1945", "png", 16, "1945 美軍 AMS L991 高雄市街圖",
     "1945 US Army AMS L991 Kaohsiung city plan", (-100, -41)),
    (1955, "TM25K_1955", "png", 15, "1955 美軍 AMS 二萬五千分一地形圖",
     "1955 US Army AMS 1:25,000 topographic map", (0, 0)),
    (1966, "TM25K_1966", "png", 15, "1966 美軍 AMS 二萬五千分一地形圖",
     "1966 US Army AMS 1:25,000 topographic map", (14, -3)),
    (1989, "TM25K_1989", "jpg", 16, "1989 經建版二萬五千分一地形圖（第一版）",
     "1989 Economic Construction 1:25,000 topographic map (1st edition)", (7, -11)),
]

def txy(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n

def stitch(path_of, z):
    x0, y0 = txy(W, N, z); x1, y1 = txy(E, S, z)
    img = Image.new("RGB", ((int(x1) - int(x0) + 1) * 256, (int(y1) - int(y0) + 1) * 256), "white")
    missing = 0
    for tx in range(int(x0), int(x1) + 1):
        for ty in range(int(y0), int(y1) + 1):
            try:
                img.paste(Image.open(path_of(tx, ty)).convert("RGB"), ((tx - int(x0)) * 256, (ty - int(y0)) * 256))
            except Exception:
                missing += 1
    img = img.crop((int((x0 - int(x0)) * 256), int((y0 - int(y0)) * 256),
                    int((x1 - int(x0)) * 256), int((y1 - int(y0)) * 256)))
    return img, missing

os.makedirs("maps/raw", exist_ok=True)
meta = []
for year, layer, ext, z, title, title_en, prior in LAYERS:
    img, missing = stitch(lambda tx, ty: os.path.join(REPO, "pipeline/h", layer, f"{z}_{tx}_{ty}.{ext}"), z)
    name = f"{year}_{layer}.jpg"
    img.save(os.path.join("maps/raw", name), quality=90, optimize=True)
    meta.append({"year": year, "layer": layer, "title": title, "title_en": title_en, "file": name, "zoom": z,
                 "bounds": [[S, W], [N, E]], "prior_offset_m": {"east": prior[0], "south": prior[1]},
                 "missing_tiles": missing})
    print(name, img.size, "missing", missing)

# 現代底圖：臨港線 repo 網站已快取的 OSM z15 圖磚 / modern base from the harbour site's cached OSM z15 tiles
img, missing = stitch(lambda tx, ty: os.path.join(REPO, "site/t/15", str(tx), f"{ty}.webp"), 15)
img.save("maps/2024_OpenStreetMap.jpg", quality=85, optimize=True)
meta.append({"year": 2024, "layer": "OpenStreetMap", "title": "現代 OpenStreetMap（臨港線專案快取的 z15 圖磚）",
             "title_en": "Modern OpenStreetMap (z15 tiles cached by the harbour railway project)",
             "file": "2024_OpenStreetMap.jpg", "zoom": 15, "bounds": [[S, W], [N, E]],
             "registration": {"method": "none", "note": "現代座標，不需校正", "note_en": "Already in modern coordinates"},
             "missing_tiles": missing})
print("2024_OpenStreetMap.jpg", img.size, "missing", missing)
json.dump(meta, open("maps/overlays.json", "w"), ensure_ascii=False, indent=1)
