# 高雄文化中心周邊兩條綠帶：幸福川上游與高壓線路廊
# Two Green Belts near the Kaohsiung Cultural Center: the Upper Xingfu River and a Power-line Corridor

高雄文化中心一帶有兩條帶狀綠地：一條沿河南路、河北路斜向東南，一條從建國一路南側往南南東直行到和平一路、江都街附近。這個專案用 1942 至 1989 年的舊地圖逐年描線，考證兩條綠帶原本是什麼。

Two strips of green space run through the area around the Kaohsiung Cultural Center. One runs diagonally southeast between Henan Rd and Hebei Rd; the other runs straight south-southeast from just south of Jianguo 1st Rd to near Heping 1st Rd and Jiangdu St. This project traces both on old maps from 1942 to 1989 to establish what they originally were.

| 綠帶 Green belt | 原本是什麼 What it was | 可信度 Confidence |
|---|---|---|
| 斜線（河南路、河北路之間）<br>Diagonal (between Henan Rd and Hebei Rd) | 二號運河（幸福川）民族路以東的上游段，今為加蓋暗渠<br>The reach of Canal No. 2 (Xingfu River) east of Minzu Rd, now a covered culvert | 高：市府文件直接記載，舊圖連續可見<br>High: stated in city documents and continuous on old maps |
| 直線（建國一路至和平一路）<br>Straight (Jianguo 1st Rd to Heping 1st Rd) | 架空高壓輸電線的線下路廊<br>The strip under an overhead high-voltage transmission line | 送電線本身高（地圖符號判讀＋間接文獻）；「因線下禁建而劃綠地」是推論<br>The line itself: high (map symbols plus indirect sources). "Zoned green because nothing could be built under it": inferred |

## 河的終點 Where the river ends

- 下游端：河東路口接愛河。
  Downstream: it joins the Love River at Hedong Rd.
- 官方起點：三多路。市府工程簡介稱幸福川「自三多路流經民族路、中山路、中華路，一直到河東路與愛河相連接，全長共 5.3 公里」。1989 年經建版上明渠也止於三多路北側、三信高商東北（約 120.3312°E, 22.6231°N）。
  Official start: Sanduo Rd. The city's project brief says the river runs "from Sanduo Rd past Minzu, Zhongshan and Zhonghua Rds to Hedong Rd, where it joins the Love River, 5.3 km in total". On the 1989 map the open channel also stops just north of Sanduo Rd, northeast of San-Shin school (about 120.3312°E, 22.6231°N).
- 再往上游：雨水下水道。愛河水系規劃報告（2014）稱二號運河排水路約 6.39 km，集水區東西寬 7 km，含鳳山區局部。法規上二號運河整條列為雨水下水道幹線。
  Further upstream: storm sewer. A 2014 Love River drainage plan gives Canal No. 2 a drainage length of about 6.39 km and a catchment 7 km wide that includes part of Fengshan District. Legally the whole canal is classified as a storm-sewer trunk.
- 1960 年以前：天然的三塊厝溪在五塊厝、林德官一帶分兩支，往東接灌溉溝，沒有單一泉源。
  Before about 1960: the natural Sankuaicuo Creek split into two branches around Wukuaicuo and Lindeguan and ran east into irrigation ditches, with no single source.

細節與證據見 [METHODS.md](METHODS.md)、[SOURCES.md](SOURCES.md)，未解問題見 [ISSUES.md](ISSUES.md)。
Details and evidence are in [METHODS.md](METHODS.md) and [SOURCES.md](SOURCES.md); open questions are in [ISSUES.md](ISSUES.md).

## 檔案 Files

- `data/corridors.geojson`：描線成果（WGS84），每條線附年代、證據等級、來源圖、誤差，中英欄位並列。任何 GIS 軟體（QGIS、geojson.io）都能開啟編輯。說明見 [data/README.md](data/README.md)。
  Traced lines (WGS84) with period, evidence level, source map and error, in Chinese and English fields. Opens in any GIS tool (QGIS, geojson.io). See [data/README.md](data/README.md).
- `maps/`：以鐵道校正後的舊圖（1942、1945、1955、1966、1989）、OSM 現代底圖，校正參數與殘差在 `overlays.json`；`maps/raw/` 是未校正原圖。
  Railway-registered old maps (1942, 1945, 1955, 1966, 1989), the OSM modern base, and registration parameters and residuals in `overlays.json`; `maps/raw/` holds the unregistered originals.
