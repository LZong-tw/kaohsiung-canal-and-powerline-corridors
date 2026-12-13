# 工作紀錄 Work log

每輪開頭引使用者原話（第三輪起才有逐字紀錄；第一、二輪的原話沒有留下）。
Each round opens with the user's own words (verbatim only from round 3 on; round 1–2 wording was not kept).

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

## 第三輪 Round 3（2026-12-11）

使用者原話 User's words：
> 「找一個 Fable 去把 issue 調查完，剩的或新發現再記進 github issues 裡」
> 「另外，你幸福川都一路畫到愛河去了，那就把幸福川的天然河道一路畫回愛河」
> 「然後這個先不用做，拿掉，不然你的範圍又要漫延了」（頁面留言，指「三多路以南的送電線段」）
> 「正中間那條垂直黑線是要幹嘛的？」「不是應該有那種既沒接縫又不會有損失的拼法嗎？」
> 「既然地標只是點到你的那個圖例就不能夠用線吧」

- 舊河線一路描到愛河：`tools/make_overlays.py` 西界從 120.286 延到 120.278，重跑校正與所有描線腳本；新增 `tools/tracing/trace_stream_lower_reach_to_love_river.py`，分四段（1945 藍線、1945 寬河道、1945 缺圖磚處改用 1955、1945 河口段），1942 年圖互證。舊河口約在 120.2870、22.6315 匯入愛河，與 1989 年運河入愛河處相距約 100 m。
  Traced the old channel all the way to the Love River: moved the west edge to 120.278, re-registered and retraced; new four-section lower-reach trace checked against 1942. The old mouth is about 100 m from the 1989 canal mouth.
