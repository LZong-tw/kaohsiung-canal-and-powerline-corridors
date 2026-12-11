"""把校正後的底圖切成 WebP 圖磚，輸出到 site/t/<年份>/{z}/{x}/{y}.webp。
Cut the registered base maps into WebP tiles at site/t/<year>/{z}/{x}/{y}.webp.

python3 tools/make_base_tiles.py

為什麼要切圖磚 Why tiles：
  原本每個年份是一張 3169×1515 的大圖，用 L.imageOverlay 放上地圖。放大到 z19 時那張圖會被撐到
  兩萬多像素寬，超過許多手機 GPU 的單張貼圖上限，縮放時底圖跟不上線條。切成 256×256 圖磚後，
  每次只畫看得到的小圖；比原圖解析度更高的層級由 Leaflet 放大原生層級的圖磚（maxNativeZoom）。
  做法照臨港線專案的 pipeline/basetiles.py。
  A single 3169×1515 image per year is stretched past many phone GPUs' texture limit at z19.
  Tiles draw only what is visible; zooms above the native level are upscaled by Leaflet
  (maxNativeZoom). Follows the harbour project's pipeline/basetiles.py.

細節 Details：
  - 圖的四角在 maps/overlays.json 的 bounds；像素視為 Web Mercator 下等距（3 km 範圍內與緯度等距差不到 0.1 像素）。
    Corners come from bounds in maps/overlays.json; pixels are taken as evenly spaced in Web Mercator.
  - 原生層級取 overlays.json 的 zoom（1942、1945、1989 為 16，1955、1966、OSM 為 15），往下切到 z14。
    Native zoom is overlays.json's zoom; tiles are cut down to z14.
  - 圖外與無資料區透明（tools/mask_no_data.py 已把無資料區設成透明）。
    Outside the map and no-data areas are transparent.
  - 已有的圖磚若與新切的看起來相同（平均差 < 3、透明範圍相同）就不重寫，避免每次重跑整批變動。
    Existing tiles that look the same (mean difference < 3, same transparency) are not rewritten.
"""
import glob, io, json, math, os, pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "site/t"
ZMIN = 14
PAD = 0.0005  # 與 tools/site_template.html 的 AREA.pad(-0.0005) 一致 / matches the page


def gx(lon, z):
    return (lon + 180) / 360 * 2 ** z * 256


def gy(lat, z):
    return (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * 2 ** z * 256


def same(path, new):
    if not os.path.exists(path):
        return False
    o = np.asarray(Image.open(path).convert("RGBA"), np.int16)
    n = np.asarray(new, np.int16)
    if (np.abs(o[..., 3] - n[..., 3]) > 8).mean() > 0.0005:
        return False
    m = n[..., 3] > 128  # 半透明邊緣的顏色經壓縮後不穩，不比 / semi-transparent edge colours are unstable after compression
    return not m.any() or np.abs(o[..., :3] - n[..., :3])[m].mean() < 3


def main():
    ov = json.loads((ROOT / "maps/overlays.json").read_text())
    stale = set(glob.glob(str(OUT / "*/*/*/*.webp")))
    count = kept = 0
    for o in ov:
        src = Image.open(ROOT / "maps" / (o.get("web_file") or o["file"])).convert("RGBA")
        (S, W), (N, E) = o["bounds"]
        zn = o["zoom"]
        for z in range(ZMIN, zn + 1):
            x0, x1, y0, y1 = gx(W, z), gx(E, z), gy(N, z), gy(S, z)
            sx, sy = (x1 - x0) / src.width, (y1 - y0) / src.height  # 目標像素 / 原圖像素
            im = src if z == zn else src.resize((max(1, round(src.width * sx)), max(1, round(src.height * sy))), Image.LANCZOS)
            kx, ky = im.width / (x1 - x0), im.height / (y1 - y0)
            # 圖磚範圍與網頁一致：網頁把範圍往內縮 0.05%（AREA.pad(-0.0005)），範圍內每張都寫，全透明的也寫，
            # Leaflet 才不會抓到 404。/ Same tile range as the page's slightly shrunk bounds; write every tile in it, even empty ones.
            px, py = (x1 - x0) * PAD, (y1 - y0) * PAD
            tx0, ty0, tx1, ty1 = int((x0 + px) // 256), int((y0 + py) // 256), int((x1 - px) // 256), int((y1 - py) // 256)
            for tx in range(tx0, tx1 + 1):
                for ty in range(ty0, ty1 + 1):
                    # 圖磚像素 (u, v) → 原圖像素：((tx*256+u) - x0) * kx
                    tile = im.transform((256, 256), Image.AFFINE,
                                        (kx, 0, (tx * 256 - x0) * kx, 0, ky, (ty * 256 - y0) * ky),
                                        resample=Image.BILINEAR, fillcolor=(0, 0, 0, 0))
                    d = OUT / str(o["year"]) / str(z) / str(tx)
                    d.mkdir(parents=True, exist_ok=True)
                    path = str(d / f"{ty}.webp")
                    stale.discard(path)
                    count += 1
                    buf = io.BytesIO()
                    tile.save(buf, "WEBP", quality=82, method=6)
                    # 與壓縮後的新圖磚比，才不會把壓縮誤差當成改變 / compare after compression so codec noise is not a change
                    if os.path.exists(path) and (open(path, "rb").read() == buf.getvalue() or same(path, Image.open(buf).convert("RGBA"))):
                        kept += 1
                        continue
                    open(path, "wb").write(buf.getvalue())
        o["tiles"] = {"url": f"t/{o['year']}/{{z}}/{{x}}/{{y}}.webp", "min_zoom": ZMIN, "native_zoom": zn}
    for p in stale:
        os.remove(p)
    for d in sorted((p for p in glob.glob(str(OUT / "**"), recursive=True) if os.path.isdir(p)), reverse=True):
        if not os.listdir(d):
            os.rmdir(d)
    (ROOT / "maps/overlays.json").write_text(json.dumps(ov, ensure_ascii=False, indent=1) + "\n")
    print("tiles", count, "kept", kept, "removed", len(stale))


if __name__ == "__main__":
    main()
