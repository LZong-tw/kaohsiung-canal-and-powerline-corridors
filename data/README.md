# data/

`corridors.geojson`：由 `tools/build_geojson.py` 產生，請改產生器而不要直接改這個檔。

## 屬性

| 欄位 | 意義 |
|---|---|
| id | 穩定識別碼 |
| name | 中文名稱 |
| kind | canal（運河）、canal_end（明渠端點）、stream（天然河道）、powerline（送電線）、context_rail（對位參考鐵道）、landmark（地標） |
| period | 這條線所代表的年代 |
| evidence | 證據等級：「圖面直接判讀」或附註推論、未查證之處 |
| source_map | 描線所根據的舊圖 |
| accuracy_m | 估計位置誤差（公尺） |
| note | 補充 |

座標為 WGS84 經緯度。1945 年的線已套用 `maps/overlays.json` 的位移校正；其他年份未校正，誤差見 accuracy_m。
