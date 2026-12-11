# 檔案說明 Files

逐一交代每個腳本、中間檔與圖的用途。研究過程與方法見 [METHODS.md](METHODS.md)，逐輪紀錄見 [WORKLOG.md](WORKLOG.md)。
What every script, intermediate file and figure is for. Methods are in [METHODS.md](METHODS.md); the round-by-round log is in [WORKLOG.md](WORKLOG.md).

## 座標框架 Coordinate frame

全部採 Web Mercator（Google 圖磚編號）。舊圖裁切範圍 120.278–120.346°E、22.614–22.644°N（`tools/make_overlays.py` 的 `W, E, S, N`），z16 為 3169 × 1515 像素，z15 為一半。像素列在 Mercator 下等距。
Everything is Web Mercator (Google tile numbering). Old maps cover 120.278–120.346°E, 22.614–22.644°N; 3169 × 1515 px at z16, half that at z15. Rows are evenly spaced in Mercator.

## 流程腳本 Pipeline (`tools/`)

依執行順序 In run order：

| 檔案 File | 用途 Purpose | 讀 Reads | 寫 Writes |
|---|---|---|---|
| `make_overlays.py` | 從臨港線 repo 的圖磚快取拼出各年舊圖原圖與 OSM 現代底圖 / Stitch raw old maps and the OSM base from the harbour repo's tile cache | `../kaohsiung-harbour-rail-map/pipeline/h/`、`site/t/15` | `maps/raw/*.jpg`、`maps/2024_OpenStreetMap.jpg`、`maps/overlays.json` |
| `register_by_railways.py` | 沿鐵道取樣、量各張舊圖的偏移（被 `register_maps.py` 呼叫）/ Measure offsets along railways (called by `register_maps.py`) | `maps/raw/`、臨港線 GeoJSON | — |
| `register_maps.py` | 解全圖平移與高斯加權局部位移場，重新取樣 / Solve global and local displacement, resample | `maps/raw/` | `maps/*.jpg`、`maps/overlays.json` 的 `registration` |
| `mask_no_data.py` | 接縫黑帶、缺圖磚白塊、圖外灰塊設透明 / Make no-data areas transparent | `maps/*.jpg` | `maps/web/*_無資料區透明.webp`、`overlays.json` 的 `web_file`、`no_data_share` |
| `make_base_tiles.py` | 切成 WebP 圖磚給網頁（z14 到原生層級；沒變的圖磚不重寫）/ Cut WebP tiles for the page; unchanged tiles are not rewritten | `maps/web/`、`maps/2024_OpenStreetMap.jpg` | `site/t/<年份>/{z}/{x}/{y}.webp`、`overlays.json` 的 `tiles` |
| `tracing/trace_canal_1989.py` | 新河道：1989 年圖淡藍河道線，15 m 走廊最小成本路徑 / New channel on the 1989 map | `maps/1989_TM25K_1989.jpg`、`data/intermediate/canal_prior_1989.json` | `data/intermediate/canal_1989_traced.json` |
| `tracing/trace_stream_1945.py` | 舊河線本流、東支、南支：1945 年圖藍線 / Old channel main reach and branches on the 1945 map | `maps/1945_AMCityPlan_1945.jpg` | `data/intermediate/stream_1945_traced.json` |
| `tracing/trace_stream_lower_reach_to_love_river.py` | 舊河線下游段到愛河，分四段（1945、缺圖磚處用 1955）/ Lower reach to the Love River in four sections | 1945、1955 校正後圖 | `data/intermediate/stream_lower_reach_to_love_river_traced.json` |
| `tracing/trace_powerline_straight_fit.py` | 送電線各年直線擬合（尚未接進 GeoJSON，見 #10）/ Per-year straight-line fit of the power line (not yet in the GeoJSON) | 各年校正後圖 | `data/intermediate/powerline_straight_fit_by_year.json` |
| `build_geojson.py` | 組合描線成果、中英欄位 / Assemble the traced features with bilingual fields | `data/intermediate/*.json` | `data/corridors.geojson` |
| `build_site.py` | 把 GeoJSON 與底圖清單嵌進頁面、複製 Leaflet（CI 會重跑比對）/ Embed data into the page; CI reruns and diffs it | `tools/site_template.html`、`maps/overlays.json`、`data/corridors.geojson` | `site/index.html`、`site/leaflet.*` |
| `site_template.html` | 頁面樣板：只放地圖、年份、透明度、圖例與連結；游標附近查詢 / Page template: map only, with nearby query | — | — |
| `geo.py`、`trace_tools.py` | 經緯度與像素互換；剖面找中線、最小成本路徑等描線工具 / Lon/lat ↔ pixel; tracing helpers | — | — |

