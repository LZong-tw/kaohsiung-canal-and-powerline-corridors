# 給接手的 Claude

- 所有檔名、metadata、commit message 用看得懂的中文或英文詞，不要用代號。
- 證據分三級：文件直接記載、圖面直接判讀、推論。寫結論時每一句都要能對到其中一級，推論要明說。
- 描線座標只改 `tools/build_geojson.py`，再跑 `tools/build_site.py`；不要手改 `data/` 或 `site/`，CI 會比對。
- 1945 年座標存原圖值，校正量在 `maps/overlays.json`。
- 雲端環境擋 gis.sinica.edu.tw、wmts.nlsc.gov.tw、overpass-api.de、zh.wikipedia.org、web.archive.org、urban-web.kcg.gov.tw、cdnjs.cloudflare.com。舊圖只能用臨港線 repo `pipeline/h/` 的快取；`pipeline/hist.py` 抓不到的圖磚會寫成 0 byte 檔，跑完要刪，並確認臨港線 repo 的 git status 乾淨。
- Parallel Search 的搜尋摘要可以讀到被擋網站（含市府 PDF、維基）的內文。
- 錯誤紀錄：第一輪曾推論幸福川上游接鳳山圳，後查水利局報告，曹公圳西段接的是大港圳、寶珠溝。圳系歸屬要找文件，不能只看舊圖溝渠連續。
