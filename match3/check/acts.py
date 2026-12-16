# Действия руками после квеста: огоньки, удержание, перетаскивание. Проходит каждое как игрок и проверяет, что квест закрылся.
# Запуск: PYTHONUTF8=1 python check/acts.py <папка для снимков>
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; errors = []; bad = []
PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()
CASES = [(0, 'lights', 'taps'), (0, 'tree', 'hold'), (1, 'oven', 'hold'), (2, 'forge', 'hold'), (2, 'lanterns', 'taps'), (2, 'tower', 'drag'), (3, 'lilies', 'taps'), (3, 'hearth', 'hold')]
center = lambda bb: (bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(PAGE); pg.click("#start")
    for ch, qid, kind in CASES:
        pg.evaluate(f"""() => {{ s.chapter = {ch}; useChapter({ch}); s.queue = []; s.sparks = 5;
          QUESTS.forEach((q) => {{ if (q.id === '{qid}') delete s.done[q.id]; else s.done[q.id] = 0; }});
          save(); showVillage(QUESTS.find((q) => q.id === '{qid}').place); chooser('{qid}'); }}""")
        pg.wait_for_timeout(500)
        pg.locator(".options button").first.click(); pg.click("#ok"); pg.click("#skipwipe"); pg.wait_for_timeout(800)
        if not pg.locator("#places .act").count(): bad.append((qid, "нет шага")); continue
        if kind == "taps":
            sparks = pg.locator("#places .act .spark")
            n = sparks.count()
            for i in range(n): pg.mouse.click(*center(sparks.nth(i).bounding_box())); pg.wait_for_timeout(150)
            if n < 2: bad.append((qid, f"огоньков {n}"))
        elif kind == "hold":
            x, y = center(pg.locator("#places .act").bounding_box())
            pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(700)
            pg.screenshot(path=f"{OUT}/act_{qid}.png"); pg.wait_for_timeout(1300); pg.mouse.up()
        else:
            pg.screenshot(path=f"{OUT}/act_{qid}.png")
            sx, sy = center(pg.locator("#places .act .token").bounding_box())
            gx, gy = center(pg.locator("#places .act .goal").bounding_box())
            pg.mouse.move(sx, sy); pg.mouse.down(); pg.mouse.move(gx, gy, steps=12); pg.mouse.up()
        if kind == "taps": pg.screenshot(path=f"{OUT}/act_{qid}.png")
        pg.wait_for_timeout(1300)
        left = pg.locator("#places .act").count()
        done = pg.evaluate(f"s.done['{qid}'] !== undefined")
        print(qid, kind, "шаг закрыт" if not left else "ШАГ ВИСИТ", "квест есть" if done else "КВЕСТА НЕТ")
        if left or not done: bad.append((qid, "не закрылся"))
    print("bad:", bad, "errors:", errors); b.close()
    sys.exit(1 if bad or errors else 0)
