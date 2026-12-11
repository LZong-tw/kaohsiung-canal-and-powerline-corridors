"""產生 data/corridors.geojson。
座標是在 tools/make_overlays.py 輸出的舊圖上，以經緯度格線人工判讀描出。
1945 年座標先記原圖判讀值，再套用 maps/overlays.json 的位移校正。"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
ov = {o["year"]: o for o in json.loads((ROOT/"maps/overlays.json").read_text())}

def fix(pts, year):
    s = ov[year]["shift_deg"]
    return [[round(x + s["lon"], 5), round(y + s["lat"], 5)] for x, y in pts]

canal_1989 = [(120.31407,22.63651),(120.31670,22.63455),(120.31807,22.63347),(120.31904,22.63270),(120.32002,22.63214),(120.32099,22.63167),(120.32177,22.63131),(120.32249,22.63099),(120.32306,22.63005),(120.32374,22.62888),(120.32442,22.62834),(120.32520,22.62771),(120.32608,22.62726),(120.32696,22.62699),(120.32774,22.62663),(120.32852,22.62627),(120.32920,22.62591),(120.32969,22.62555),(120.33022,22.62478),(120.33061,22.62433),(120.33090,22.62370),(120.33119,22.62312)]
s45_main = [(120.31504,22.63522),(120.31574,22.63487),(120.31568,22.63413),(120.31643,22.63358),(120.31708,22.63358),(120.31740,22.63324),(120.31788,22.63309),(120.31826,22.63264),(120.31853,22.63210),(120.31901,22.63185),(120.31944,22.63220),(120.31987,22.63195),(120.32014,22.63200)]
s45_east = [(120.32014,22.63200),(120.32051,22.63185),(120.32115,22.63205),(120.32158,22.63223),(120.32212,22.63220),(120.32255,22.63185),(120.32298,22.63200),(120.32335,22.63205),(120.32350,22.63196),(120.32493,22.63185),(120.32589,22.63196),(120.32708,22.63229),(120.32804,22.63218),(120.32888,22.63174),(120.32971,22.63141),(120.33067,22.63097),(120.33162,22.63042),(120.33234,22.63031),(120.33330,22.62970),(120.33450,22.62970)]
s45_south = [(120.32014,22.63200),(120.32051,22.63155),(120.32099,22.63116),(120.32148,22.63081),(120.32201,22.63037),(120.32255,22.62987),(120.32292,22.62933),(120.32319,22.62878),(120.32332,22.62839),(120.32529,22.62827),(120.32607,22.62811),(120.32708,22.62767),(120.32744,22.62728),(120.32828,22.62706),(120.32864,22.62646),(120.32912,22.62657),(120.32995,22.62547),(120.33043,22.62470),(120.33115,22.62393),(120.33156,22.62349),(120.33174,22.62294),(120.33222,22.62206),(120.33306,22.62151),(120.33450,22.62140)]
pl_1989 = [(120.31719,22.63743),(120.31787,22.63527),(120.31846,22.63392),(120.31895,22.63248),(120.31934,22.63176),(120.31973,22.63086),(120.32002,22.62986),(120.32041,22.62903),(120.32047,22.62891),(120.32089,22.62752),(120.32122,22.62623),(120.32154,22.62504),(120.32186,22.62425),(120.32213,22.62356)]
pl_1989_s = [(120.32739,22.62100),(120.3285,22.62039),(120.33158,22.61879)]
rail_e1 = [(120.3227,22.6276),(120.3222,22.6288),(120.3212,22.6314),(120.3196,22.6355),(120.3173,22.6386)]
rail_pt = [(120.3142,22.6388),(120.3177,22.6386),(120.3264,22.6371)]

def line(id_, name, kind, period, evidence, source, acc, note, pts):
    return {"type":"Feature","properties":{"id":id_,"name":name,"kind":kind,"period":period,"evidence":evidence,"source_map":source,"accuracy_m":acc,"note":note},"geometry":{"type":"LineString","coordinates":[list(p) for p in pts]}}
def point(id_, name, kind, period, evidence, source, acc, note, p):
    return {"type":"Feature","properties":{"id":id_,"name":name,"kind":kind,"period":period,"evidence":evidence,"source_map":source,"accuracy_m":acc,"note":note},"geometry":{"type":"Point","coordinates":list(p)}}

F = [
 line("canal_1989","二號運河（幸福川）明渠，民族路至三多路","canal","1989","圖面直接判讀","1989 經建版 1:25000",30,"1960–62 年截彎取直後的運河線；民族路以東今為加蓋暗渠與綠帶（河南路、河北路之間）",canal_1989),
 point("canal_end_1989","1989 年明渠上游端（三多路北側）","canal_end","1989","圖面直接判讀","1989 經建版 1:25000",30,"1989 年圖上藍色明渠在此止住，與市府工程簡介「自三多路……全長 5.3 公里」一致；再往上游是雨水下水道，集水區延伸到鳳山區局部",canal_1989[-1]),
 line("stream_1945_main","三塊厝溪（天然河道）本流段","stream","1945","圖面直接判讀，已校正位移","1945 美軍 AMS L991 市街圖",50,"截彎取直前的曲流河道",fix(s45_main,1945)),
 line("stream_1945_east","三塊厝溪東支，往五塊厝、鳳山方向的灌溉溝","stream","1945","圖面直接判讀，已校正位移；120.3235°E 以東圖幅拼接誤差未校正","1945 美軍 AMS L991 市街圖",80,"往東接鳳山方向的灌溉溝，沒有單一源頭；溝渠屬於哪一條圳系未查證",fix(s45_east,1945)),
 line("stream_1945_south","三塊厝溪南支，約為後來運河的路線","stream","1945","圖面直接判讀，已校正位移；120.3235°E 以東圖幅拼接誤差未校正","1945 美軍 AMS L991 市街圖",80,"越過今三多路位置繼續往東南，同樣散入灌溉溝網",fix(s45_south,1945)),
 line("powerline_1989","高壓輸電線路廊（今綠帶直線）","powerline","1942–1989","各版地圖皆以送電線符號繪出；用途屬地圖符號判讀，地權與撤線年代未查證","1989 經建版 1:25000；1942、1945、1955、1966 各版對照",30,"1942 年圖上屬匯向高雄變電所的送電線網；線下土地不能建築，推定因此在都市計畫劃為綠地",pl_1989),
 line("powerline_1989_south","三多路以南的送電線段（往鐵路局高雄機廠）","powerline","1989","圖面直接判讀；與北段是否相連未確認","1989 經建版 1:25000",40,"",pl_1989_s),
 line("context_rail_e1","臨港線凱旋路段（今輕軌）","context_rail","1900–2024","引用自臨港線專案","kaohsiung-harbour-rail-map data/kaohsiung-harbour-rail-1900-2024_lines.geojson 的 e1",20,"作為對位參考",rail_e1),
 line("context_rail_pt","屏東線（地下化前）","context_rail","1900–2018","引用自臨港線專案","kaohsiung-harbour-rail-map data/kaohsiung-harbour-rail-1900-2024_lines.geojson 的 pt",20,"作為對位參考",rail_pt),
 point("lm_canal_minzu","二號運河與民族路交會","landmark","現況","由 1989 年運河線推得","1989 經建版",40,"民族路以東轉入暗渠",canal_1989[0]),
 point("lm_wenhua","高雄文化中心（約略位置）","landmark","現況","目測估計","現代地圖目測",100,"未經量測，只供方位參考",(120.3172,22.6268)),
 point("lm_sanxin","三信家商（約略位置，舊稱林德官一帶）","landmark","現況","目測估計","現代地圖目測",100,"未經量測，只供方位參考",(120.3297,22.6220)),
]

# 英文欄位（中英並列）。key 為 id，值為 (name_en, evidence_en, source_map_en, note_en)
EN = {
 "canal_1989": ("Canal No. 2 (Xingfu River), open channel from Minzu Rd to Sanduo Rd", "Read directly from the map", "1989 Economic Construction topographic map, 1:25,000",
   "Canal alignment after the 1960–62 straightening; east of Minzu Rd it is now a covered culvert under the green belt between Henan Rd and Hebei Rd"),
 "canal_end_1989": ("Upstream end of the open channel in 1989 (north side of Sanduo Rd)", "Read directly from the map", "1989 Economic Construction topographic map, 1:25,000",
   "The blue open channel stops here on the 1989 map, matching the city's project brief ('from Sanduo Rd ... 5.3 km in total'); further upstream is storm sewer, with a catchment reaching part of Fengshan District"),
 "stream_1945_main": ("Sankuaicuo Creek (natural channel), main reach", "Read directly from the map, offset corrected", "1945 US Army AMS L991 city plan",
   "Meandering channel before straightening"),
 "stream_1945_east": ("Sankuaicuo Creek, east branch toward Wukuaicuo and Fengshan (irrigation ditch)", "Read directly from the map, offset corrected; sheet-join error east of 120.3235°E not corrected", "1945 US Army AMS L991 city plan",
   "Continues east into irrigation ditches toward Fengshan, with no single source; which irrigation system the ditches belong to is not verified"),
 "stream_1945_south": ("Sankuaicuo Creek, south branch, roughly the later canal route", "Read directly from the map, offset corrected; sheet-join error east of 120.3235°E not corrected", "1945 US Army AMS L991 city plan",
   "Crosses the later Sanduo Rd position and continues southeast, likewise dissolving into the ditch network"),
 "powerline_1989": ("High-voltage transmission line corridor (today's straight green belt)", "Drawn with the transmission-line symbol on every edition; land ownership and removal date not verified", "1989 Economic Construction map; compared with 1942, 1945, 1955, 1966 editions",
   "On the 1942 map it belongs to a network of lines converging on the Kaohsiung substation; land under the line could not be built on, which is inferred to be why it was zoned as green space"),
 "powerline_1989_south": ("Transmission line south of Sanduo Rd (toward the TRA Kaohsiung locomotive works)", "Read directly from the map; whether it connects to the northern segment is not confirmed", "1989 Economic Construction topographic map, 1:25,000", ""),
 "context_rail_e1": ("Harbour line along Kaixuan Rd (now light rail)", "Taken from the harbour railway project", "kaohsiung-harbour-rail-map data/kaohsiung-harbour-rail-1900-2024_lines.geojson, line e1", "Used as an alignment reference"),
 "context_rail_pt": ("Pingtung Line (before undergrounding)", "Taken from the harbour railway project", "kaohsiung-harbour-rail-map data/kaohsiung-harbour-rail-1900-2024_lines.geojson, line pt", "Used as an alignment reference"),
 "lm_canal_minzu": ("Canal No. 2 at Minzu Rd", "Derived from the 1989 canal line", "1989 Economic Construction map", "The canal becomes a covered culvert east of here"),
 "lm_wenhua": ("Kaohsiung Cultural Center (approximate)", "Estimated by eye", "Estimated from a modern map", "Not surveyed; orientation only"),
 "lm_sanxin": ("San-Shin Commercial & Home Economics Vocational School (approximate; former Lindeguan area)", "Estimated by eye", "Estimated from a modern map", "Not surveyed; orientation only"),
}
for f in F:
    n, e, sm, nt = EN[f["properties"]["id"]]
    f["properties"].update({"name_en": n, "evidence_en": e, "source_map_en": sm, "note_en": nt})
fc = {"type":"FeatureCollection","name":"kaohsiung-canal-and-powerline-corridors","features":F}
out = ROOT/"data/corridors.geojson"
out.write_text(json.dumps(fc, ensure_ascii=False, indent=1))
print(out, len(F))
