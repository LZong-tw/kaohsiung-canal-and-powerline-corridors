# 高雄文化中心周邊兩條綠帶：幸福川上游與高壓線路廊

高雄文化中心一帶有兩條帶狀綠地：一條沿河南路、河北路斜向東南，一條從建國一路南側往南南東直行到和平一路、江都街附近。這個專案用 1942 至 1989 年的舊地圖逐年描線，考證兩條綠帶原本是什麼。

| 綠帶 | 原本是什麼 | 可信度 |
|---|---|---|
| 斜線（河南路、河北路之間） | 二號運河（幸福川）民族路以東的上游段，今為加蓋暗渠 | 高：市府文件直接記載，舊圖連續可見 |
| 直線（建國一路至和平一路） | 架空高壓輸電線的線下路廊 | 送電線本身高（地圖符號判讀＋間接文獻）；「因線下禁建而劃綠地」是推論 |

## 河的終點

- 下游端：河東路口接愛河。
- 官方起點：三多路。市府工程簡介稱幸福川「自三多路流經民族路、中山路、中華路，一直到河東路與愛河相連接，全長共 5.3 公里」。1989 年經建版上明渠也止於三多路北側、三信高商東北（約 120.3312°E, 22.6231°N）。
- 再往上游：雨水下水道。愛河水系規劃報告（2014）稱二號運河排水路約 6.39 km，集水區東西寬 7 km，含鳳山區局部。
- 1960 年以前：天然的三塊厝溪在五塊厝、林德官一帶分兩支，往東接灌溉溝，沒有單一泉源。

細節與證據見 [METHODS.md](METHODS.md)、[SOURCES.md](SOURCES.md)，未解問題見 [ISSUES.md](ISSUES.md)。

## 檔案

- `data/corridors.geojson`：描線成果（WGS84），每條線附年代、證據等級、來源圖、誤差。任何 GIS 軟體（QGIS、geojson.io）都能開啟編輯。說明見 [data/README.md](data/README.md)。
- `maps/`：裁切好的舊圖（1942、1945、1955、1966、1989）與對位參數 `overlays.json`。
- `site/`：互動地圖（Leaflet，不依賴外部圖磚，可離線開啟 `site/index.html`）。
- `figures/`：考證用的比對圖與套疊檢查圖。
- `tools/`：產生上述檔案的程式。

## 重建

```
python3 tools/make_overlays.py   # 需要臨港線專案的圖磚快取，見 METHODS.md
python3 tools/build_geojson.py   # 描線座標 → data/corridors.geojson
python3 tools/build_site.py      # → site/
```

## 授權

- 描線資料與程式：CC BY 4.0。
- 舊圖：取自中研院「臺灣百年歷史地圖」圖磚。日治地形圖與圖磚服務依中研院授權（CC BY-NC）；1989 經建版著作權屬內政部國土測繪中心；美軍 AMS 圖為美國政府著作。`maps/` 只供研究對照，再利用請依原授權。
- Leaflet 1.9.4（BSD-2-Clause），見 `vendor/leaflet-1.9.4/LEAFLET-LICENSE`。
- 對位用的凱旋路臨港線、屏東線座標取自 [kaohsiung-harbour-rail-map](https://github.com/LZong-tw/kaohsiung-harbour-rail-map)。
