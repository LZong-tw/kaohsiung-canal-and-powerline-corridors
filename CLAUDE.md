# 給接手的 Claude / Notes for the next Claude

- 所有檔名、metadata、commit message 用看得懂的中文或英文詞，不要用代號。
  Use meaningful Chinese or English words in file names, metadata and commit messages, never codes.
- 文件、地圖頁、GeoJSON 欄位都中英並列：中文在前、英文緊接在後。改一邊就要同步改另一邊。GeoJSON 英文欄位在 `tools/build_geojson.py` 的 `EN`，舊圖英文標題在 `tools/make_overlays.py` 的 `EN`。
  Docs, the map page and GeoJSON fields are bilingual, Chinese first with English right after. Change both together. English GeoJSON fields are in `EN` in `tools/build_geojson.py`; English map titles are in `EN` in `tools/make_overlays.py`.
- 證據分三級：文件直接記載、圖面直接判讀、推論。寫結論時每一句都要能對到其中一級，推論要明說。
  Three evidence levels: documented, read from map, inferred. Every claim must map to one; say so when it is inferred.
- 流程：`tools/make_overlays.py`（原圖→`maps/raw/`）→ `tools/register_maps.py`（鐵道校正→`maps/`）→ `tools/mask_no_data.py`（無資料區透明→`maps/web/`）→ `tools/make_base_tiles.py`（圖磚→`site/t/`）→ `tools/tracing/*.py`（描線→`data/intermediate/`）→ `tools/build_geojson.py` → `tools/build_site.py` → `tools/checks/make_check_figures.py`。不要手改 `data/corridors.geojson` 或 `site/`，CI 會比對。
  Pipeline: make_overlays → register_maps → mask_no_data → make_base_tiles → tracing → build_geojson → build_site → checks. Never hand-edit `data/corridors.geojson` or `site/` (CI checks).
- 所有描線都在校正後的圖（`maps/`）上做，座標即現代座標；不要在 `maps/raw/` 上讀座標。
  Trace only on registered maps in `maps/`, whose coordinates are modern; never read coordinates off `maps/raw/`.
- 中間檔、比對圖、檢查圖都要進 repo，檔名要看得懂（例：`figures/描線檢查/新河道與舊河線_疊1966美軍地形圖.jpg`）。
  Intermediate files and comparison/check images all go into the repo with meaningful names.
- 先驗線只決定走廊，線形要由地圖符號決定（最小成本路徑），並出套疊檢查圖逐段目視。
  A prior only sets the corridor; the line must follow the map symbol (least-cost path), with overlay checks inspected section by section.
- 雲端環境擋 gis.sinica.edu.tw、wmts.nlsc.gov.tw、overpass-api.de、zh.wikipedia.org、web.archive.org、urban-web.kcg.gov.tw、cdnjs.cloudflare.com。舊圖只能用臨港線 repo `pipeline/h/` 的快取；`pipeline/hist.py` 抓不到的圖磚會寫成 0 byte 檔，跑完要刪，並確認臨港線 repo 的 git status 乾淨。
  The cloud environment blocks the hosts above. Old maps come only from the harbour repo's `pipeline/h/` cache; `pipeline/hist.py` writes 0-byte files for tiles it cannot fetch, so delete them and confirm the harbour repo's git status is clean.
- Parallel Search 的搜尋摘要可以讀到被擋網站（含市府 PDF、維基）的內文。
  Parallel Search excerpts can show text from blocked sites, including city PDFs and Wikipedia.
- 錯誤紀錄：第一輪 1945 年圖只憑目測平移 58 m，實際偏約 105 m，舊河線整條偏 47 m。校正一定要用多點控制並出檢查圖。
  Mistake log: round 1 shifted the 1945 map 58 m by eye while it was about 105 m off. Always register with many control points and check figures.
- 錯誤紀錄：第一輪曾推論幸福川上游接鳳山圳，後查水利局報告，曹公圳西段接的是大港圳、寶珠溝。圳系歸屬要找文件，不能只看舊圖溝渠連續。
  Mistake log: round 1 inferred the upper Xingfu River joined the Fengshan Canal; the Water Resources Bureau report shows the western Caogong Canal feeds the Dagang Canal and Baozhu Ditch. Assign ditches to irrigation systems from documents, not from visual continuity on old maps.
- 錯誤紀錄：第二輪底圖西界停在 120.286，剛好切掉舊河口；改範圍後要重跑 make_overlays、register_maps 與所有 tracing 腳本，並比對新舊描線差異。1945 年東支、南支描線只有約一成五落在藍色遮罩上，底圖只動 2–4 m，描線就會跳 30–50 m，那兩條不穩。
  Mistake log: round 2 set the west edge at 120.286, which cut off the old mouth. After changing the extent, rerun make_overlays, register_maps and every tracing script, and compare old and new traces. The 1945 east and south branches have only about 15% of their length on the blue mask; a 2–4 m map shift moved them 30–50 m, so they are unstable.
- 臨港線 repo 的 `pipeline/n/PHOTO2` 有 2024 國土測繪中心正射快取，但只涵蓋本區最北端（約 22.6343 以北）。圖檢查前先 ls 快取，不要先說被擋。
  The harbour repo's `pipeline/n/PHOTO2` holds 2024 NLSC orthophoto tiles, covering only the far north of this area (above about 22.6343). List the caches before calling something blocked.
