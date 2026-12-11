# 方法 Methods

## 舊圖來源與裁切 Map sources and cropping

`tools/make_overlays.py` 從臨港線專案（kaohsiung-harbour-rail-map）的 `pipeline/h/` 圖磚快取拼出範圍 120.300–120.350°E、22.612–22.642°N 的舊圖。圖磚原出自中研院「臺灣百年歷史地圖」WMTS，Web Mercator。

`tools/make_overlays.py` stitches the area 120.300–120.350°E, 22.612–22.642°N from the tile cache in the harbour railway project's `pipeline/h/`. The tiles come from Academia Sinica's "Taiwan Historical Maps" WMTS, in Web Mercator.

| 年 Year | 圖層 Layer | 縮放 Zoom | 對位 Alignment |
|---|---|---|---|
| 1942 | JM25K_1942 日治二萬五千分一地形圖<br>Japanese-era 1:25,000 | 16 | 以凱旋路軍需倉庫鐵道、屏東線對量，偏東約 33 m、偏南約 33 m，已校正<br>Against the depot railway and Pingtung Line: about 33 m E and 33 m S; corrected |
| 1945 | AMCityPlan_1945 美軍 L991 市街圖<br>US Army L991 city plan | 16 | 左圖幅偏西約 58 m、偏北約 41 m，已校正；120.3235°E 以東的右圖幅另有拼接誤差，未校正<br>Left sheet about 58 m W and 41 m N, corrected; the right sheet east of 120.3235°E has an extra join error, not corrected |
| 1955 | TM25K_1955 美軍 AMS<br>US Army AMS | 15 | 未校正，約 20–30 m<br>Not corrected, about 20–30 m |
| 1966 | TM25K_1966 美軍 AMS<br>US Army AMS | 15 | 未校正，約 20–30 m<br>Not corrected, about 20–30 m |
| 1989 | TM25K_1989 經建版第一版<br>Economic Construction, 1st ed. | 16 | 偏東約 12 m，未校正<br>About 12 m E, not corrected |

可用但未採用：JM20K_1904 在本區大多空白；TM25K_1993、2001 未快取；JM25K_1921 圖層位置偏約 830 m 且內容是 1940 年代版本。
Available but not used: JM20K_1904 is mostly blank here; TM25K_1993 and 2001 are not cached; the JM25K_1921 layer is offset about 830 m and actually shows 1940s content.

## 描線 Tracing

自動抽取藍色像素失敗（1989 年運河顏色太淡，1945 年雜訊太多），改為在加了經緯度格線的裁切圖上人工判讀節點。座標寫在 `tools/build_geojson.py`，1945 年座標記原圖值，產生時再套位移。描完後把線疊回舊圖檢查（`figures/描線與1989經建版套疊檢查.jpg`、`figures/描線與1945美軍市街圖套疊檢查.jpg`）。

Automatic blue-pixel extraction failed (the 1989 canal is too pale; the 1945 map too noisy), so vertices were read by hand on crops with a lat/lon grid. Coordinates live in `tools/build_geojson.py`; 1945 values are stored as read and shifted at build time. The traced lines were overlaid back on the maps as a check (the two `figures/描線與…套疊檢查.jpg` files).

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
