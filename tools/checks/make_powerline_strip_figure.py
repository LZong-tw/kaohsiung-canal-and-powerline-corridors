"""送電線沿線展開圖：沿一條參考軸把各年校正後舊圖拉直並排，檢查送電線符號是否同一直線、往南延伸到哪裡。
Straightened strips of every registered map along a reference axis, to check whether the power-line symbol
stays on one straight line and how far south it runs.
用法 Usage: python3 tools/checks/make_powerline_strip_figure.py
輸出 Output: figures/送電線判讀/送電線沿線展開_各年並排_參考軸建國路至三多路以南.jpg"""
import sys, json, math, pathlib
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from geo import Frame
OV = {o["year"]: o for o in json.loads((ROOT / "maps/overlays.json").read_text())}
# 參考軸（只是展開用的基準，不是結論）Reference axis (only a baseline for unrolling, not a result)
P0, P1 = (120.31560, 22.64150), (120.32680, 22.61300)
KX, KY = 102700.0, 110800.0          # 公尺/度 metres per degree at this latitude
HALF, MPP = 220.0, 1.5               # 軸兩側各 220 m，1.5 m/像素
def strip(year):
    o = OV[year]; im = np.asarray(Image.open(ROOT / "maps" / o["file"]).convert("RGB")).astype(float)
    F = Frame(o["bounds"], (im.shape[1], im.shape[0]))
    ax = np.array([(P1[0] - P0[0]) * KX, (P1[1] - P0[1]) * KY]); L = np.hypot(*ax); u = ax / L; n = np.array([u[1], -u[0]])
    if n[0] < 0: n = -n                                                # n 指向東；影像左邊是西 n points east; left of image = west
    s = np.arange(0, L, MPP); t = np.arange(-HALF, HALF, MPP)
    S, T = np.meshgrid(s, t, indexing="ij")
    X = S * u[0] + T * n[0]; Y = S * u[1] + T * n[1]                   # T<0 在西側 T<0 is west
    lon = P0[0] + X / KX; lat = P0[1] + Y / KY
    px = np.vectorize(lambda a, b: F.px(a, b))(lon, lat)
    out = np.stack([map_coordinates(im[:, :, c], [px[1], px[0]], order=1, mode="constant", cval=255) for c in range(3)], -1)
    return Image.fromarray(out.astype(np.uint8)), L, u
def main():
    years = [1942, 1945, 1955, 1966, 1989, 2024]; tiles = []
    for y in years:
        im, L, u = strip(y); d = ImageDraw.Draw(im)
        d.line([(im.width / 2, 0), (im.width / 2, 12)], fill=(255, 0, 0), width=1); d.line([(im.width / 2, im.height - 12), (im.width / 2, im.height)], fill=(255, 0, 0), width=1)
        lat = 22.640
        while lat > P1[1]:
            s = (lat - P0[1]) * KY / u[1] / MPP
            d.line([(0, s), (10, s)], fill=(0, 130, 0), width=1); d.text((12, s - 5), "%.3f" % lat, fill=(0, 110, 0)); lat -= 0.002
        d.text((im.width / 2 - 14, 14), str(y), fill=(200, 0, 0)); tiles.append(im)
    W = sum(t.width for t in tiles) + 6 * (len(tiles) - 1); H = tiles[0].height
    canvas = Image.new("RGB", (W, H), "white"); x = 0
    for t in tiles: canvas.paste(t, (x, 0)); x += t.width + 6
    out = ROOT / "figures/送電線判讀/送電線沿線展開_各年並排_參考軸建國路至三多路以南.jpg"
    canvas.save(out, quality=90); print(out, canvas.size)
if __name__ == "__main__": main()
