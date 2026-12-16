# Касания в диалоге: аккорд в башне (реплика «tap:», четыре огонька) и Шанти-капля пружинит от касания.
# Запуск: PYTHONUTF8=1 python check/touch.py <папка для снимков>
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; errors = []; bad = []
PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(PAGE); pg.click("#start")
    # Аккорд: реплики после Скарна, с первой «tap:»
    pg.evaluate("""() => { s.chapter = 4; useChapter(4); const a = LEVELS.at(-1).after(s);
      s.queue = a.slice(a.findIndex((l) => String(l[2]).startsWith('tap:'))); save(); talk(0); }""")
    pg.wait_for_timeout(600)
    sparks = pg.locator("#places .act .spark")
    if sparks.count() != 4: bad.append(("аккорд", f"огоньков {sparks.count()}"))
    pg.screenshot(path=f"{OUT}/chord_0.png")
    for i in range(sparks.count()):
        bb = sparks.nth(i).bounding_box(); pg.mouse.click(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2); pg.wait_for_timeout(150)
    pg.wait_for_timeout(1500)
    text = pg.locator("#text").inner_text()
    print("аккорд ->", text[:40])
    if "Мох поднимает" not in text or pg.locator("#places .act").count(): bad.append(("аккорд", "не дошло до песни"))
    pg.screenshot(path=f"{OUT}/chord_1.png")
    # Шанти пружинит
    pg.evaluate("() => { s.chapter = 2; useChapter(2); s.queue = [['Шанти', 'Мы тут.']]; talk(0); }")
    pg.wait_for_timeout(500)
    bb = pg.locator("#talk img").bounding_box(); pg.mouse.click(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] * .7)
    cls = pg.locator("#talk img").get_attribute("class") or ""
    print("Шанти:", cls)
    if "squish" not in cls: bad.append(("Шанти", "не пружинит"))
    # Привал на тропе: дорогу затянуло, стираем туман пальцем, идём дальше
    pg.evaluate("""() => { s.inForest = true; s.trailOf = 2; s.trail = TRAILS[2].findIndex((t) => t.rest); s.queue = []; save(); showForest(); }""")
    pg.wait_for_timeout(500)
    was = pg.evaluate("s.trail"); pg.click("#go"); pg.wait_for_timeout(400)
    if not pg.locator("canvas.wipe").count(): bad.append(("привал", "нет тумана"))
    else:
        bb = pg.locator("canvas.wipe").bounding_box(); pg.mouse.move(bb["x"] + 5, bb["y"] + 5); pg.mouse.down()
        for row in range(10): pg.mouse.move(bb["x"] + (bb["width"] if row % 2 == 0 else 0), bb["y"] + bb["height"] * (row + .5) / 10, steps=8)
        pg.mouse.up(); pg.wait_for_timeout(1000)
    now = pg.evaluate("s.trail"); print("привал:", was, "->", now)
    if now != was + 1: bad.append(("привал", "не пошли дальше"))
    print("bad:", bad, "errors:", errors); b.close()
    sys.exit(1 if bad or errors else 0)
