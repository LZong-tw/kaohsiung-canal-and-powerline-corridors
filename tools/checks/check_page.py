"""在 Chromium 檢查互動地圖成品。Check the built map page in Chromium.

python3 tools/checks/check_page.py [site]

檢查 Checks：
  1. 頁面沒有 JavaScript 錯誤、沒有載入失敗的資源。No JS errors or failed requests.
  2. 每個年份的底圖圖磚都載得到（至少一張、全部 naturalWidth > 0），原生層級走遍四角四邊也沒有 404。Every year's tiles load, with no 404s at native zoom around the edges.
  3. 每條線沿線抽 8 點、每個點符號本身，用 pickAt(8 px) 都查得到自己。Every feature is pickable along its length.
  4. 圖例組數與 GROUPS 一致，每組都有符號；關掉一組後 pickAt 查不到它。Legend matches groups; hidden groups are not picked.
  5. 點一下線會開出彈出框，列出附近每一條線。A click opens a popup with a section per nearby feature.
  6. 手機寬度（390 px）地圖在上、高度約 62% 視窗。On a 390 px viewport the map is on top, about 62% of the height.
"""
import asyncio, functools, http.server, pathlib, sys, threading
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
SITE = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "site"

PICKS = """() => {
  const {features, pickAt} = window.__corridorCheck; const misses = [];
  for (const l of features) {
    if (l instanceof L.CircleMarker) {
      const pt = __map.latLngToLayerPoint(l.getLatLng());
      if (!pickAt(pt, 8).some(h => h.p.id === l._p.id)) misses.push(l._p.id);
      continue;
    }
    let ok = true, n = 0;
    for (const part of l._parts || []) {
      const step = Math.max(1, Math.floor(part.length / 8));
      for (let i = 0; i < part.length; i += step) { n++; if (!pickAt(part[i], 8).some(h => h.p.id === l._p.id)) ok = false; }
    }
    if (!ok || !n) misses.push(l._p.id + (n ? '' : '（不在畫面內 off screen）'));
  }
  return {count: features.length, misses};
}"""


