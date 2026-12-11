# 給接手的 Claude / Notes for the next Claude

- 所有檔名、metadata、commit message 用看得懂的中文或英文詞，不要用代號。
  Use meaningful Chinese or English words in file names, metadata and commit messages, never codes.
- 文件、地圖頁、GeoJSON 欄位都中英並列：中文在前、英文緊接在後。改一邊就要同步改另一邊。GeoJSON 英文欄位在 `tools/build_geojson.py` 的 `EN`，舊圖英文標題在 `tools/make_overlays.py` 的 `EN`。
  Docs, the map page and GeoJSON fields are bilingual, Chinese first with English right after. Change both together. English GeoJSON fields are in `EN` in `tools/build_geojson.py`; English map titles are in `EN` in `tools/make_overlays.py`.
- 證據分三級：文件直接記載、圖面直接判讀、推論。寫結論時每一句都要能對到其中一級，推論要明說。
  Three evidence levels: documented, read from map, inferred. Every claim must map to one; say so when it is inferred.
- 流程：`tools/make_overlays.py`（原圖→`maps/raw/`）→ `tools/register_maps.py`（鐵道校正→`maps/`）→ `tools/tracing/*.py`（描線→`data/intermediate/`）→ `tools/build_geojson.py` → `tools/build_site.py` → `tools/checks/make_check_figures.py`。不要手改 `data/corridors.geojson` 或 `site/`，CI 會比對。
  Pipeline: make_overlays → register_maps → tracing → build_geojson → build_site → checks. Never hand-edit `data/corridors.geojson` or `site/` (CI checks).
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
