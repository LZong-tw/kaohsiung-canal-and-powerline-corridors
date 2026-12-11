"""從中研院「臺灣百年歷史地圖」圖磚快取拼出疊圖用的底圖，並記下每張圖的經緯度範圍與偏移校正。

用法：python3 tools/make_overlays.py <圖磚快取資料夾，例如 ../kaohsiung-harbour-rail-map/pipeline/h>
輸出：maps/<年份>_<圖名>.jpg 與 maps/overlays.json

圖磚是 Web Mercator（GoogleMapsCompatible），所以裁出的影像在 Leaflet 用 imageOverlay 以四角經緯度放置即可對齊。
偏移校正只移動影像的四角，不改影像本身；校正量與量法見 METHODS.md〈各圖的偏移〉。
"""
import json, math, os, sys
from PIL import Image

CACHE = sys.argv[1]
W, E, S, N = 120.300, 120.350, 22.612, 22.642  # 疊圖範圍
LAYERS = [
    # (年份, 圖層, 副檔名, 縮放, 標題, 東西校正°, 南北校正°, 依據)
    (1942, "JM25K_1942", "png", 16, "1942 日治二萬五千分一地形圖（昭和修正版）", -0.00032, +0.00030,
     "以凱旋路軍需倉庫鐵道（今輕軌）與屏東線位置對量，約偏東 33 m、偏南 33 m"),
    (1945, "AMCityPlan_1945", "png", 16, "1945 美軍 AMS L991 高雄市街圖", +0.00056, -0.00037,
     "以同一鐵道與屏東線對量，左側圖幅約偏西 58 m、偏北 41 m；右側圖幅（約 120.3235°E 以東）另有拼接誤差，未另行校正"),
    (1955, "TM25K_1955", "png", 15, "1955 美軍 AMS 二萬五千分一地形圖", 0, 0, "未校正，誤差約 20–30 m"),
    (1966, "TM25K_1966", "png", 15, "1966 美軍 AMS 二萬五千分一地形圖", 0, 0, "未校正，誤差約 20–30 m"),
    (1989, "TM25K_1989", "jpg", 16, "1989 經建版二萬五千分一地形圖（第一版）", 0, 0,
     "以凱旋路鐵道對量偏東約 12 m，未校正"),
]

# 英文標題與校正說明（中英並列）
EN = {
    1942: ("1942 Japanese-era 1:25,000 topographic map (Showa revision)",
           "Aligned on the Kaixuan Rd military depot railway (now light rail) and the Pingtung Line: about 33 m east and 33 m south; corrected"),
    1945: ("1945 US Army AMS L991 Kaohsiung city plan",
           "Aligned on the same railways: left sheet about 58 m west and 41 m north, corrected; the right sheet (east of about 120.3235°E) has an extra sheet-join error, not corrected"),
    1955: ("1955 US Army AMS 1:25,000 topographic map", "Not corrected; error about 20–30 m"),
    1966: ("1966 US Army AMS 1:25,000 topographic map", "Not corrected; error about 20–30 m"),
    1989: ("1989 Economic Construction 1:25,000 topographic map (1st edition)",
           "About 12 m east against the Kaixuan Rd railway; not corrected"),
}

def txy(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n

os.makedirs("maps", exist_ok=True)
meta = []
for year, layer, ext, z, title, dx, dy, basis in LAYERS:
    x0, y0 = txy(W, N, z); x1, y1 = txy(E, S, z)
    img = Image.new("RGB", ((int(x1) - int(x0) + 1) * 256, (int(y1) - int(y0) + 1) * 256), "white")
    missing = 0
    for tx in range(int(x0), int(x1) + 1):
        for ty in range(int(y0), int(y1) + 1):
            f = os.path.join(CACHE, layer, f"{z}_{tx}_{ty}.{ext}")
            try:
                img.paste(Image.open(f).convert("RGB"), ((tx - int(x0)) * 256, (ty - int(y0)) * 256))
            except Exception:
                missing += 1
    img = img.crop((int((x0 - int(x0)) * 256), int((y0 - int(y0)) * 256),
                    int((x1 - int(x0)) * 256), int((y1 - int(y0)) * 256)))
    name = f"{year}_{layer}.jpg"
    img.save(os.path.join("maps", name), quality=82, optimize=True)
    meta.append({"year": year, "layer": layer, "title": title, "file": name, "zoom": z,
                 "bounds_raw": [[S, W], [N, E]],
                 "shift_deg": {"lon": dx, "lat": dy},
                 "bounds": [[S + dy, W + dx], [N + dy, E + dx]],
                 "correction_basis": basis,
                 "title_en": EN[year][0], "correction_basis_en": EN[year][1], "missing_tiles": missing})
    print(name, img.size, "missing", missing)
json.dump(meta, open("maps/overlays.json", "w"), ensure_ascii=False, indent=1)