- 每張進 repo 的圖都要有產生它的腳本；臨時行內程式畫的圖不收。
  Every figure in the repo must have a script that makes it; figures from throwaway inline code are not kept.

## 頁面與文件 Page and documents（第四輪起，照臨港線專案 / from round 4, following the harbour project）

- **頁面只放地圖**：網頁只留年份、透明度、圖例、研究文件與 repo 連結。研究說明放在 Claude 文件「幸福川上游與高壓線綠帶：研究過程與方法」（<https://claude.ai/artifact/DAvPpoXinq9VsbFRksGBKh>），`METHODS.md` 是同步副本，兩邊一起改。
  The page holds only the map. Research notes live in the Claude document above, with `METHODS.md` as its synced copy; change both together.
- **底圖用圖磚**：`tools/make_base_tiles.py` 切 WebP 圖磚到 `site/t/<年份>/`，提交進 repo（CI 沒有 Pillow）。沒變的圖磚不重寫：比對要拿「壓縮後的新圖磚」去比，否則壓縮誤差每次都會讓幾十張圖磚變動。頁面 CSS 保留 `width:257px` 一像素重疊與 `mix-blend-mode:normal`；圖磚 `bounds` 要往內縮一點（`AREA.pad(-0.0005)`），`make_base_tiles.py` 的 `PAD` 用同一個值，範圍內每張都寫（全透明的也寫），兩邊對齊才不會有 404。
  Base maps are WebP tiles, committed. Compare against the compressed new tile so codec noise is not a change. Keep the 1 px overlap CSS; shrink tile bounds slightly to avoid 404s on edge tiles.
- **點選用附近查詢**：`pickAt` 列出游標 8 px（觸控 18 px）內的所有線與點，不要改回逐條 `bindPopup`。圖層設 `interactive:false`，由地圖的 mousemove／click 統一處理。檢查入口 `window.__corridorCheck`。
  Clicks use the nearby query; do not go back to per-feature popups.
- **改完頁面**：跑 `python3 tools/checks/check_page.py`，並跑 `tools/checks/make_page_screenshots.py` 看桌機、深色、手機截圖。
  After page changes run the page check and look at the screenshots.
- **未解問題開 GitHub issue**，解決時 commit 寫 `Fixes #N`；`ISSUES.md` 只做索引。每輪回報的「沒做」要與開著的 issue 一致。
  Open questions are GitHub issues, closed with `Fixes #N` in the commit; `ISSUES.md` is the index.
- **WORKLOG 每輪開頭引使用者原話**；各檔用途寫在 `FILES.md`，新增檔案要一起補。
  Quote the user at the start of each round in WORKLOG; keep `FILES.md` up to date.

## 教訓 Lessons（依輪次 by round）

- 第一輪：1945 年圖目測平移 58 m，實際約 105 m。校正一定用多點控制並出檢查圖。
  Round 1: shifted the 1945 map 58 m by eye; it was about 105 m off.
- 第一輪：憑舊圖溝渠連續推論幸福川上游接鳳山圳，文件顯示不是。圳系歸屬要找文件。
  Round 1: inferred an irrigation link from visual continuity; documents contradicted it.
- 第三輪：底圖西界切掉舊河口；改範圍後要重跑整條流程並比對新舊描線。
  Round 3: the west edge cut off the old mouth; rerun everything after changing the extent.
- 第三輪：GeoJSON 備註寫了沒查證的路名（七賢路等），被拿掉改用座標。沒查證的地名不要寫。
  Round 3: unverified street names went into notes; use coordinates instead.
- 第三輪：使用者要的是「這一個範圍」，三多路以南的送電線段超出範圍被要求拿掉。延伸範圍前先問。
  Round 3: the user asked to remove the power line south of Sanduo Rd to keep the scope tight; ask before extending scope.
- 第四輪：使用者問「設計原則有沒有追隨臨港線」才發現頁面、圖磚、點選、FILES.md 都沒跟上。開新專案時先讀臨港線 repo 的 CLAUDE.md，逐條對照。
  Round 4: the page had drifted from the harbour project's rules until the user asked; check that CLAUDE.md item by item at the start.
- 第四輪：新河道備註寫「1960–62 年截彎取直後的運河線」，與第二輪自己判讀的「民族路以東 1966–1989 才取直」矛盾，到截圖才發現。新發現要回頭掃一遍所有備註與文件。
  Round 4: a canal note contradicted the round-2 finding about the 1966–1989 straightening; after a new finding, sweep every note and document.
- 第四輪：照抄臨港線的大年份標題（72 px），使用者說「超壓迫」。臨港線用大年份是因為它有年份滑桿、年份是主角；這裡年份只是底圖選項。照抄原則時要確認原因是否適用。
  Round 4: copying the harbour project's huge year label crowded the map; check whether a rule's reason applies before copying it.
- 第五輪：「彩虹公園」「三雅新公園」「河南河北公園」只見於新聞、自行車站名或無出處的維基列表。俗稱、站名不能當都市計畫名稱寫，也不能憑名字所在路口就指定是綠帶的哪一段。
  Round 5: some park names appear only in news, bike-station names or unsourced Wikipedia lists. Do not present them as plan names, and do not assign them to a stretch of the belt from the street corner alone.
