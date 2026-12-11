"""描三塊厝溪（幸福川前身）從本流段西端一路到愛河匯流口的下游段。
Trace the lower reach of Sankuaicuo Creek (the Xingfu River's predecessor) from the west end of the
main reach all the way to its confluence with the Love River.

分四段，各用最能看清河道的那一年 / Four sections, each on the year that shows the channel best:
1. link_1945：本流段西端往西北接上寬河道（1945 美軍市街圖，藍色細線）。
   From the main reach's west end north-west to the wide channel (1945 city plan, thin blue line).
2. channel_1945：寬河道往西，到 1945 年缺圖磚處（約東經 120.2962）。
   The wide channel west to where the 1945 map is missing tiles (about 120.2962 E).
3. hidden_1955：缺圖磚的一段，用 1955 美軍地形圖的淡藍水域；1942 年圖雙線河道互證。
   The stretch hidden by the missing tiles, on the 1955 map's pale-blue water; checked against the 1942 double-line channel.
4. mouth_1945：回到 1945 年圖，藍色填色河道往西南入愛河（匯流處標 SPILLWAY）。
   Back on 1945: the blue-filled channel south-west into the Love River (the confluence is labelled SPILLWAY).

先驗線只決定走廊，線形由地圖上的河道符號決定（最小成本路徑；寬水域走中線）。
The prior only sets the corridor; the line follows the channel symbol (least-cost path; centre line in wide water).
第 2 段先驗借用 1989 運河線，因為套疊顯示 1989 運河西段沿用舊河道；走廊寬 30–40 m，由舊圖符號決定。
Section 2 borrows the 1989 canal as a prior, since the overlays show its western part reuses the old channel;
the old map's symbol decides within a 30–40 m corridor.
輸出 Output: data/intermediate/stream_lower_reach_to_love_river_traced.json
"""
import sys, json; sys.path.insert(0, 'tools')
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, binary_closing, binary_opening
from geo import overlay, Frame
from trace_tools import least_cost_path, soft_cost_path, smooth_simplify

def load(year):
    o = overlay(year); a = np.asarray(Image.open('maps/' + o['file']).convert('RGB')).astype(float)
    return a, Frame(o['bounds'], (a.shape[1], a.shape[0]))

canal = json.load(open('data/intermediate/canal_1989_traced.json'))['coordinates']
main_west_end = tuple(json.load(open('data/intermediate/stream_1945_traced.json'))['main'][0])
out, stats = {}, {}

# 1945：藍色細線與藍色填色都算河道 / blue lines and blue fill both count as channel
a, F45 = load(1945)
r, g, b = a[..., 0], a[..., 1], a[..., 2]; lum = (r + g + b) / 3
blue45 = (gaussian_filter(np.clip((b - r + 2) / 25, 0, 1) * (lum < 215), 0.7) > 0.3) | ((b - r > 12) & (lum < 225))
blue45 = binary_closing(blue45, iterations=1)

# 第 1 段：藍線細，用連續藍色成本（同 trace_stream_1945.py）；先驗是在 1945 校正圖上逐點讀的藍線位置
# Section 1: the blue line is thin, so use the continuous blue cost (as in trace_stream_1945.py); the prior is read
# point by point along the blue line on the registered 1945 map
softblue = gaussian_filter(np.clip((b - r + 2) / 25, 0, 1) * (lum < 215), 0.7)
link_prior = [main_west_end, (120.31585, 22.63522), (120.31564, 22.63543), (120.31534, 22.63542), (120.31512, 22.63585),
              (120.31499, 22.63619), (120.31431, 22.63630), (120.31353, 22.63660), (120.31306, 22.63680),
              (120.31233, 22.63700), (120.31139, 22.63710), (120.31100, 22.63714)]
path, dev = soft_cost_path(1.0 / (0.05 + softblue), F45, link_prior, 15)
out['link_1945'] = smooth_simplify(F45, path, sigma_m=4, tol_m=1.0)
stats['link_1945'] = float(np.mean([blue45[int(F45.px(*q)[1]), int(F45.px(*q)[0])] for q in path]))

# 第 2 段：寬河道走中線，西端在 1945 缺圖磚的邊界（約 120.2962）/ section 2: centre of the wide channel, ending
# at the edge of the missing 1945 tiles (about 120.2962)
ch_prior = [(120.31100, 22.63714)] + [tuple(p) for p in canal if 120.2985 <= p[0] <= 120.3105][::-1] + \
           [(120.2978, 22.6362), (120.2972, 22.6366), (120.2962, 22.6364)]
path, on = least_cost_path(blue45, F45, ch_prior, 30, off_cost=25.0)
out['channel_1945'] = smooth_simplify(F45, path, sigma_m=6, tol_m=1.0); stats['channel_1945'] = on

# 第 3 段：1945 缺圖磚的一段，用 1955 淡藍水域；河道沿 22.6362 往西，約 120.2912 轉南
# Section 3: the stretch hidden by missing 1945 tiles, on the 1955 pale-blue water; the channel runs west along
# about 22.6362 and turns south at about 120.2912
a5, F55 = load(1955)
r5, g5, b5 = a5[..., 0], a5[..., 1], a5[..., 2]; lum5 = (r5 + g5 + b5) / 3
water55 = (b5 - r5 > -12) & (lum5 > 150) & (lum5 < 222)
water55 = binary_opening(binary_closing(water55, iterations=2), iterations=1)
hid_prior = [(120.2962, 22.6364), (120.2945, 22.6362), (120.2925, 22.6362), (120.2913, 22.6356),
             (120.2911, 22.6346), (120.2911, 22.6341)]
path, on = least_cost_path(water55, F55, hid_prior, 25, off_cost=25.0)
out['hidden_1955'] = smooth_simplify(F55, path, sigma_m=10, tol_m=1.5); stats['hidden_1955'] = on

# 第 4 段：回到 1945，藍色填色河道往西南入愛河，匯流處圖上標 SPILLWAY
# Section 4: back on 1945, the blue-filled channel runs south-west into the Love River; the map labels SPILLWAY there
mouth_prior = [(120.2911, 22.6341), (120.2900, 22.6334), (120.2890, 22.6328), (120.2880, 22.6322), (120.2870, 22.6315)]
path, on = least_cost_path(blue45, F45, mouth_prior, 25, off_cost=25.0)
out['mouth_1945'] = smooth_simplify(F45, path, sigma_m=6, tol_m=1.0); stats['mouth_1945'] = on

for k, v in out.items(): print(k, len(v), 'share on channel symbol %.2f' % stats[k])
json.dump({'sections': {k: [[round(x, 6), round(y, 6)] for x, y in v] for k, v in out.items()},
           'share_on_channel_symbol': {k: round(v, 2) for k, v in stats.items()},
           'note': '由東往西排列：link_1945 → channel_1945 → hidden_1955 → mouth_1945，末點為愛河匯流口 / ordered east to west; the last point is the Love River confluence'},
          open('data/intermediate/stream_lower_reach_to_love_river_traced.json', 'w'), indent=1, ensure_ascii=False)