## 檢查 Checks (`tools/checks/`)

| 檔案 File | 用途 Purpose | 寫 Writes |
|---|---|---|
| `make_check_figures.py` | 校正與描線檢查圖 / Registration and tracing check figures | `figures/舊圖校正檢查/`、`figures/描線檢查/` |
| `draw_lines_on_map.py` | 把描線疊到指定年份圖上裁圖（被上面呼叫，也可單獨用）/ Draw traced lines on one year's map | 任意 / any |
| `make_powerline_strip_figure.py` | 送電線沿線展開、各年並排 / Straightened strips along the power line | `figures/送電線判讀/` |
| `make_grid_crop.py` | 裁圖加經緯度格線，人工讀座標（第一輪用）/ Crop with a lon/lat grid for reading by eye (round 1) | 任意 / any |
| `check_page.py` | Chromium 檢查頁面：無錯誤、各年圖磚載得到、每條線與點查得到、圖例與圖層一致、點選出彈出框、手機版面 / Page check in Chromium | — |
| `make_page_screenshots.py` | 桌機、深色模式、手機、圖磚接縫、點選查詢截圖 / Page screenshots | `figures/頁面截圖/` |

## 資料 Data

| 檔案 File | 內容 Content |
|---|---|
| `data/corridors.geojson` | 描線成果，欄位見 [data/README.md](data/README.md)；由 `build_geojson.py` 產生，不要手改 / Traced features; generated, do not hand-edit |
| `data/intermediate/canal_prior_1989.json` | 新河道先驗線（第一輪人工讀值）/ Prior for the new channel (round-1 reading) |
| `data/intermediate/canal_1989_traced.json` | 新河道描線 / New channel trace |
| `data/intermediate/stream_1945_traced.json` | 舊河線本流與兩支，含落在藍色遮罩上的比例 / Old channel with share on the blue mask |
| `data/intermediate/stream_lower_reach_to_love_river_traced.json` | 下游四段描線與各段落在河道符號上的比例 / Lower reach, four sections with on-symbol share |
| `data/intermediate/powerline_straight_fit_by_year.json` | 送電線各年直線擬合 / Power-line fit by year |
| `data/intermediate/context_railways_from_harbour_project.json` | 從臨港線專案取的對位參考鐵道 / Reference railways from the harbour project |
| `maps/overlays.json` | 各年圖的來源、範圍、校正參數與殘差、網頁檔、圖磚設定 / Per-map source, bounds, registration, web file, tiles |
| `maps/raw/` | 未校正原圖；不要在這裡讀座標 / Unregistered originals; never read coordinates here |
| `maps/*.jpg` | 校正後舊圖與 OSM 底圖 / Registered maps and OSM base |
| `maps/web/` | 無資料區透明的 WebP，給切圖磚用 / WebP with transparent no-data, input to tiling |

## 圖 Figures (`figures/`)

| 資料夾 Folder | 內容 Content | 產生 Made by |
|---|---|---|
| `舊圖校正檢查/` | 鐵道疊在校正後各年圖上；`原圖_偏移試算` 是第一、二輪手動試偏移的對照 / Railways over registered maps; trial offsets | `make_check_figures.py` |
| `描線檢查/` | 新河道、舊河線疊各年圖與 OSM 的全圖與局部 / Traces over each map, overview and close-ups | `make_check_figures.py` |
| `送電線判讀/` | 送電線符號對照、沿線展開、直線擬合 / Power-line symbol comparisons, strips, fit | `make_check_figures.py`、`make_powerline_strip_figure.py` |
| `頁面截圖/` | 互動地圖截圖 / Map page screenshots | `make_page_screenshots.py` |
| `第一輪/` | 第一輪比對圖，留作紀錄（1945 校正量是錯的）/ Round-1 figures kept for the record (1945 offset wrong) | 第一輪腳本，已被取代 / superseded round-1 code |

## 網站 Site (`site/`)

`index.html` 由 `build_site.py` 產生；`t/` 是 `make_base_tiles.py` 切的圖磚，提交進 repo（CI 沒有 Pillow，不重切）。
`index.html` comes from `build_site.py`; `t/` holds tiles from `make_base_tiles.py`, committed because CI has no Pillow.
