"""把 data/corridors.geojson 與 maps/overlays.json 內嵌進 site/index.html，並複製 Leaflet。
Embed the GeoJSON and overlay list into site/index.html and copy Leaflet.

底圖圖磚 site/t/ 由 tools/make_base_tiles.py 產生並提交進 repo（CI 沒有 Pillow），這裡不動它。
Base map tiles in site/t/ come from tools/make_base_tiles.py and are committed (CI has no Pillow); this script leaves them alone."""
import json, pathlib, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
tpl = (ROOT/"tools/site_template.html").read_text()
ov = json.loads((ROOT/"maps/overlays.json").read_text())
gj = json.loads((ROOT/"data/corridors.geojson").read_text())
html = tpl.replace("__OVERLAYS__", json.dumps(ov, ensure_ascii=False)).replace("__GEOJSON__", json.dumps(gj, ensure_ascii=False))
# 第三輪以前網頁用整張圖（site/maps/），改圖磚後清掉 / pages before round 4 used whole images in site/maps/; remove them
shutil.rmtree(ROOT/"site/maps", ignore_errors=True)
for f in ("leaflet.js","leaflet.css"):
    shutil.copy2(ROOT/"vendor/leaflet-1.9.4"/f, ROOT/"site"/f)
(ROOT/"site/index.html").write_text(html)
print("site/index.html", len(html))
