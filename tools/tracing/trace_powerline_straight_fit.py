"""送電線重描：在各年校正後舊圖上，於參考軸兩側找出最符合「細直線符號」的直線（分北段、格狀街區段、三多路以南段）。
Retrace the power line: on each registered map, find the straight line that best matches the thin line symbol
near a reference axis, separately for the northern reach, the gridded district and the reach south of Sanduo Rd.
方法 Method: 沿參考軸把圖拉直（1 m/像素），算每個像素的「暗線程度」，在 橫向位移 t0 ∈ [-90, 60] m、斜率 k ∈ [-0.03, 0.03]
 的直線族中找暗度總和最大的一條；同時輸出第二高峰與峰值對比，讓人判斷可信度。結果一定要看檢查圖。
輸出 Output: data/intermediate/powerline_straight_fit_by_year.json
            figures/送電線判讀/送電線重描_各年直線擬合_疊在沿線展開圖上.jpg"""
import sys, json, pathlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter, uniform_filter
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from geo import Frame
OV = {o["year"]: o for o in json.loads((ROOT / "maps/overlays.json").read_text())}
P0, P1 = (120.31560, 22.64150), (120.32680, 22.61300)
KX, KY = 102700.0, 110800.0
AX = np.array([(P1[0] - P0[0]) * KX, (P1[1] - P0[1]) * KY]); LEN = float(np.hypot(*AX)); U = AX / LEN
NV = np.array([U[1], -U[0]]); NV = NV if NV[0] > 0 else -NV          # 指向東 points east
HALF = 220
def s_of_lat(lat): return (lat - P0[1]) * KY / U[1]
def ll(s, t): return (round(P0[0] + (s * U[0] + t * NV[0]) / KX, 6), round(P0[1] + (s * U[1] + t * NV[1]) / KY, 6))
def strip(year):
    o = OV[year]; im = np.asarray(Image.open(ROOT / "maps" / o["file"]).convert("RGB")).astype(float)
    F = Frame(o["bounds"], (im.shape[1], im.shape[0]))
    S, T = np.meshgrid(np.arange(0, LEN, 1.0), np.arange(-HALF, HALF, 1.0), indexing="ij")
    lon = P0[0] + (S * U[0] + T * NV[0]) / KX; lat = P0[1] + (S * U[1] + T * NV[1]) / KY
    px = np.vectorize(lambda a, b: F.px(a, b))(lon, lat)
    return np.stack([map_coordinates(im[:, :, c], [px[1], px[0]], order=1, mode="constant", cval=255) for c in range(3)], -1)
def darkline(rgb, year):
    """暗線程度：比周圍 15 m 平均更暗的量。1989 年圖的送電線是灰線，紅色道路要排除。"""
    g = rgb.min(axis=2) if year != 1989 else rgb.mean(axis=2)
    d = np.clip(uniform_filter(g, 31) - gaussian_filter(g, 1.0), 0, None)
    if year == 1989:
        sat = rgb.max(axis=2) - rgb.min(axis=2); d = d * (sat < 45)      # 只留低彩度（灰、黑）only greys
    return d
def fit(d, s0, s1, tmin=-90, tmax=60):
    s = np.arange(int(s0), int(s1)); best = []
    for k in np.arange(-0.03, 0.0301, 0.002):
        for t0 in np.arange(tmin, tmax + 1, 1.0):
            t = t0 + k * (s - s[0]) + HALF
            ti = np.round(t).astype(int); ok = (ti >= 1) & (ti < d.shape[1] - 1)
            v = (d[s[ok], ti[ok]] + 0.5 * d[s[ok], ti[ok] - 1] + 0.5 * d[s[ok], ti[ok] + 1])
            best.append((float(np.mean(v)), float((v > 4).mean()), float(t0), float(k)))
    best.sort(reverse=True); top = best[0]
    second = next(b for b in best if abs(b[2] + b[3] * (s1 - s0) / 2 - top[2] - top[3] * (s1 - s0) / 2) > 12)
    return top, second
# 各年分段（緯度範圍）。格狀街區段在 1942、1945、1955 與街道線混在一起，另列。
SEG = {"north_of_grid": (22.6382, 22.6308), "grid_district": (22.6295, 22.6212), "south_of_sanduo": (22.6198, 22.6145)}
def main():
    out = {"reference_axis": [list(P0), list(P1)], "note": "t 為距參考軸的橫向距離（公尺，向東為正）；score 為沿線平均暗線程度，coverage 為沿線有暗線的比例，contrast 為最佳與次佳（相距 12 m 以上）之比。 / t = offset from the axis in metres (east positive); score = mean dark-line strength along the line; coverage = share of the line with dark symbol; contrast = best / second best (12 m or more apart).", "years": {}}
    tiles = []
    for y in [1942, 1945, 1955, 1966, 1989]:
        rgb = strip(y); d = darkline(rgb, y); im = Image.fromarray(rgb.astype(np.uint8)); dr = ImageDraw.Draw(im); out["years"][str(y)] = {}
        for name, (la0, la1) in SEG.items():
            s0, s1 = s_of_lat(la0), s_of_lat(la1); top, sec = fit(d, s0, s1)
            ta, tb = top[2], top[2] + top[3] * (s1 - s0)
            rec = {"lat_range": [la0, la1], "t_start_m": round(ta, 1), "t_end_m": round(tb, 1), "score": round(top[0], 2), "coverage": round(top[1], 2),
                   "contrast": round(top[0] / max(sec[0], 1e-6), 2), "second_best_t_mid_m": round(sec[2] + sec[3] * (s1 - s0) / 2, 1), "coordinates": [ll(s0, ta), ll(s1, tb)]}
            out["years"][str(y)][name] = rec
            col = (0, 90, 255) if rec["contrast"] >= 1.25 and rec["coverage"] >= 0.35 else (255, 140, 0)
            for off in (-9, 9): dr.line([(ta + HALF + off, s0), (tb + HALF + off, s1)], fill=col, width=1)   # 畫在兩側 9 m，不蓋住符號 drawn 9 m either side
            dr.text((4, s0 + 2), "%s t=%.0f..%.0f c=%.2f cov=%.2f" % (name, ta, tb, rec["contrast"], rec["coverage"]), fill=col)
        dr.text((HALF - 14, 2), str(y), fill=(200, 0, 0)); tiles.append(im)
    (ROOT / "data/intermediate/powerline_straight_fit_by_year.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    W = sum(t.width for t in tiles) + 6 * (len(tiles) - 1); H = tiles[0].height
    c = Image.new("RGB", (W, H), "white"); x = 0
    for t in tiles: c.paste(t, (x, 0)); x += t.width + 6
    c = c.resize((W * 2 // 3, H * 2 // 3), Image.LANCZOS)
    f = ROOT / "figures/送電線判讀/送電線重描_各年直線擬合_疊在沿線展開圖上.jpg"; c.save(f, quality=88); print(f, c.size)
    for y, v in out["years"].items():
        for n, r in v.items(): print(y, n, r["t_start_m"], r["t_end_m"], "score", r["score"], "cov", r["coverage"], "contrast", r["contrast"], "2nd", r["second_best_t_mid_m"])
if __name__ == "__main__": main()
