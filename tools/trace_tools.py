"""描線輔助：沿先驗線取剖面、找河道中線，或在色彩遮罩上找最小成本路徑。
Tracing helpers: profile-based centreline between two roads, and least-cost paths on a colour mask."""
import math
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter1d, distance_transform_edt
from skimage.graph import route_through_array
from geo import Frame

def densify(F, pts_ll, step_m):
    P = np.array([F.px(*p) for p in pts_ll]); mpp = F.mpp(); out = [P[0]]
    for a, b in zip(P, P[1:]):
        n = max(1, int(np.hypot(*(b - a)) * mpp // step_m))
        for k in range(1, n + 1): out.append(a + (b - a) * k / n)
    return np.array(out)

def tangents(P):
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    return T

def road_pair_centre(img_path, bounds, prior_ll, step_m=8, half_m=40, min_sep=12, max_sep=55, white=246):
    """在兩條白色道路之間找中線（OSM 圖磚：道路白、街廓灰）。回傳 (經緯度列, 寬度 m, 成功旗標)。"""
    a = np.asarray(Image.open(img_path).convert("L"), float)
    F = Frame(bounds, (a.shape[1], a.shape[0])); mpp = F.mpp()
    P = densify(F, prior_ll, step_m); T = tangents(P); Nn = np.stack([-T[:, 1], T[:, 0]], 1)
    offs = np.arange(-half_m, half_m + .01, mpp / 3)
    res = []
    for p, n in zip(P, Nn):
        xs = p[0] + n[0] * offs / mpp; ys = p[1] + n[1] * offs / mpp
        prof = gaussian_filter1d(map_coordinates(a, [ys, xs], order=1), 1.0)
        peaks = [i for i in range(1, len(prof) - 1) if prof[i] >= prof[i - 1] and prof[i] >= prof[i + 1] and prof[i] >= white]
        best = None
        for i in peaks:
            for j in peaks:
                sep = offs[j] - offs[i]
                if not (min_sep <= sep <= max_sep): continue
                valley = prof[i:j + 1].min()
                if min(prof[i], prof[j]) - valley < 6: continue
                mid = (offs[i] + offs[j]) / 2
                score = abs(mid) + 0.1 * sep
                if best is None or score < best[0]: best = (score, mid, sep)
        res.append((p + n * (best[1] / mpp), best[2], True) if best else (p, None, False))
    return [(F.ll(*q), w, ok) for q, w, ok in res], F

def least_cost_path(mask, F, prior_ll, buffer_m, off_cost=40.0):
    """在遮罩（True＝河道符號）上，沿先驗線 buffer_m 內找最小成本路徑；遮罩內越靠中心越便宜。"""
    mpp = F.mpp(); h, w = mask.shape
    P = densify(F, prior_ll, 5)
    corridor = np.zeros_like(mask, bool)
    yy, xx = np.mgrid[0:h, 0:w]
    x0, x1 = int(max(0, P[:, 0].min() - buffer_m / mpp - 2)), int(min(w, P[:, 0].max() + buffer_m / mpp + 2))
    y0, y1 = int(max(0, P[:, 1].min() - buffer_m / mpp - 2)), int(min(h, P[:, 1].max() + buffer_m / mpp + 2))
    sub = np.ones((y1 - y0, x1 - x0), bool)
    for p in P[:: 2]:
        cx, cy = int(p[0]) - x0, int(p[1]) - y0; r = int(buffer_m / mpp)
        sub[max(0, cy - r):cy + r + 1, max(0, cx - r):cx + r + 1] = False  # 走廊內
    m = mask[y0:y1, x0:x1]
    dist_in = distance_transform_edt(m)
    cost = np.where(m, 1.0 / (1.0 + dist_in), off_cost)
    cost[sub] = 1e6
    s = (int(P[0][1]) - y0, int(P[0][0]) - x0); e = (int(P[-1][1]) - y0, int(P[-1][0]) - x0)
    path, _ = route_through_array(cost, s, e, fully_connected=True, geometric=True)
    path = np.array(path, float)
    on = np.array([m[int(r), int(c)] for r, c in path])
    return [F.ll(c + x0, r + y0) for r, c in path], float(on.mean())

def smooth_simplify(F, ll, sigma_m=6, tol_m=1.5):
    P = np.array([F.px(*p) for p in ll]); mpp = F.mpp()
    # 等距重取樣後高斯平滑 / resample evenly then smooth
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))] * mpp
    t = np.arange(0, d[-1], 2.0)
    Q = np.stack([np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])], 1)
    if sigma_m > 0:
        Q[1:-1] = np.stack([gaussian_filter1d(Q[:, 0], sigma_m / 2, mode="nearest"), gaussian_filter1d(Q[:, 1], sigma_m / 2, mode="nearest")], 1)[1:-1]
    keep = dp(Q, tol_m / mpp)
    return [F.ll(*Q[i]) for i in keep]

def dp(Q, eps):
    stack = [(0, len(Q) - 1)]; keep = {0, len(Q) - 1}
    while stack:
        i, j = stack.pop()
        if j <= i + 1: continue
        a, b = Q[i], Q[j]; ab = b - a; L = np.hypot(*ab) or 1e-9
        v = Q[i + 1:j] - a; d = np.abs(ab[0] * v[:, 1] - ab[1] * v[:, 0]) / L
        k = int(np.argmax(d))
        if d[k] > eps: keep.add(i + 1 + k); stack += [(i, i + 1 + k), (i + 1 + k, j)]
    return sorted(keep)

def soft_cost_path(cost_img, F, prior_ll, buffer_m):
    """連續成本（越像河道越低）上的最小成本路徑，限制在先驗線 buffer_m 走廊內。"""
    mpp = F.mpp(); h, w = cost_img.shape
    P = densify(F, prior_ll, 4)
    r = buffer_m / mpp
    x0, x1 = int(max(0, P[:, 0].min() - r - 2)), int(min(w, P[:, 0].max() + r + 2))
    y0, y1 = int(max(0, P[:, 1].min() - r - 2)), int(min(h, P[:, 1].max() + r + 2))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    dmin = np.full(yy.shape, np.inf)
    for a, b in zip(P, P[1:]):
        ab = b - a; L2 = (ab ** 2).sum() or 1e-9
        t = np.clip(((xx - a[0]) * ab[0] + (yy - a[1]) * ab[1]) / L2, 0, 1)
        dmin = np.minimum(dmin, np.hypot(xx - (a[0] + t * ab[0]), yy - (a[1] + t * ab[1])))
    c = cost_img[y0:y1, x0:x1].copy()
    c[dmin > r] = 1e6
    s = (int(round(P[0][1])) - y0, int(round(P[0][0])) - x0); e = (int(round(P[-1][1])) - y0, int(round(P[-1][0])) - x0)
    path, _ = route_through_array(c, s, e, fully_connected=True, geometric=True)
    path = np.array(path, float)
    return [F.ll(cc + x0, rr + y0) for rr, cc in path], dmin[path[:, 0].astype(int), path[:, 1].astype(int)] * mpp
