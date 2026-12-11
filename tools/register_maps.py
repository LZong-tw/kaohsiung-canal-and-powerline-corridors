"""把舊圖校正到現代座標（以鐵道為控制）並重新取樣輸出。
Register the old maps to modern coordinates using railways as control, and resample them.

1. 沿臨港線專案 GeoJSON 的鐵道（縱貫線、屏東線、凱旋路臨港線、第一臨港線）每 30 m 取樣，
   在先驗偏移 ±25 m 內找舊圖鐵道符號，得到法線方向偏移（register_by_railways.measure）。
   Sample every 30 m along railways from the harbour project's GeoJSON and find the railway symbol
   within ±25 m of a prior offset, giving an offset along the normal.
2. 先解全圖平移、剔除離群點；再以高斯權重（σ = 700 m）在每個網格點解局部平移，得到位移場。
   遠離鐵道處權重不足時，以全圖平移為先驗補足（等效 20 個樣點）。
   Fit a global translation and reject outliers, then solve a Gaussian-weighted local translation
   (σ = 700 m) on a grid to get a displacement field, shrunk toward the global value where data are sparse.
3. 依位移場重新取樣，輸出 maps/<年份>_<圖名>.jpg；殘差寫入 maps/overlays.json。
   Resample by the field to maps/<year>_<layer>.jpg; residuals go into maps/overlays.json.

用法 Usage: python3 tools/register_maps.py <臨港線 GeoJSON 路徑 / path to harbour GeoJSON>
"""
import json, math, sys
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
sys.path.insert(0, "tools")
from register_by_railways import measure, merc_px

GJ = sys.argv[1]
RAIL_IDS = ["zg_s", "zgc", "pt", "e1", "w1"]
SIGMA_M, PRIOR_WEIGHT, GRID_PX = 700.0, 20.0, 40

meta = json.load(open("maps/overlays.json"))
for ov in meta:
    if ov["layer"] == "OpenStreetMap": continue
    (S, W), (N, E) = ov["bounds"]; z = ov["zoom"]
    lines = {}
    for f in json.load(open(GJ))["features"]:
        pid = f["properties"]["id"]
        if pid in RAIL_IDS and f["geometry"]["type"] == "LineString" and pid not in lines:
            cs = [c for c in f["geometry"]["coordinates"] if W + .001 <= c[0] <= E - .001 and S + .001 <= c[1] <= N - .001]
            if len(cs) > 1: lines[pid] = cs
    pr = (ov["prior_offset_m"]["east"], ov["prior_offset_m"]["south"])
    smp, mpp = measure("maps/raw/" + ov["file"], (W, E, S, N), z, lines, prior=pr, window_m=25)
    X = np.array([[s["x"] * mpp, s["y"] * mpp] for s in smp]); Nn = np.array([[s["nx"], s["ny"]] for s in smp])
    d = np.array([s["d_m"] for s in smp])
    keep = np.ones(len(d), bool)
    for _ in range(6):  # 全圖平移＋剔除離群 / global translation with outlier rejection
        g, *_ = np.linalg.lstsq(Nn[keep], d[keep], rcond=None)
        r = d - Nn @ g
        mad = np.median(np.abs(r[keep])) * 1.4826 + 1.0
        nk = np.abs(r) <= 3 * mad
        if (nk == keep).all(): break
        keep = nk
    rms_global = float(np.sqrt(np.mean(r[keep] ** 2)))
    Xk, Nk, dk = X[keep], Nn[keep], d[keep]

    def local(px, py):
        w = np.exp(-((Xk[:, 0] - px) ** 2 + (Xk[:, 1] - py) ** 2) / (2 * SIGMA_M ** 2))
        A = (Nk * w[:, None]).T @ Nk + PRIOR_WEIGHT * np.eye(2)
        b = (Nk * w[:, None]).T @ dk + PRIOR_WEIGHT * g
        return np.linalg.solve(A, b)

    img = np.asarray(Image.open("maps/raw/" + ov["file"]).convert("RGB"), dtype=float)
    h, wpx = img.shape[:2]
    gx = np.arange(0, wpx + GRID_PX, GRID_PX); gy = np.arange(0, h + GRID_PX, GRID_PX)
    field = np.array([[local(x * mpp, y * mpp) for x in gx] for y in gy])  # (gy, gx, 2) 公尺
    # 局部模型的殘差 / residuals of the local model
    loc = np.array([local(*p) for p in Xk])
    r_loc = dk - np.sum(Nk * loc, axis=1)
    rms_local = float(np.sqrt(np.mean(r_loc ** 2)))
    # 重新取樣：輸出像素(真位置) 取原圖 (真位置 + 位移) / resample: output at true position reads raw at true + offset
    yy, xx = np.mgrid[0:h, 0:wpx].astype(float)
    fx = map_coordinates(field[:, :, 0], [yy / GRID_PX, xx / GRID_PX], order=1, mode="nearest") / mpp
    fy = map_coordinates(field[:, :, 1], [yy / GRID_PX, xx / GRID_PX], order=1, mode="nearest") / mpp
    out = np.stack([map_coordinates(img[:, :, c], [yy + fy, xx + fx], order=1, mode="constant", cval=255) for c in range(3)], -1)
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save("maps/" + ov["file"], quality=82, optimize=True)
    by_line = {}
    for s, k in zip(smp, keep):
        if k: by_line[s["line"]] = by_line.get(s["line"], 0) + 1
    ov["registration"] = {
        "method": "railway_displacement_field",
        "control": "臨港線專案 GeoJSON 的鐵道 / railways from the harbour project GeoJSON: " + ", ".join(sorted(by_line)),
        "samples_used": int(keep.sum()), "samples_total": len(d), "samples_by_line": by_line,
        "global_offset_m": {"east": round(float(g[0]), 1), "south": round(float(g[1]), 1)},
        "rms_after_global_m": round(rms_global, 1), "rms_after_local_m": round(rms_local, 1),
        "field_range_m": {"east": [round(float(field[:, :, 0].min()), 1), round(float(field[:, :, 0].max()), 1)],
                          "south": [round(float(field[:, :, 1].min()), 1), round(float(field[:, :, 1].max()), 1)]},
        "sigma_m": SIGMA_M,
    }
    print(ov["year"], json.dumps(ov["registration"], ensure_ascii=False))
json.dump(meta, open("maps/overlays.json", "w"), ensure_ascii=False, indent=1)
