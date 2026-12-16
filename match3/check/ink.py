# Письма под пальцем (реплики с меткой «ink:»): доходит до листа, стирает пустую бумагу, проверяет, что лист открылся и диалог идёт дальше.
# Запуск: PYTHONUTF8=1 python check/ink.py <папка для снимков>
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; errors = []; bad = []
PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()
CASES = [(2, 'ink'), (3, 'lullaby'), (4, 'olhletter')]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(PAGE); pg.click("#start")
    for ch, qid in CASES:
        pg.evaluate(f"""() => {{ s.chapter = {ch}; useChapter({ch}); s.queue = []; s.sparks = 5;
          QUESTS.forEach((q) => {{ if (q.id === '{qid}') delete s.done[q.id]; else s.done[q.id] = 0; }});
          save(); showVillage(QUESTS.find((q) => q.id === '{qid}').place); chooser('{qid}'); }}""")
        pg.wait_for_timeout(500)
        pg.locator(".options button").first.click(); pg.click("#ok"); pg.click("#skipwipe"); pg.wait_for_timeout(800)
        if pg.locator("#skipact").count(): pg.click("#skipact"); pg.wait_for_timeout(700)
        for _ in range(20):
            if pg.locator(".letter canvas").count(): break
            pg.click("#next"); pg.wait_for_timeout(250)
        if not pg.locator(".letter canvas").count(): bad.append((qid, "нет листа")); continue
        pg.screenshot(path=f"{OUT}/ink_{qid}_0.png")
        bb = pg.locator(".letter canvas").bounding_box()
        pg.mouse.move(bb["x"] + 5, bb["y"] + 5); pg.mouse.down()
        for row in range(12):
            y = bb["y"] + bb["height"] * (row + .5) / 12
            pg.mouse.move(bb["x"] + (bb["width"] if row % 2 == 0 else 0), y, steps=8)
        pg.mouse.up(); pg.wait_for_timeout(900)
        left = pg.locator(".letter canvas").count()
        nxt = pg.locator("#next").inner_text()
        pg.screenshot(path=f"{OUT}/ink_{qid}_1.png")
        print(qid, "лист открыт" if not left else "ЛИСТ ЗАКРЫТ", nxt)
        if left or nxt != "Дальше": bad.append((qid, "не открылся"))
        pg.click("#next"); pg.wait_for_timeout(300)
        if pg.locator(".letter").count(): bad.append((qid, "лист не убран"))
    print("bad:", bad, "errors:", errors); b.close()
    sys.exit(1 if bad or errors else 0)