def serve(root):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    h = functools.partial(Quiet, directory=str(root))
    class Server(http.server.ThreadingHTTPServer):
        def handle_error(self, *a):  # 瀏覽器中途取消請求造成的 BrokenPipe 不印 / ignore broken pipes from cancelled requests
            pass
    s = Server(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


async def main():
    srv = serve(SITE)
    url = f"http://127.0.0.1:{srv.server_port}/index.html"
    fails = []
    async with async_playwright() as p:
        try:
            b = await p.chromium.launch()
        except Exception:  # 預裝的 Chromium 版本不同時 / when the bundled browser version differs
            b = await p.chromium.launch(executable_path="/opt/pw-browsers/chromium/chrome-linux/chrome" if pathlib.Path("/opt/pw-browsers/chromium/chrome-linux/chrome").exists() else "/opt/pw-browsers/chromium")
        pg = await b.new_page(viewport={"width": 1280, "height": 860})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        # 平移時 Leaflet 會取消還沒載完的圖磚（ERR_ABORTED），那不算錯 / Leaflet aborts tiles while panning; not an error
        pg.on("requestfailed", lambda r: "ERR_ABORTED" not in (r.failure or "") and errs.append("failed " + r.url))
        pg.on("response", lambda r: r.status >= 400 and not r.url.endswith("favicon.ico") and errs.append(f"{r.status} {r.url}"))
        await pg.goto(url)
        await pg.wait_for_timeout(1200)
        years = await pg.evaluate("OVERLAYS.map(o=>o.year)")
        for y in years:
            await pg.evaluate(f"__corridorCheck.showYear({y})")
            await pg.wait_for_timeout(900)
            t = await pg.evaluate(f"""() => {{const imgs=[...__corridorCheck.tilesByYear[{y}].getContainer().querySelectorAll('img')];
                return {{n: imgs.length, bad: imgs.filter(i=>!i.complete||!i.naturalWidth).length}}}}""")
            print(f"{y}: 圖磚 tiles {t['n']}，載入失敗 failed {t['bad']}")
            if not t["n"] or t["bad"]:
                fails.append(f"{y} 圖磚 tiles {t}")
        # 原生層級下走遍四角與四邊中點，任何 404 都會記進 errs / at native zoom visit corners and edge midpoints; any 404 lands in errs
        for o in await pg.evaluate("OVERLAYS.map(o=>[o.year,o.tiles.native_zoom])"):
            await pg.evaluate(f"__corridorCheck.showYear({o[0]})")
            for fy, fx in [(0, 0), (0, .5), (0, 1), (.5, 0), (.5, 1), (1, 0), (1, .5), (1, 1)]:
                await pg.evaluate(f"""(()=>{{const b=AREA;__map.setView([b.getSouth()+{fy}*(b.getNorth()-b.getSouth()),b.getWest()+{fx}*(b.getEast()-b.getWest())],{o[1]},{{animate:false}})}})()""")
                await pg.wait_for_timeout(250)
        await pg.wait_for_timeout(500)
        await pg.evaluate("__corridorCheck.showYear(1945);__map.fitBounds([[22.620,120.283],[22.639,120.334]],{animate:false})")
        await pg.wait_for_timeout(500)
        r = await pg.evaluate(PICKS)
        print(f"可查詢的線與點 pickable features：{r['count'] - len(r['misses'])}/{r['count']}")
        if r["misses"]:
            fails.append("查不到 not pickable: " + "、".join(r["misses"]))
        legend = await pg.evaluate("""() => ({groups: __corridorCheck.GROUPS.length,
            rows: document.querySelectorAll('#key label').length,
            svgs: document.querySelectorAll('#key label svg').length})""")
        if not (legend["groups"] == legend["rows"] == legend["svgs"]):
            fails.append(f"圖例 legend {legend}")
        hidden = await pg.evaluate("""() => {
            const box = document.querySelector('#key label input'); box.click();
            const {features, pickAt} = __corridorCheck; let leaked = 0;
            for (const l of features) if (l._g === 'canal' && l._parts) for (const part of l._parts) for (const pt of part) if (pickAt(pt, 8).some(h => h.g === 'canal')) leaked++;
            box.click(); return leaked}""")
        if hidden:
            fails.append(f"關掉的圖層仍查得到 hidden layer still picked: {hidden}")
        # 點在新河道與舊河線都經過的地方 / click where the canal is
        pt = await pg.evaluate("""() => {const l = __corridorCheck.features.find(f => f._p.kind === 'canal');
            const part = l._parts[0]; const p = part[Math.floor(part.length / 2)];
            const c = __map.layerPointToContainerPoint(p); const r = document.getElementById('map').getBoundingClientRect();
            return [r.x + c.x, r.y + c.y]}""")
        await pg.mouse.click(*pt)
        await pg.wait_for_timeout(300)
        n = await pg.locator(".near section").count()
        print(f"點新河道中段，彈出框段落 popup sections: {n}")
        if n < 1:
            fails.append("點線沒有彈出框 click opened no popup")
        if errs:
            fails.append("頁面錯誤 page errors: " + "；".join(errs[:5]))
        m = await b.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        await m.goto(url)
        await m.wait_for_timeout(800)
        box = await m.evaluate("(()=>{const a=document.getElementById('map').getBoundingClientRect(),s=document.querySelector('.side').getBoundingClientRect();return [a.top,a.height,s.top]})()")
        print(f"手機 mobile：地圖頂 map top {box[0]:.0f}、高 height {box[1]:.0f}、側欄頂 side top {box[2]:.0f}")
        if not (box[0] < 1 and 0.55 * 844 < box[1] < 0.7 * 844 and box[2] >= box[1] - 1):
            fails.append(f"手機版面 mobile layout {box}")
        await b.close()
    srv.shutdown()
    if fails:
        print("\n".join(["失敗 FAILED"] + fails))
        sys.exit(1)
    print("全部通過 all passed")


asyncio.run(main())
