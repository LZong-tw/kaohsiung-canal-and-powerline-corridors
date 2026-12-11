"""把 data/corridors.geojson 與 maps/overlays.json 內嵌進 site/index.html，並複製舊圖到 site/maps/。
Embed the GeoJSON and overlay list into site/index.html and copy the map images into site/maps/."""
import json, pathlib, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
tpl = (ROOT/"tools/site_template.html").read_text()
ov = json.loads((ROOT/"maps/overlays.json").read_text())
gj = json.loads((ROOT/"data/corridors.geojson").read_text())
html = tpl.replace("__OVERLAYS__", json.dumps(ov, ensure_ascii=False)).replace("__GEOJSON__", json.dumps(gj, ensure_ascii=False))
# 網頁用無資料區透明的 WebP（tools/mask_no_data.py 產生），沒有的才用原 JPG；舊檔先清掉
# The page uses the WebP with transparent no-data areas (from tools/mask_no_data.py), else the JPG; stale files are cleared first
shutil.rmtree(ROOT/"site/maps", ignore_errors=True)
(ROOT/"site/maps/web").mkdir(parents=True, exist_ok=True)
for o in ov:
    f = o.get("web_file") or o["file"]
    shutil.copy2(ROOT/"maps"/f, ROOT/"site/maps"/f)
for f in ("leaflet.js","leaflet.css"):
    shutil.copy2(ROOT/"vendor/leaflet-1.9.4"/f, ROOT/"site"/f)
(ROOT/"site/index.html").write_text(html)
print("site/index.html", len(html))
