"""互動地圖截圖：桌機、桌機深色模式、手機，以及放大到小數縮放層級看圖磚接縫。
Screenshots of the map page: desktop, desktop dark mode, phone, and a fractional zoom close-up to check tile seams.

python3 tools/checks/make_page_screenshots.py

輸出 Output：figures/頁面截圖/*.png
"""
import asyncio, functools, http.server, pathlib, threading
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "figures/頁面截圖"
SHOTS = [  # 檔名, 視窗, 深色, 年份, 視角（None＝預設全圖）
    ("桌機_1945美軍市街圖", (1280, 800), False, 1945, None),
    ("桌機深色模式_1989經建版", (1280, 800), True, 1989, None),
    ("手機_1945美軍市街圖", (390, 844), False, 1945, None),
    ("圖磚接縫檢查_小數縮放17點5_1942日治地形圖", (1280, 800), False, 1942, (22.6330, 120.2990, 17.5)),
    ("點選附近查詢_新河道與舊河線交會處_1955", (1280, 800), False, 1955, (22.6300, 120.3170, 16.5)),
]
# 這張要點在新河道上，開出附近查詢的彈出框 / for this one, click on the canal to open the nearby-query popup
CLICK = {"點選附近查詢_新河道與舊河線交會處_1955"}
CLICK_JS = """() => {const l = __corridorCheck.features.find(f => f._p.kind === 'canal');
  const pt = __map.latLngToContainerPoint([22.6300, 120.3170]); let best = null, bd = 1e9;
  for (const part of l._parts) for (const p of part) {const c = __map.layerPointToContainerPoint(p); const d = c.distanceTo(pt); if (d < bd) {bd = d; best = c}}
  const r = document.getElementById('map').getBoundingClientRect(); return [r.x + best.x, r.y + best.y]}"""


def serve(root):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(root)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    srv = serve(ROOT / "site")
    url = f"http://127.0.0.1:{srv.server_port}/index.html"
    async with async_playwright() as p:
        try:
            b = await p.chromium.launch()
        except Exception:
            b = await p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        for name, (w, h), dark, year, view in SHOTS:
            phone = w < 600
            pg = await b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2,
                                  color_scheme="dark" if dark else "light", is_mobile=phone, has_touch=phone)
            await pg.goto(url)
            await pg.wait_for_timeout(800)
            await pg.evaluate(f"__corridorCheck.showYear({year})")
            if view:
                await pg.evaluate(f"__map.setView([{view[0]},{view[1]}],{view[2]},{{animate:false}})")
            await pg.wait_for_timeout(1500)
            if name in CLICK:
                await pg.mouse.click(*(await pg.evaluate(CLICK_JS)))
                await pg.wait_for_timeout(400)
            f = OUT / f"{name}.png"
            await pg.screenshot(path=str(f), full_page=phone)
            print(f.relative_to(ROOT))
            await pg.close()
        await b.close()
    srv.shutdown()


asyncio.run(main())