- `site/`：互動地圖（Leaflet，底圖是 repo 內的 WebP 圖磚 `site/t/`，不依賴外部服務）。研究說明在 [METHODS.md](METHODS.md)，頁面只放地圖。
  Interactive map (Leaflet; base maps are WebP tiles in `site/t/`, no external services). Research notes are in [METHODS.md](METHODS.md); the page holds only the map.
- [FILES.md](FILES.md)：每個檔案的用途。What every file is for.
- `figures/`：`舊圖校正檢查/`（鐵道疊在校正後舊圖上）、`描線檢查/`（河道描線疊各年圖與 OSM）、`送電線判讀/`、`第一輪/`（第一輪的比對圖，留作紀錄，其中 1945 校正量是錯的）。
  `舊圖校正檢查/` registration checks, `描線檢查/` tracing checks, `送電線判讀/` power-line reading, `第一輪/` round-1 figures kept for the record (the 1945 offset there is wrong).
- `data/intermediate/`：先驗線、描線結果、鐵道控制線等中間檔。
  Priors, traced lines and railway control lines.
- `tools/`：`make_overlays.py`、`register_by_railways.py`、`register_maps.py`、`tracing/`、`build_geojson.py`、`build_site.py`、`checks/`。
  The pipeline scripts.

## 網站 Website

GitHub Pages：<https://lzong-tw.github.io/kaohsiung-canal-and-powerline-corridors/>。`.github/workflows/pages.yml` 在每次推送到 `main` 時重建並部署 `site/`。repo 的 Settings → Pages → Source 要設為「GitHub Actions」。
`.github/workflows/pages.yml` rebuilds and deploys `site/` on every push to `main`. Set Settings → Pages → Source to "GitHub Actions".

## 重建 Rebuild

```
python3 tools/make_overlays.py ../kaohsiung-harbour-rail-map        # 原圖與 OSM 底圖，需要臨港線 repo 的圖磚快取 / raw maps and OSM base from the harbour repo cache
python3 tools/register_maps.py ../kaohsiung-harbour-rail-map/data/kaohsiung-harbour-rail-1900-2024_lines.geojson  # 鐵道校正 / railway registration
python3 tools/mask_no_data.py  # 無資料區（接縫黑帶、缺圖磚）設透明 / make no-data areas transparent for the page
python3 tools/make_base_tiles.py             # → site/t/ 底圖圖磚 / base map tiles
python3 tools/tracing/trace_canal_1989.py    # 新河道 / new channel
python3 tools/tracing/trace_stream_1945.py   # 舊河線 / old channel
python3 tools/tracing/trace_stream_lower_reach_to_love_river.py  # 舊河線下游到愛河 / lower reach to the Love River
python3 tools/build_geojson.py               # → data/corridors.geojson
python3 tools/build_site.py                  # → site/
python3 tools/checks/make_check_figures.py   # → figures/ 檢查圖 / check figures
python3 tools/checks/check_page.py           # 頁面檢查（需要 playwright）/ page check (needs playwright)
python3 tools/checks/make_page_screenshots.py  # → figures/頁面截圖/
```

## 授權 Licences

- 現代底圖：© OpenStreetMap contributors（ODbL）。
  Modern base: © OpenStreetMap contributors (ODbL).
- 描線資料與程式：CC BY 4.0。
  Traced data and code: CC BY 4.0.
- 舊圖：取自中研院「臺灣百年歷史地圖」圖磚。日治地形圖與圖磚服務依中研院授權（CC BY-NC）；1989 經建版著作權屬內政部國土測繪中心；美軍 AMS 圖為美國政府著作。`maps/` 只供研究對照，再利用請依原授權。
  Old maps: from Academia Sinica's "Taiwan Historical Maps" tiles. Japanese-era maps and the tile service fall under Academia Sinica's licence (CC BY-NC); the 1989 edition is © National Land Surveying and Mapping Center; US Army AMS sheets are US government works. `maps/` is for research comparison only; follow the original licences for reuse.
- Leaflet 1.9.4（BSD-2-Clause），見 `vendor/leaflet-1.9.4/LEAFLET-LICENSE`。
  Leaflet 1.9.4 (BSD-2-Clause), see `vendor/leaflet-1.9.4/LEAFLET-LICENSE`.
- 對位用的凱旋路臨港線、屏東線座標取自 [kaohsiung-harbour-rail-map](https://github.com/LZong-tw/kaohsiung-harbour-rail-map)。
  The Kaixuan Rd harbour line and Pingtung Line used for alignment come from [kaohsiung-harbour-rail-map](https://github.com/LZong-tw/kaohsiung-harbour-rail-map).
