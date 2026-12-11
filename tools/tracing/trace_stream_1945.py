"""在校正後的 1945 美軍市街圖上描三塊厝溪（舊河線）：藍色細線，在先驗線走廊內走最小成本路徑。
先驗線是第一輪在未校正原圖上讀的座標，先套上校正量（往東 105 m、往南 41 m）再用。
南支在左右圖幅接縫處對不上，接縫兩側分開描，中間的連接另存為 south_gap（不確定）。
輸出 data/intermediate/stream_1945_traced.json。
Trace Sankuaicuo Creek (old channel) on the registered 1945 city plan: thin blue lines, least-cost path in a corridor
around the prior. The prior is the round-1 reading from the raw image, shifted by the registration (105 m E, 41 m S).
The south branch does not match across the sheet join, so each side is traced separately and the link is stored as
south_gap (uncertain). Output data/intermediate/stream_1945_traced.json."""
import sys,json; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from geo import overlay, Frame
from trace_tools import soft_cost_path, smooth_simplify
o=overlay(1945); a=np.asarray(Image.open('maps/'+o['file']).convert('RGB')).astype(float)
F=Frame(o['bounds'],(a.shape[1],a.shape[0]))
r,g,b=a[...,0],a[...,1],a[...,2]
lum=(r+g+b)/3
blue=gaussian_filter(np.clip((b-r+2)/25,0,1)*(lum<215),0.7)
cost=1.0/(0.05+blue)
E=105/102700; Sx=41/110800
fix=lambda pts:[(x+E,y-Sx) for x,y in pts]
main=[(120.31504,22.63522),(120.31574,22.63487),(120.31568,22.63413),(120.31643,22.63358),(120.31708,22.63358),(120.31740,22.63324),(120.31788,22.63309),(120.31826,22.63264),(120.31853,22.63210),(120.31901,22.63185),(120.31944,22.63220),(120.31987,22.63195),(120.32014,22.63200)]
east=[(120.32014,22.63200),(120.32051,22.63185),(120.32115,22.63205),(120.32158,22.63223),(120.32212,22.63220),(120.32255,22.63185),(120.32298,22.63200),(120.32335,22.63205),(120.32350,22.63196),(120.32493,22.63185),(120.32589,22.63196),(120.32708,22.63229),(120.32804,22.63218),(120.32888,22.63174),(120.32971,22.63141),(120.33067,22.63097),(120.33162,22.63042),(120.33234,22.63031),(120.33330,22.62970),(120.33450,22.62970)]
south=[(120.32014,22.63200),(120.32051,22.63155),(120.32099,22.63116),(120.32148,22.63081),(120.32201,22.63037),(120.32255,22.62987),(120.32292,22.62933),(120.32319,22.62878),(120.32332,22.62839),(120.32529,22.62827),(120.32607,22.62811),(120.32708,22.62767),(120.32744,22.62728),(120.32828,22.62706),(120.32864,22.62646),(120.32912,22.62657),(120.32995,22.62547),(120.33043,22.62470),(120.33115,22.62393),(120.33156,22.62349),(120.33174,22.62294),(120.33222,22.62206),(120.33306,22.62151),(120.33450,22.62140)]
out={}
for k,p in [('main',main),('east',east),('south',south)]:
    path,dev=soft_cost_path(cost,F,fix(p),30)
    X=[F.px(*q) for q in path]; onb=np.mean([blue[int(y),int(x)]>0.3 for x,y in X])
    s=smooth_simplify(F,path,sigma_m=4,tol_m=1.0)
    out[k]=s; print(k,len(path),'on-blue %.2f'%onb,'max dev %.0f m'%dev.max(),len(s))
# 南支：左圖幅沿用成本路徑，截到圖幅接縫；右圖幅另描藍線，到溝尾鉤狀處為止
sl=[p for p in out['south'] if p[0] < 120.32436]
right=[(120.32629,22.62790),(120.32741,22.62774),(120.32809,22.62752),(120.32834,22.62711),(120.32878,22.62684),(120.32936,22.62657),(120.32975,22.62630),(120.32970,22.62585)]
path,dev=soft_cost_path(cost,F,right,12)
X=[F.px(*q) for q in path]; print('south right on-blue %.2f'%np.mean([blue[int(y),int(x)]>0.3 for x,y in X]))
out['south']=sl; out['south_right']=smooth_simplify(F,path,sigma_m=4,tol_m=1.0)
out['south_gap']=[sl[-1], out['south_right'][0]]
json.dump({k:[[round(x,6),round(y,6)] for x,y in v] for k,v in out.items()},open('data/intermediate/stream_1945_traced.json','w'),indent=1)
print({k:len(v) for k,v in out.items()})