- 重新校正後 1945 年整體偏移從 105 m 變成 109 m（深色門檻隨範圍改變，樣點從 240 降到 174）；圖面實際只動 2–4 m，但東支、南支描線跳 23–48 m，記為 #7。
  After re-registration the 1945 global offset became 109 m; the map moved only 2–4 m but the east and south branch traces moved 23–48 m (issue #7).
- 逐條調查原 ISSUES.md 十項（另一個代理，Fable），新證據與仍缺的資料寫進 GitHub issues #1–#10；新發現開 #11。送電線直線擬合（`trace_powerline_straight_fit.py`）收進 repo，尚未接進 GeoJSON。
  Investigated the ten open questions; findings and gaps are in issues #1–#10, new ones in #11. The power-line straight fit is in the repo but not yet in the GeoJSON.
- 修正 METHODS.md 的範圍、校正數值、快取與正射說明；移除一張沒有腳本的正射套疊圖。
  Fixed extent, registration figures and cache/orthophoto notes in METHODS.md; removed an orthophoto figure that had no script.
- 依使用者要求拿掉 GeoJSON 與地圖頁上的「三多路以南的送電線段」（`powerline_1989_south`），避免範圍擴張；相關判讀保留在 issue #3。
  Removed the "transmission line south of Sanduo Rd" feature at the user's request to keep the scope tight; the reading stays in issue #3.
- 地圖頁：舊圖的無資料區（1945 年左右圖幅接縫的純黑帶約 33 m、缺圖磚的純白塊、圖外的純灰塊）以 `tools/mask_no_data.py` 設成透明，另存 `maps/web/*.webp` 給網頁用，原 JPG 不動，透明處不補任何內容。圖例符號改成和地圖上的畫法一致，地標用點、不用線。
  Map page: no-data areas of the old maps (the ~33 m black strip at the 1945 sheet join, missing-tile white, flat grey outside the sheet) are made transparent by `tools/mask_no_data.py` into `maps/web/*.webp`; JPGs are untouched and nothing is painted in. Legend symbols now match the map; landmarks are shown as points, not lines.

## 第四輪 Round 4（2026-12-11）

使用者原話 User's words：
> 「都更到最新了沒，確定設計原則有追隨臨港線嗎」（之後在選項中選「全部照臨港線改」）
> 「這個高壓電線的轉變時間點、起因，還有幸福川這兩個河道的演變，是不是都還沒有找到確切的答案？」
> 「這最大了，你不覺得超壓迫是嗎」（指地圖左上角的大標題與巨大年份）

- 比對臨港線專案的設計原則，照它改：頁面只放地圖（年份、透明度、圖例、連結），研究說明搬到 Claude 文件「幸福川上游與高壓線綠帶：研究過程與方法」，`METHODS.md` 是同步副本。
  Followed the harbour project's design rules: the page holds only the map; research notes moved to a Claude document, with `METHODS.md` as its synced copy.
- 底圖從整張 imageOverlay 改成 WebP 圖磚（`tools/make_base_tiles.py`），每張圖磚多蓋 1 px、取消 plus-lighter 疊色，深色模式底圖反相。只碰到範圍邊界的圖磚 Leaflet 也會去抓，範圍往內縮一點點避免 404。
  Base maps are now WebP tiles with 1 px overlap and no plus-lighter blending; dark mode inverts the tiles. Tile bounds are shrunk slightly so Leaflet does not request edge tiles that do not exist.
- 點選改成游標附近查詢（pickAt）：游標 8 px、觸控 18 px 內的線與點全部列出，滑過顯示名稱，點下去每條一段。
  Clicks became a nearby query listing every feature within 8 px (18 px on touch).
- 新增 `tools/checks/check_page.py`、`tools/checks/make_page_screenshots.py`、`FILES.md`。
  Added the page check, the screenshot script and `FILES.md`.
- 修正 GeoJSON 新河道備註：原寫「1960–62 年截彎取直後的運河線」，但民族路以東是 1966–1989 年間取直，改寫兩段年代並標出處。
  Fixed the canal note: it said the line followed the 1960–62 straightening, but the reach east of Minzu Rd was straightened in 1966–1989.
- 回答使用者：送電線撤線年與劃綠地原因、截彎取直確切年、加蓋年都還沒有文件證據（#1、#2、#4、#5），舊河線東支、南支描線不穩（#7）。
  Told the user that the power line's removal year and zoning reason, the exact straightening and covering years are still undocumented (#1, #2, #4, #5), and the 1945 branches are unstable (#7).
- 地圖左上角原本照臨港線放了 72 px 的大年份，在小視窗裡壓住地圖。改成一行小標題卡片（名稱＋年份），年份按鈕本身已標示目前年份。
  The 72 px year in the map corner crowded the map in small windows; it is now a compact one-line title card.

## 第五輪 Round 5（2026-12-13）

使用者原話 User's words：
> 「加上各線性公園的命名歷史」

- 查兩條綠帶的命名史，寫進研究文件與 `METHODS.md`「線性公園命名史」一節，每句標證據等級。
  Researched the naming history of both belts and added a "Naming history of the linear parks" section to the research doc and `METHODS.md`, each sentence tagged by evidence level.
- 有文件的只有一次：二號運河明渠段 2010 年 9 月網路票選、11 月 2 日揭名「幸福川」。加蓋段與直線綠帶都沒有找到正式名稱或命名年；附近的五福公園（公 40）、俗稱彩虹公園、三雅新公園各對應哪一段未核實，開 #12。
  Only one naming is documented: the open reach of Canal No. 2 was named Xingfu River by an online vote in September 2010 and unveiled on 2 November. Neither the covered reach nor the straight belt has an official name or naming year; which stretches Wufu Park (Park 40), the so-called Rainbow Park and Sanya New Park cover is unverified (#12).
- GeoJSON 兩條綠帶加 `naming`、`naming_en` 欄位；地圖彈出框最後加可展開的「命名史」，展開後重新排版並自動平移。截圖多一張 `點選附近查詢_直線綠帶命名史展開_2024.png`。
  Added `naming` / `naming_en` to the two belts in the GeoJSON and an expandable "Naming history" at the end of their popups, which re-lays out and pans when opened. One more screenshot.
