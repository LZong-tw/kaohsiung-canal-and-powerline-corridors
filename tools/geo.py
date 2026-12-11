"""經緯度與影像像素互換（Web Mercator 裁切圖）。Lon/lat ↔ pixel for Web Mercator crops."""
import math, json
def merc(lat): return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
class Frame:
    def __init__(self, bounds, size):
        (self.S, self.W), (self.N, self.E) = bounds; self.w, self.h = size
    def px(self, lon, lat):
        return ((lon - self.W) / (self.E - self.W) * self.w,
                (merc(self.N) - merc(lat)) / (merc(self.N) - merc(self.S)) * self.h)
    def ll(self, x, y):
        lon = self.W + x / self.w * (self.E - self.W)
        m = merc(self.N) - y / self.h * (merc(self.N) - merc(self.S))
        return lon, math.degrees(2 * math.atan(math.exp(m)) - math.pi / 2)
    def mpp(self):
        return (self.E - self.W) / self.w * 111320 * math.cos(math.radians((self.S + self.N) / 2))
def overlay(year):
    return {o["year"]: o for o in json.load(open("maps/overlays.json"))}[year]
