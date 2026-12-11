"""把校正後舊圖上「沒有資料」的區域設成透明，另存網頁用的 WebP；原圖 JPG 不動。
Make the no-data areas of the registered old maps transparent and save a WebP for the web page; the JPGs are untouched.

沒有資料的三種區域 / Three kinds of no-data area:
1. 純黑帶：中研院把 1945 市街圖左右兩幅拼成圖磚時留下的空隙，RGB 全為 0（約 15 像素、33 m 寬）。
   Pure-black strip: the gap Academia Sinica left between the two 1945 sheets when tiling them (RGB 0, about 33 m wide).
2. 純白塊：缺的圖磚與校正重新取樣時圖外補的白色（RGB 全為 255）。
   Pure-white blocks: missing tiles and the white fill outside the source during resampling (RGB 255).
3. 純灰塊：圖磚來源在圖幅外填的中性灰（RGB 全為 128，1945 年圖右上角）。
   Flat grey blocks: neutral grey (RGB 128) the tile source puts outside the sheet (top right of the 1945 map).
紙面、建物填色都不是純 0、純 255 或均勻的 128 灰，再以 9×9 開運算只留大塊區域，細的黑字與白色細縫不會被挖掉。
Paper and building fills are never exactly 0, 255 or flat 128 grey, and a 9×9 opening keeps only large regions, so thin black text
and small white gaps are not removed. 透明處不補任何內容，不捏造底圖。Nothing is painted in; no content is invented.

輸出 Output: maps/web/<年份>_<圖名>_無資料區透明.webp，並在 maps/overlays.json 寫入 web_file 與 no_data_share。
用法 Usage: python3 tools/mask_no_data.py（在 tools/register_maps.py 之後 / after tools/register_maps.py）
"""
import json, os
import numpy as np
from PIL import Image
from scipy.ndimage import binary_opening, binary_dilation

meta = json.load(open("maps/overlays.json"))
os.makedirs("maps/web", exist_ok=True)
for ov in meta:
    if ov["layer"] == "OpenStreetMap":
        continue
    a = np.asarray(Image.open("maps/" + ov["file"]).convert("RGB")).astype(int)
    black = (a.max(-1) <= 6)
    white = (a.min(-1) >= 250)
    st = np.ones((9, 9), bool)
    grey = (a.min(-1) == a.max(-1)) & (np.abs(a[..., 0] - 128) <= 1)
    # 黑帶兩側有壓縮與重新取樣造成的灰邊，往外多挖 4 像素（約 9 m） / the strip has blurred edges from compression and resampling, so widen by 4 px (about 9 m)
    nodata = binary_dilation(binary_opening(black, st), iterations=4) | binary_opening(white, st) | binary_opening(grey, st)
    rgba = np.dstack([a.astype(np.uint8), np.where(nodata, 0, 255).astype(np.uint8)])
    name = ov["file"].rsplit(".", 1)[0] + "_無資料區透明.webp"
    Image.fromarray(rgba, "RGBA").save("maps/web/" + name, quality=82, method=6)
    ov["web_file"] = "web/" + name
    ov["no_data_share"] = round(float(nodata.mean()), 4)
    print(name, "no-data share %.3f" % nodata.mean(), os.path.getsize("maps/web/" + name) // 1024, "KB")
json.dump(meta, open("maps/overlays.json", "w"), ensure_ascii=False, indent=1)
