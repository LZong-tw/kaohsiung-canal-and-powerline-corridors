"""在校正後的 1989 經建版上描二號運河（新河道）中線：河道符號是淡藍細線（部分與灰色虛線重疊），
在先驗線 15 m 走廊內走最小成本路徑。輸出 data/intermediate/canal_1989_traced.json。
Trace the Canal No. 2 centreline on the registered 1989 map: a pale-blue thin line (partly overlapped by a
grey dashed line); least-cost path within 15 m of the prior. Output data/intermediate/canal_1989_traced.json."""
import sys, json
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from geo import overlay, Frame
from trace_tools import soft_cost_path, smooth_simplify

o = overlay(1989)
a = np.asarray(Image.open("maps/" + o["file"]).convert("RGB")).astype(float)
F = Frame(o["bounds"], (a.shape[1], a.shape[0]))
r, g, b = a[..., 0], a[..., 1], a[..., 2]
lum = (r + g + b) / 3; sat = a.max(-1) - a.min(-1)
blue = np.clip((b - r + 5) / 30, 0, 1)                    # 淡藍水線 / pale blue water line
grey = np.clip((170 - lum) / 60, 0, 1) * (sat < 40)       # 與河道重疊的灰色虛線 / grey dashes on the canal
like = gaussian_filter(np.maximum(blue, 0.7 * grey), 0.7)
cost = 1.0 / (0.05 + like)

prior = json.load(open("data/intermediate/canal_prior_1989.json"))["coordinates"]
path, dev = soft_cost_path(cost, F, prior, 15)
on = np.mean([like[int(y), int(x)] > 0.3 for x, y in (F.px(*q) for q in path)])
line = smooth_simplify(F, path, sigma_m=6, tol_m=1.0)
json.dump({"coordinates": [[round(x, 6), round(y, 6)] for x, y in line],
           "share_on_canal_symbol": round(float(on), 2), "max_shift_from_prior_m": round(float(dev.max()), 1)},
          open("data/intermediate/canal_1989_traced.json", "w"), indent=1)
print("points", len(line), "on-symbol %.2f" % on, "max dev %.1f m" % dev.max())
