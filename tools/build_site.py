"""把 data/corridors.geojson 與 maps/overlays.json 內嵌進 site/index.html，並複製舊圖到 site/maps/。"""
import json, pathlib, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
tpl = (ROOT/"tools/site_template.html").read_text()
ov = json.loads((ROOT/"maps/overlays.json").read_text())
gj = json.loads((ROOT/"data/corridors.geojson").read_text())
html = tpl.replace("__OVERLAYS__", json.dumps(ov, ensure_ascii=False)).replace("__GEOJSON__", json.dumps(gj, ensure_ascii=False))
(ROOT/"site/maps").mkdir(parents=True, exist_ok=True)
for o in ov:
    shutil.copy2(ROOT/"maps"/o["file"], ROOT/"site/maps"/o["file"])
for f in ("leaflet.js","leaflet.css"):
    shutil.copy2(ROOT/"vendor/leaflet-1.9.4"/f, ROOT/"site"/f)
(ROOT/"site/index.html").write_text(html)
print("site/index.html", len(html))
