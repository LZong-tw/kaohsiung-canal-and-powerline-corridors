"""以鐵道量各張舊圖相對現代座標的偏移，擬合仿射校正。
Measure each old map's offset from modern coordinates along railways and fit an affine correction.

參考線取自臨港線專案的 GeoJSON（與 OSM、正射影像對位誤差多在 10 m 內）。
沿每條鐵道每 30 m 取一個樣點，在法線方向 ±70 m 內找鐵道符號（深色像素）的中心，
得到「法線方向偏移」。每個樣點給一條線性方程 n·(A·p + t − p) = d，
所有樣點一起用最小平方法解仿射（6 參數）或平移（2 參數），反覆剔除離群點。

用法 Usage: python3 tools/register_by_railways.py <舊圖 jpg> <年份> <harbour geojson> [line ids...]
"""
import json, math, sys
import numpy as np
from PIL import Image

def merc_px(lon, lat, z):
    n = 256 * 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n

def measure(img_path, bbox, z, lines, step_m=30, half_m=70, dark=None, prior=(0.0, 0.0), window_m=None):
    W, E, S, N = bbox
    a = np.asarray(Image.open(img_path).convert("L"), dtype=float)
    h, w = a.shape
    if dark is None:
        dark = float(np.percentile(a, 4)) + 15  # 各圖深色門檻取最暗 4% 再寬 15
    X0, Y0 = merc_px(W, N, z)
    mpp = 156543.03392 * math.cos(math.radians((S + N) / 2)) / 2 ** z  # 每像素公尺
    out = []
    for lid, coords in lines.items():
        P = [np.array(merc_px(x, y, z)) - (X0, Y0) for x, y in coords]
        for p, q in zip(P, P[1:]):
            seg = q - p; L = np.hypot(*seg) * mpp
            if L < 1: continue
            u = seg / np.hypot(*seg); nrm = np.array([-u[1], u[0]])
            for k in range(int(L // step_m) + 1):
                c = p + u * (k * step_m / mpp)
                d0 = nrm[0] * prior[0] + nrm[1] * prior[1]  # 先驗偏移在法線方向的分量
                hw = window_m if window_m else half_m
                offs = d0 + np.arange(-hw, hw + 0.1, mpp * 0.5)
                prof = []
                for o in offs:
                    pts = [c + nrm * (o / mpp) + u * (s / mpp) for s in range(-15, 16, 3)]
                    v = [a[int(round(y)), int(round(x))] for x, y in pts if 0 <= x < w and 0 <= y < h]
                    prof.append(np.median(v) if len(v) == 11 else 255)
                prof = np.array(prof)
                i = int(np.argmin(prof))
                if prof[i] >= dark: continue
                d = offs[i]  # 沿線連續最暗處＝鐵道符號（文字、點狀符號不連續，不會勝出）
                out.append({"line": lid, "x": float(c[0]), "y": float(c[1]), "nx": float(nrm[0]), "ny": float(nrm[1]), "d_m": float(d)})
    return out, mpp

def fit(samples, mpp, model="affine", iters=6, k=2.5):
    S = samples[:]
    for _ in range(iters):
        rows, rhs = [], []
        for s in S:
            x, y, nx, ny = s["x"] * mpp, s["y"] * mpp, s["nx"], s["ny"]
            if model == "affine":
                rows.append([nx * x, nx * y, nx, ny * x, ny * y, ny])
            else:
                rows.append([nx, ny])
            rhs.append(s["d_m"])
        A = np.array(rows); b = np.array(rhs)
        sol, *_ = np.linalg.lstsq(A, b, rcond=None)
        r = b - A @ sol
        mad = np.median(np.abs(r - np.median(r))) * 1.4826 + 0.5
        keep = np.abs(r) <= k * mad
        if keep.all(): break
        S = [s for s, kk in zip(S, keep) if kk]
    return sol, S, r[keep] if not keep.all() else r

if __name__ == "__main__":
    img, year, gj = sys.argv[1], sys.argv[2], sys.argv[3]
    ids = sys.argv[4:]
    ov = {o["year"]: o for o in json.load(open("maps/overlays.json"))}[int(year)]
    (S_, W_), (N_, E_) = ov["bounds"]
    feats = json.load(open(gj))["features"]
    lines = {}
    for f in feats:
        if f["properties"]["id"] in ids and f["geometry"]["type"] == "LineString":
            cs = [c for c in f["geometry"]["coordinates"] if W_ + .001 <= c[0] <= E_ - .001 and S_ + .001 <= c[1] <= N_ - .001]
            if len(cs) > 1: lines.setdefault(f["properties"]["id"], cs)
    smp, mpp = measure(img, (W_, E_, S_, N_), ov["zoom"], lines)
    for model in ("translation", "affine"):
        sol, kept, res = fit(smp, mpp, model)
        print(model, "kept", len(kept), "/", len(smp), "rms %.1f m" % float(np.sqrt(np.mean(res ** 2))), np.round(sol, 5))

def local_translation(img, year, gj, ids, box, sheet_split=None, prior=(0.0, 0.0), window_m=25):
    """只用 box（W,E,S,N）內的樣點解平移；sheet_split 給經度時，分左右兩幅各解一次。"""
    ov = {o["year"]: o for o in json.load(open("maps/overlays.json"))}[int(year)]
    (S_, W_), (N_, E_) = ov["bounds"]
    lines = {}
    for f in json.load(open(gj))["features"]:
        if f["properties"]["id"] in ids and f["geometry"]["type"] == "LineString":
            cs = [c for c in f["geometry"]["coordinates"] if W_ + .001 <= c[0] <= E_ - .001 and S_ + .001 <= c[1] <= N_ - .001]
            if len(cs) > 1: lines.setdefault(f["properties"]["id"], cs)
    smp, mpp = measure(img, (W_, E_, S_, N_), ov["zoom"], lines, prior=prior, window_m=window_m)
    z = ov["zoom"]; X0, Y0 = merc_px(W_, N_, z)
    def lonlat(s):
        n = 256 * 2 ** z; X = s["x"] + X0; Y = s["y"] + Y0
        return X / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * Y / n))))
    W, E, S, N = box
    groups = {"all": []}
    if sheet_split: groups = {"left": [], "right": []}
    for s in smp:
        lo, la = lonlat(s)
        if not (W <= lo <= E and S <= la <= N): continue
        key = "all" if not sheet_split else ("left" if lo < sheet_split else "right")
        groups[key].append(s)
    res = {}
    for k, g in groups.items():
        if len(g) < 8: res[k] = None; continue
        sol, kept, r = fit(g, mpp, "translation")
        byline = {}
        for s in kept: byline.setdefault(s["line"], 0); byline[s["line"]] += 1
        res[k] = {"east_m": round(float(sol[0]), 1), "south_m": round(float(sol[1]), 1),
                  "rms_m": round(float(np.sqrt(np.mean(r ** 2))), 1), "n": len(kept), "of": len(g), "by_line": byline}
    return res
