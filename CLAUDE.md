# 給接手的 Claude / Notes for the next Claude

- 所有檔名、metadata、commit message 用看得懂的中文或英文詞，不要用代號。
  Use meaningful Chinese or English words in file names, metadata and commit messages, never codes.
- 文件、地圖頁、GeoJSON 欄位都中英並列：中文在前、英文緊接在後。改一邊就要同步改另一邊。GeoJSON 英文欄位在 `tools/build_geojson.py` 的 `EN`，舊圖英文標題在 `tools/make_overlays.py` 的 `EN`。
  Docs, the map page and GeoJSON fields are bilingual, Chinese first with English right after. Change both together. English GeoJSON fields are in `EN` in `tools/build_geojson.py`; English map titles are in `EN` in `tools/make_overlays.py`.
- 證據分三級：文件直接記載、圖面直接判讀、推論。寫結論時每一句都要能對到其中一級，推論要明說。
  Three evidence levels: documented, read from map, inferred. Every claim must map to one; say so when it is inferred.
- 描線座標只改 `tools/build_geojson.py`，再跑 `tools/build_site.py`；不要手改 `data/` 或 `site/`，CI 會比對。
  Edit traced coordinates only in `tools/build_geojson.py`, then run `tools/build_site.py`; never hand-edit `data/` or `site/` (CI checks).
- 1945 年座標存原圖值，校正量在 `maps/overlays.json`。
  1945 coordinates are stored as read; the offset is in `maps/overlays.json`.
- 雲端環境擋 gis.sinica.edu.tw、wmts.nlsc.gov.tw、overpass-api.de、zh.wikipedia.org、web.archive.org、urban-web.kcg.gov.tw、cdnjs.cloudflare.com。舊圖只能用臨港線 repo `pipeline/h/` 的快取；`pipeline/hist.py` 抓不到的圖磚會寫成 0 byte 檔，跑完要刪，並確認臨港線 repo 的 git status 乾淨。
  The cloud environment blocks the hosts above. Old maps come only from the harbour repo's `pipeline/h/` cache; `pipeline/hist.py` writes 0-byte files for tiles it cannot fetch, so delete them and confirm the harbour repo's git status is clean.
- Parallel Search 的搜尋摘要可以讀到被擋網站（含市府 PDF、維基）的內文。
  Parallel Search excerpts can show text from blocked sites, including city PDFs and Wikipedia.
- 錯誤紀錄：第一輪曾推論幸福川上游接鳳山圳，後查水利局報告，曹公圳西段接的是大港圳、寶珠溝。圳系歸屬要找文件，不能只看舊圖溝渠連續。
  Mistake log: round 1 inferred the upper Xingfu River joined the Fengshan Canal; the Water Resources Bureau report shows the western Caogong Canal feeds the Dagang Canal and Baozhu Ditch. Assign ditches to irrigation systems from documents, not from visual continuity on old maps.
