# 工作紀錄 Work log

## 2026-12-11 第一輪 Round 1

- 從使用者截圖判讀兩條紅線位置，比對 1942、1945、1955、1966、1989 舊圖。
  Located the two red lines from the user's screenshot and compared them on the 1942, 1945, 1955, 1966 and 1989 maps.
- 斜線確認為二號運河（幸福川）上游；直線判讀為送電線路廊。
  Confirmed the diagonal as the upper Canal No. 2 (Xingfu River); read the straight line as a power-line corridor.
- 描出 1989 運河、1945 天然溪三段、1989 送電線兩段，輸出 GeoJSON。
  Traced the 1989 canal, three 1945 creek reaches and two 1989 power-line segments; exported GeoJSON.
- 查河的終點：官方起點三多路（全長 5.3 km），上游為雨水下水道，集水區含鳳山區局部；整條二號運河法規上列為雨水下水道。
  River end: officially Sanduo Rd (5.3 km total); upstream is storm sewer with a catchment including part of Fengshan; the whole canal is legally a storm sewer.
- 修正先前推論：曹公圳西段接大港圳、寶珠溝，不是幸福川。
  Corrected an earlier inference: the western Caogong Canal feeds the Dagang Canal and Baozhu Ditch, not the Xingfu River.
- 建互動地圖頁與本 repo；之後改為中英並列（文件、地圖頁、GeoJSON 欄位）。
  Built the interactive map and this repo; then made docs, map page and GeoJSON fields bilingual (Chinese and English).

## 2026-12-11 第二輪 Round 2

- 文件、地圖頁、GeoJSON 欄位改為中英並列；修正年代按鈕在深色模式白字白底。
  Made docs, map page and GeoJSON fields bilingual; fixed white-on-white year buttons in dark mode.
- 範圍往西延伸到愛河匯流口；加入 OSM 現代底圖（臨港線專案快取的 z15 圖磚）。
  Extended the area west to the Love River confluence; added an OSM modern base.
- 各年舊圖改以鐵道位移場校正。發現第一輪 1945 年圖校正量少了約 47 m。
  Registered every old map with a railway displacement field; found the round-1 1945 correction was about 47 m short.
- 新河道在校正後 1989 年圖上沿河道符號重描，從愛河到三多路；舊河線在校正後 1945 年圖上重描，並以 1942 年圖互證。
  Retraced the new channel on the registered 1989 map (Love River to Sanduo Rd) and the old channel on the registered 1945 map, cross-checked on 1942.
- 新發現：1966 年民族路以東仍是天然河道，東段取直在 1966–1989 年間。
  New: in 1966 the reach east of Minzu Rd was still natural; it was straightened in 1966–1989.
- 中間檔放 `data/intermediate/`、未校正原圖放 `maps/raw/`、檢查圖依用途分資料夾放 `figures/`。
  Intermediate files in `data/intermediate/`, raw maps in `maps/raw/`, check figures by purpose under `figures/`.
