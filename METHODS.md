# 方法 Methods

## 舊圖來源與裁切 Map sources and cropping

`tools/make_overlays.py` 從臨港線專案（kaohsiung-harbour-rail-map）的 `pipeline/h/` 圖磚快取拼出範圍 120.278–120.346°E、22.614–22.644°N 的舊圖（第三輪把西界從 120.286 延到 120.278，好把舊河口與愛河畫進來）。圖磚原出自中研院「臺灣百年歷史地圖」WMTS，Web Mercator。

`tools/make_overlays.py` stitches the area 120.278–120.346°E, 22.614–22.644°N (round 3 moved the west edge from 120.286 to 120.278 to take in the old mouth and the Love River) from the tile cache in the harbour railway project's `pipeline/h/`. The tiles come from Academia Sinica's "Taiwan Historical Maps" WMTS, in Web Mercator.

| 年 Year | 圖層 Layer | 縮放 Zoom | 原圖偏移（鐵道量得）Raw offset measured on railways | 校正後局部殘差 Local residual RMS |
|---|---|---|---|---|
| 1942 | JM25K_1942 日治二萬五千分一地形圖<br>Japanese-era 1:25,000 | 16 | 偏東 21 m、偏南 29 m<br>21 m E, 29 m S | 12 m |
| 1945 | AMCityPlan_1945 美軍 L991 市街圖<br>US Army L991 city plan | 16 | 偏西 109 m、偏北 43 m<br>109 m W, 43 m N | 11 m |
| 1955 | TM25K_1955 美軍 AMS<br>US Army AMS | 15 | 偏西 2 m、偏南 7 m<br>2 m W, 7 m S | 11 m |
| 1966 | TM25K_1966 美軍 AMS<br>US Army AMS | 15 | 偏東 14 m<br>14 m E | 6 m |
| 1989 | TM25K_1989 經建版第一版<br>Economic Construction, 1st ed. | 16 | 偏東 2 m、偏北 10 m<br>2 m E, 10 m N | 8 m |
| 2024 | OpenStreetMap（臨港線專案快取的 z15 圖磚）<br>OpenStreetMap (z15 tiles cached by the harbour project) | 15 | 現代座標，不需校正<br>Modern coordinates | — |

實際數值以 `maps/overlays.json` 的 `registration` 為準。殘差是單一鐵道樣點的離散程度（雙線鐵道、圖上影線都會造成數公尺誤差），位移場本身由數百個樣點平均，誤差比殘差小得多。
The figures in `maps/overlays.json` (`registration`) are authoritative. The residual is the scatter of single railway samples (double-track symbols and hatching add a few metres); the field itself averages hundreds of samples and is far tighter.

可用但未採用：JM20K_1904 在本區大多空白；TM25K_1993、2001、TM10K_1970/1974、TM5K_1962、Corona_1969 有快取但不涵蓋本區；AM50K_1944、TM25K_1950（只涵蓋約 120.3167 以東）、JM50K_1924 只做過定性檢視；JM25K_1921 圖層位置偏約 830 m 且內容是 1940 年代版本。
Available but not used: JM20K_1904 is mostly blank here; TM25K_1993, 2001, TM10K_1970/1974, TM5K_1962 and Corona_1969 are cached but do not cover this area; AM50K_1944, TM25K_1950 (only east of about 120.3167) and JM50K_1924 were only viewed qualitatively; the JM25K_1921 layer is offset about 830 m and actually shows 1940s content.

## 舊圖校正 Registration（第二輪 Round 2）

第一輪只用單一平移目測校正，1945 年圖只移了 58 m，實際偏約 105 m，舊河線因此整條偏東約 47 m。第二輪改成和臨港線專案相同的原則：以已和 OSM、正射影像對過的鐵道線為控制。

Round 1 used a single by-eye shift; the 1945 map was moved only 58 m while it was actually about 105 m off, so the old channel was about 47 m out. Round 2 follows the harbour project: railways already aligned to OSM and orthophotos serve as control.

1. `tools/make_overlays.py` 拼出未校正原圖到 `maps/raw/`，並拼出 OSM 現代底圖。
   Stitch raw maps into `maps/raw/` and the OSM modern base.
2. `tools/register_by_railways.py`：沿縱貫線、屏東線、凱旋路臨港線、第一臨港線每 30 m 取樣，在先驗偏移 ±25 m 內找沿線連續最暗處（鐵道符號），得到法線方向偏移。
   Sample every 30 m along the railways and find the darkest continuous feature within ±25 m of a prior offset, giving the offset along the normal.
3. `tools/register_maps.py`：先解全圖平移並剔除離群點，再以高斯權重（σ = 700 m）解局部平移，得到位移場，重新取樣輸出到 `maps/`。遠離鐵道處向全圖平移收斂。
   Fit a global translation with outlier rejection, then a Gaussian-weighted local translation (σ = 700 m) as a displacement field, and resample into `maps/`. Far from railways the field falls back to the global value.
4. 檢查圖：`figures/舊圖校正檢查/`，每年三處（北端分岔、南段凱旋路線、西段縱貫線）把鐵道線疊在校正後的圖上。
   Check figures in `figures/舊圖校正檢查/`: railways drawn over each registered map at three places.

## 描線 Tracing（第二輪 Round 2）

先驗線只決定走廊，線形由河道符號決定：在走廊內以「越像河道成本越低」的影像算最小成本路徑（`skimage.graph.route_through_array`），再等距重取樣、高斯平滑、Douglas–Peucker 簡化（容許 1 m）。
The prior only sets a corridor; the line follows the channel symbol: a least-cost path through an image where channel-like pixels are cheap, then even resampling, Gaussian smoothing and Douglas–Peucker simplification (1 m).

