"""產生 data/corridors.geojson。
座標是在 tools/make_overlays.py 輸出的舊圖上，以經緯度格線人工判讀描出。
1945 年座標先記原圖判讀值，再套用 maps/overlays.json 的位移校正。"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
ov = {o["year"]: o for o in json.loads((ROOT/"maps/overlays.json").read_text())}


# 第二輪：河道改由 tools/tracing/ 在校正後的舊圖上沿河道符號描出（見 METHODS.md）
# Round 2: channels are traced on registered maps by tools/tracing/ (see METHODS.md)
canal_1989 = [tuple(c) for c in json.loads((ROOT/"data/intermediate/canal_1989_traced.json").read_text())["coordinates"]]
_s45 = json.loads((ROOT/"data/intermediate/stream_1945_traced.json").read_text())
s45_main, s45_east = [tuple(c) for c in _s45["main"]], [tuple(c) for c in _s45["east"]]
s45_south, s45_south_right, s45_south_gap = [tuple(c) for c in _s45["south"]], [tuple(c) for c in _s45["south_right"]], [tuple(c) for c in _s45["south_gap"]]
# 第三輪：本流段往西一路到愛河匯流口的下游段 / Round 3: the lower reach from the main reach west to the Love River
_low = json.loads((ROOT/"data/intermediate/stream_lower_reach_to_love_river_traced.json").read_text())["sections"]
s_low_1945 = [tuple(c) for c in _low["link_1945"]] + [tuple(c) for c in _low["channel_1945"]][1:]
s_low_hidden, s_low_mouth = [tuple(c) for c in _low["hidden_1955"]], [tuple(c) for c in _low["mouth_1945"]]
# 送電線仍是第一輪在未校正 1989 圖上讀的座標，套用 1989 全圖校正量（往東 3.5 m、往南 −9.4 m）
# Power lines are still round-1 readings from the raw 1989 map, shifted by the 1989 global offset
_g = ov[1989]["registration"]["global_offset_m"]
def _unshift(pts): return [(round(x - _g["east"] / 102700, 5), round(y + _g["south"] / 110800, 5)) for x, y in pts]
pl_1989 = _unshift([(120.31719,22.63743),(120.31787,22.63527),(120.31846,22.63392),(120.31895,22.63248),(120.31934,22.63176),(120.31973,22.63086),(120.32002,22.62986),(120.32041,22.62903),(120.32047,22.62891),(120.32089,22.62752),(120.32122,22.62623),(120.32154,22.62504),(120.32186,22.62425),(120.32213,22.62356)])
rail_e1 = [(120.3227,22.6276),(120.3222,22.6288),(120.3212,22.6314),(120.3196,22.6355),(120.3173,22.6386)]
rail_pt = [(120.3142,22.6388),(120.3177,22.6386),(120.3264,22.6371)]

def line(id_, name, kind, period, evidence, source, acc, note, pts):
    return {"type":"Feature","properties":{"id":id_,"name":name,"kind":kind,"period":period,"evidence":evidence,"source_map":source,"accuracy_m":acc,"note":note},"geometry":{"type":"LineString","coordinates":[list(p) for p in pts]}}
def point(id_, name, kind, period, evidence, source, acc, note, p):
    return {"type":"Feature","properties":{"id":id_,"name":name,"kind":kind,"period":period,"evidence":evidence,"source_map":source,"accuracy_m":acc,"note":note},"geometry":{"type":"Point","coordinates":list(p)}}

F = [
 line("canal_1989","二號運河（幸福川），愛河匯流口至三多路","canal","1989（暗渠段即今河道）","圖面直接判讀（校正後 1989 圖沿淡藍河道線描出）；今暗渠沿同一線為推論","1989 經建版 1:25000，以鐵道位移場校正",10,
   "民族路以西今為明渠，以東加蓋為暗渠，上方是河南路、河北路之間的綠帶；截彎取直後的運河線（民族路以西約 1960–62 年，轉述自維基百科；以東在 1966–1989 年間，依舊圖判讀）",canal_1989),
 point("canal_end_1989","1989 年明渠上游端（三多路北側）","canal_end","1989","圖面直接判讀","1989 經建版 1:25000",10,"與市府工程簡介「自三多路……全長 5.3 公里」一致；再往上游是雨水下水道，集水區含鳳山區局部",canal_1989[-1]),
 line("stream_1945_main","三塊厝溪（天然河道）本流段","stream","1945","圖面直接判讀（校正後 1945 圖沿藍色河線描出）；1942 圖同位置有河道可互證","1945 美軍 AMS L991 市街圖，以鐵道位移場校正",15,"截彎取直前的曲流河道",s45_main),
 line("stream_1945_east","三塊厝溪東支（關帝廟北側），往五塊厝、鳳山方向","stream","1945","圖面直接判讀；1942 圖同位置有河道可互證","1945 美軍 AMS L991 市街圖，以鐵道位移場校正",20,"往東接灌溉溝，沒有單一源頭；溝渠屬於哪一條圳系未查證",s45_east),
 line("stream_1945_south","三塊厝溪南支（圖幅接縫以西），約為後來運河的路線","stream","1945","圖面直接判讀","1945 美軍 AMS L991 市街圖（左圖幅），以鐵道位移場校正",15,"",s45_south),
 line("stream_1945_south_right","三塊厝溪南支（圖幅接縫以東），往五塊厝","stream","1945","圖面直接判讀；右圖幅與左圖幅在此對不上","1945 美軍 AMS L991 市街圖（右圖幅），以鐵道位移場校正",25,"止於溝尾鉤狀處，以東未見河線",s45_south_right),
 line("stream_1945_south_gap","南支跨圖幅接縫的連接（不確定）","stream_uncertain","1945","推論：接縫兩側河線錯開，以直線連接示意","1945 美軍 AMS L991 市街圖",60,"1942 年圖上南支在此連續，但描線無法在 1942 圖上穩定追蹤，故只示意",s45_south_gap),
 line("stream_lower_1945","三塊厝溪下游段（本流段西端至寬河道西端）","stream","1945","圖面直接判讀（校正後 1945 圖沿藍線與藍色填色河道描出）；1942、1955 圖同位置有河道可互證","1945 美軍 AMS L991 市街圖，以鐵道位移場校正",15,"大致即今民族路以西的運河明渠段；寬河道段兩岸平直等寬，可能已在日治時期整治（推論）；1989 年運河西段沿用這段河道",s_low_1945),
 line("stream_lower_hidden_1955","三塊厝溪下游段（1945 年圖缺圖磚處，依 1955 年圖）","stream","1955","圖面直接判讀（校正後 1955 圖沿淡藍水域中線描出）；1942 圖雙線河道與此一致","1955 美軍 AMS 1:25000 地形圖，以鐵道位移場校正",20,"1945 年圖這一段缺 4 張圖磚；河道約沿北緯 22.6362 往西，約在東經 120.2912 轉南，再往西南接 1945 年圖可見的河口段",s_low_hidden),
 line("stream_mouth_1945","三塊厝溪河口段（入愛河）","stream","1945","圖面直接判讀（校正後 1945 圖藍色填色河道）；1942、1955 圖同位置有河道可互證","1945 美軍 AMS L991 市街圖，以鐵道位移場校正",20,"往西南匯入愛河，匯流處 1945 年圖標 SPILLWAY；與 1989 年運河入愛河處相距約 100 m",s_low_mouth),
 line("powerline_1989","高壓輸電線路廊（今綠帶直線）","powerline","1942–1989","各版地圖皆以送電線符號繪出；用途屬地圖符號判讀，地權與撤線年代未查證","1989 經建版，套用全圖校正量；與 1942、1945、1955、1966 各版對照",20,
   "1942 年圖上屬匯向高雄變電所的送電線網；線下土地不能建築，推定因此在都市計畫劃為綠地；本輪未重描",pl_1989),
]
for _id, _ln in json.loads((ROOT/"data/intermediate/context_railways_from_harbour_project.json").read_text())["lines"].items():
    if _id in ("pt", "e1"):
        F.append(line("context_rail_" + _id, {"pt": "屏東線（地下化前）", "e1": "臨港線凱旋路段（今輕軌）"}[_id], "context_rail", "1900–2024", "引用自臨港線專案",
                      "kaohsiung-harbour-rail-map data/kaohsiung-harbour-rail-1900-2024_lines.geojson " + _id, 10, "對位參考，也是舊圖校正的控制線", [tuple(c) for c in _ln["coordinates"]]))
_minzu = min(canal_1989, key=lambda p: abs(p[0] - 120.3140))
F += [
 point("lm_canal_minzu","二號運河與民族路交會","landmark","現況","由 1989 年運河線推得","1989 經建版",15,"民族路以東轉入暗渠",_minzu),
 point("lm_wenhua","高雄文化中心（約略位置）","landmark","現況","目測估計","OSM 底圖目測",60,"只供方位參考",(120.3172,22.6262)),
 point("lm_sanxin","三信家商（約略位置，舊稱林德官一帶）","landmark","現況","目測估計","OSM 底圖目測",60,"只供方位參考",(120.3297,22.6220)),
]

# 英文欄位（中英並列）。key 為 id，值為 (name_en, evidence_en, source_map_en, note_en)
EN = {
 "canal_1989": ("Canal No. 2 (Xingfu River), from the Love River confluence to Sanduo Rd", "Read from the map (traced along the pale-blue channel on the registered 1989 map); that today's culvert follows the same line is inferred", "1989 Economic Construction map 1:25,000, registered by a railway displacement field",
   "Open west of Minzu Rd today and culverted east of it, under the green belt between Henan Rd and Hebei Rd; canal line after straightening (west of Minzu Rd about 1960–62, per Wikipedia; east of it between 1966 and 1989, read from old maps)"),
 "canal_end_1989": ("Upstream end of the open channel in 1989 (north side of Sanduo Rd)", "Read directly from the map", "1989 Economic Construction topographic map, 1:25,000",
   "The blue open channel stops here on the 1989 map, matching the city's project brief ('from Sanduo Rd ... 5.3 km in total'); further upstream is storm sewer, with a catchment reaching part of Fengshan District"),
 "stream_1945_main": ("Sankuaicuo Creek (natural channel), main reach", "Read from the map (traced along the blue line on the registered 1945 map); the 1942 map shows a channel in the same place", "1945 US Army AMS L991 city plan, registered by a railway displacement field",
   "Meandering channel before straightening"),
 "stream_1945_east": ("Sankuaicuo Creek, east branch (north of the Guandi temple) toward Wukuaicuo and Fengshan", "Read from the map; the 1942 map shows a channel in the same place", "1945 US Army AMS L991 city plan, registered by a railway displacement field",
   "Continues east into irrigation ditches toward Fengshan, with no single source; which irrigation system the ditches belong to is not verified"),
 "stream_1945_south": ("Sankuaicuo Creek, south branch west of the sheet join, roughly the later canal route", "Read directly from the map", "1945 US Army AMS L991 city plan (left sheet), registered by a railway displacement field", ""),
 "powerline_1989": ("High-voltage transmission line corridor (today's straight green belt)", "Drawn with the transmission-line symbol on every edition; land ownership and removal date not verified", "1989 Economic Construction map with its global registration offset; compared with 1942, 1945, 1955, 1966 editions",
   "On the 1942 map it belongs to a network of lines converging on the Kaohsiung substation; land under the line could not be built on, which is inferred to be why it was zoned as green space; not retraced this round"),
 "stream_1945_south_right": ("Sankuaicuo Creek, south branch east of the sheet join, toward Wukuaicuo", "Read directly from the map; the right sheet does not match the left sheet here", "1945 US Army AMS L991 city plan (right sheet), registered by a railway displacement field",
   "Ends at a hook-shaped ditch end; no channel drawn further east"),
  "stream_lower_1945": ("Sankuaicuo Creek, lower reach (main reach's west end to the west end of the wide channel)", "Read from the map (traced along the blue line and blue-filled channel on the registered 1945 map); the 1942 and 1955 maps show a channel in the same place", "1945 US Army AMS L991 city plan, registered by a railway displacement field",
   "Roughly today's open canal west of Minzu Rd; the wide stretch has straight, even banks and may already have been regulated in the Japanese era (inferred); the western part of the 1989 canal reuses this channel"),
 "stream_lower_hidden_1955": ("Sankuaicuo Creek, lower reach where the 1945 map is missing tiles (from the 1955 map)", "Read from the map (centre line of the pale-blue water on the registered 1955 map); the double-line channel on the 1942 map agrees", "1955 US Army AMS 1:25,000 topographic map, registered by a railway displacement field",
   "Four tiles of the 1945 map are missing here; the channel runs west along about 22.6362° N, turns south at about 120.2912° E, then south-west into the mouth reach visible on the 1945 map"),
 "stream_mouth_1945": ("Sankuaicuo Creek, mouth reach (into the Love River)", "Read from the map (blue-filled channel on the registered 1945 map); the 1942 and 1955 maps show a channel in the same place", "1945 US Army AMS L991 city plan, registered by a railway displacement field",
   "Joins the Love River to the south-west; the 1945 map labels the confluence SPILLWAY; about 100 m from where the 1989 canal enters the Love River"),
 "stream_1945_south_gap": ("South branch across the sheet join (uncertain)", "Inferred: the channel is offset across the join, so a straight link is shown", "1945 US Army AMS L991 city plan",
   "The south branch is continuous on the 1942 map, but could not be traced reliably there, so this is schematic"),
 "context_rail_e1": ("Harbour line along Kaixuan Rd (now light rail)", "Taken from the harbour railway project", "kaohsiung-harbour-rail-map data/kaohsiung-harbour-rail-1900-2024_lines.geojson, line e1", "Alignment reference and registration control line"),
 "context_rail_pt": ("Pingtung Line (before undergrounding)", "Taken from the harbour railway project", "kaohsiung-harbour-rail-map data/kaohsiung-harbour-rail-1900-2024_lines.geojson, line pt", "Alignment reference and registration control line"),
 "lm_canal_minzu": ("Canal No. 2 at Minzu Rd", "Derived from the 1989 canal line", "1989 Economic Construction map", "The canal becomes a covered culvert east of here"),
 "lm_wenhua": ("Kaohsiung Cultural Center (approximate)", "Estimated by eye", "Estimated by eye on the OSM base", "Orientation only"),
 "lm_sanxin": ("San-Shin Commercial & Home Economics Vocational School (approximate; former Lindeguan area)", "Estimated by eye", "Estimated by eye on the OSM base", "Orientation only"),
}
# 命名史（第五輪）：只放在兩條綠帶本身。中文在前、英文緊接在後；每句標證據等級。
# Naming history (round 5), only on the two belts. Chinese first, English after; each sentence tagged by evidence level.
NAMING = {
 "canal_1989": (
  "舊名：上游𩻸港、下游三塊厝港，另稱大港溪、𩻸港圳、大港圳、三塊厝溪（維基百科引日治都市計畫說明書，二手）。"
  "「二號運河」是日治都市計畫的運河編號，高雄川（愛河）為一號；1961 年都市計畫案名「變更三塊厝第二號運河寬度」（文件直接記載）。"
  "「幸福川」：工務局「二號運河再造計畫」（2008 年底動工）完工時，市府 2010 年 9 月辦網路票選，候選名含好運河、幸福川、二號運河、大港川、大港圳運河；2010-11-02 通水典禮由陳菊市長揭名，取「幸福川流不息」之意（新聞直接記載）。"
  "票選命名的對象是河東路至民族路 2.9 km 明渠；市府後來的工程簡介把「幸福川」用在三多路至河東路全長 5.3 km（文件直接記載）。"
  "民族路以東的加蓋段：都市計畫是「河道用地」，書面只稱「河北路及河南路所圍之綠帶」，中正路口一段稱「凱旋公園綠帶」，旁邊是公 23 南凱旋公園與北凱旋公園（文件直接記載）；沒有找到這條綠帶自己的正式公園名與命名年。維基百科苓雅區公園列表有「河南河北公園」，無出處、位置未核實。",
  "Old names: upper reach Deng-kang (𩻸港), lower reach Sankuaicuo-kang, also Dagang Creek, Deng-kang/Dagang ditch, Sankuaicuo Creek (Wikipedia citing the Japanese-era city plan; secondhand). "
  "'Canal No. 2' is the Japanese-era plan's canal number, the Takao River (Love River) being No. 1; a 1961 plan amendment is titled 'changing the width of Sankuaicuo Canal No. 2' (documented). "
  "'Xingfu River' (River of Happiness): when the Public Works Bureau's Canal No. 2 regeneration project (started late 2008) was finished, the city ran an online vote in September 2010 (candidates included Haoyun Canal, Xingfu River, Canal No. 2, Dagang River, Dagang Ditch Canal); Mayor Chen Chu unveiled the name at the opening on 2 Nov 2010, read as 'happiness flowing without end' (documented in news). "
  "The vote named the 2.9 km open reach from Hedong Rd to Minzu Rd; later city project briefs apply the name to the whole 5.3 km from Sanduo Rd to Hedong Rd (documented). "
  "Covered reach east of Minzu Rd: zoned 'river land'; plans only call it 'the green belt enclosed by Hebei Rd and Henan Rd', and near Zhongzheng Rd 'the Kaixuan Park green belt', next to Park 23 (South Kaixuan Park) and North Kaixuan Park (documented). No official park name or naming year for the belt itself was found. Wikipedia's Lingya park list has a 'Henan-Hebei Park' with no source and unverified location."),
 "powerline_1989": (
  "這條直線綠帶沒有找到一個整體的正式名稱；「高壓線綠帶」是本研究的描述用語，不是官方名。"
  "沿線附近有名字的公園：公 40「五福公園」1.4 公頃（2025 年都更計畫書，文件直接記載）；俗稱「彩虹公園」，房地產報導說它臨和平一路、河南路，近文化中心捷運站 4 號出口，並與五福公園並列（新聞直接記載，不是官方名）；「三雅新公園」只見於公共自行車站名「和平一路／河北一路西南側」（維基百科，二手）。"
  "這三個名字各對應綠帶哪一段、都市計畫編號（附近另有未命名的綠 37、綠 38），都還沒有核實（推論待查）；也沒有找到任何命名年份。",
  "No overall official name was found for this straight belt; 'power-line green belt' is this study's descriptive label, not an official name. "
  "Named parks along or near it: Park 40 'Wufu Park', 1.4 ha (2025 urban-renewal plan; documented); the popular name 'Rainbow Park' (Caihong Park), which property news places on Heping 1st Rd and Henan Rd near exit 4 of Cultural Center MRT station and lists beside Wufu Park (documented in news; not an official name); 'Sanya New Park', known only from a public-bike station name 'Heping 1st Rd / Hebei 1st Rd, south-west corner' (Wikipedia; secondhand). "
  "Which segment of the belt each name covers, and the plan numbers (unnamed Green 37 and Green 38 are also nearby), are not yet verified (inferred, to be checked); no naming year was found for any of them."),
}
for f in F:
    n, e, sm, nt = EN[f["properties"]["id"]]
    f["properties"].update({"name_en": n, "evidence_en": e, "source_map_en": sm, "note_en": nt})
    if f["properties"]["id"] in NAMING:
        f["properties"]["naming"], f["properties"]["naming_en"] = NAMING[f["properties"]["id"]]
fc = {"type":"FeatureCollection","name":"kaohsiung-canal-and-powerline-corridors","features":F}
out = ROOT/"data/corridors.geojson"
out.write_text(json.dumps(fc, ensure_ascii=False, indent=1))
print(out, len(F))