- **新河道 New channel**（`tools/tracing/trace_canal_1989.py`）：校正後 1989 年圖，淡藍河道線（部分與灰色虛線重疊），走廊 15 m，從愛河匯流口到三多路。疊到 OSM 上落在河南路、河北路之間（`figures/描線檢查/新河道與舊河線_疊現代OSM.jpg`）。
  Registered 1989 map, pale-blue channel line (partly under grey dashes), 15 m corridor, Love River to Sanduo Rd. On OSM it falls between Henan and Hebei Rds.
- **舊河線 Old channel**（`tools/tracing/trace_stream_1945.py`）：校正後 1945 年圖的藍色河線，走廊 30 m。南支在左右圖幅接縫處錯開，兩側分開描，中間以「不確定」虛線示意。1942 年圖同位置的河道與描線吻合（`figures/描線檢查/舊河線_五塊厝一帶_疊1942日治地形圖互證.jpg`）。
  Blue channel lines on the registered 1945 map, 30 m corridor. The south branch is offset across the sheet join, so each side is traced separately and linked by an "uncertain" dashed line. The 1942 map's channel matches the trace.
- **舊河線下游段 Lower reach to the Love River**（`tools/tracing/trace_stream_lower_reach_to_love_river.py`，第三輪 round 3）：本流段西端往西一路到愛河匯流口，分四段：1945 藍線接寬河道、1945 寬河道、1945 缺圖磚處改用 1955 淡藍水域、1945 河口段。1942 年圖雙線河道與整條線吻合（`figures/描線檢查/舊河線下游段_寬河道至愛河匯流口_疊1942日治地形圖互證.jpg`）。本流段西端接寬河道那一小段，1945 藍線很細，遮罩只抓到約一成，線位靠先驗與目視核對（約 15 m 一段是直線捷徑）。
  From the main reach's west end to the Love River confluence in four sections: 1945 thin blue line into the wide channel, the 1945 wide channel, the stretch hidden by missing 1945 tiles traced on the 1955 pale-blue water, and the 1945 mouth reach. The 1942 double-line channel matches the whole line. On the first short link the 1945 blue line is so thin that the mask catches only about a tenth of it, so the position relies on the prior and visual checks (one stretch of about 15 m is a straight shortcut).
- **送電線 Power line**：仍是第一輪讀值套用 1989 年全圖校正量。第三輪有一份各年直線擬合（`tools/tracing/trace_powerline_straight_fit.py`、`data/intermediate/powerline_straight_fit_by_year.json`、`figures/送電線判讀/`），北段四個年份一致，但尚未接進 GeoJSON。
  Still the round-1 reading with the 1989 global offset. Round 3 adds a per-year straight-line fit; the northern reach agrees across four years, but it is not yet in the GeoJSON.

不能做到的部分：臨港線專案用的 OSM 向量資料（Overpass）與大部分 z19 正射影像在本環境被擋（臨港線 repo 的 `pipeline/n/PHOTO2` 只快取到本區最北端，約 22.6343 以北），現代底圖只有 z15 點陣圖（約 4.4 m/像素），所以新河道以 1989 年圖描線、OSM 只作核對。
Limits: the OSM vector data (Overpass) and most z19 orthophotos used by the harbour project are blocked here (the harbour repo's `pipeline/n/PHOTO2` cache only covers the far north of this area, above about 22.6343); the modern base is only z15 raster (about 4.4 m/pixel), so the new channel is traced on the 1989 map and OSM is used only as a check.

## 圖上看到的新事實 New observation from the maps

1966 年圖上，民族路以西已是筆直的運河，民族路以東仍是彎曲的天然河道（與 1945 年描線吻合）；到 1989 年東段才變成今天的運河線。所以「1960–62 年截彎取直」至少不涵蓋民族路以東，東段取直在 1966 至 1989 年之間（圖面直接判讀，見 `figures/描線檢查/新河道與舊河線_疊1966美軍地形圖.jpg`）。
On the 1966 map the canal is already straight west of Minzu Rd, while east of Minzu Rd the natural meandering channel is still drawn (matching the 1945 trace); only by 1989 does the eastern part follow today's canal line. So the "1960–62 straightening" does not cover the reach east of Minzu Rd, which was straightened between 1966 and 1989 (read from the map).

## 證據分級 Evidence levels

- **文件直接記載 Documented**：市府或其委託報告的文字。Text in city government documents or commissioned reports.
- **圖面直接判讀 Read from map**：在舊圖上看得到，依格線描出。Visible on the old map and traced against the grid.
- **推論 Inferred**：圖面與文獻組合推出，沒有直接文字。Combined from maps and documents without a direct written statement.

## 送電線的判讀依據 Why the straight line is read as a power line

- 1942 年：細線加點、叉記號，多條同型線匯向三民區的高雄變電所（約 120.293°E, 22.646°N），形成網狀。
  1942: thin lines with dot and cross marks; several lines of the same symbol converge on the Kaohsiung substation in Sanmin District (about 120.293°E, 22.646°N), forming a network.
- 1945 年：美軍 L991 市街圖組館藏描述載明圖上繪有 high-tension power lines。
  1945: the library description of the US Army L991 city plan series states that the sheets show high-tension power lines.
- 1955、1966 年細虛線，1989 年灰色點虛線，位置不變。
  1955 and 1966: thin dashed line; 1989: grey dash-dot line; same position throughout.
- 同一張圖上的鐵道用完整鐵道符號另行繪出，所以排除鐵道。
  Railways on the same sheets are drawn with the full railway symbol, which rules out a railway.
