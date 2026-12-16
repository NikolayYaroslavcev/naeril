# Спутники под полем на тропе 3: видны, кольца заряжаются, все четыре способности работают и не тратят ход, ряд влезает на экран.
# Запуск: PYTHONUTF8=1 python check/team.py <папка для снимков>
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; errors = []; bad = []
PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()
center = lambda bb: (bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(390, 844), (320, 568)]:
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(PAGE); pg.evaluate("localStorage.clear()"); pg.reload(); pg.click("#start")
        pg.evaluate("s.queue=[];s.chapter=2;useChapter(2);s.inForest=true;s.trailOf=2;s.trail=0;save();startLevel()"); pg.wait_for_timeout(1200)
        if not pg.is_visible("#team"): bad.append((w, "нет спутников")); pg.close(); continue
        bottom = pg.evaluate("document.getElementById('team').getBoundingClientRect().bottom")
        if bottom > h: bad.append((w, "ряд ниже экрана", bottom))
        pg.evaluate("g.got={лист:12,капля:12,ягода:12,огонёк:12};team()")
        moves = pg.evaluate("g.moves"); fog = pg.evaluate("g.fog.length")
        pg.click("[data-who=Дарен]", force=True); pg.wait_for_timeout(900)
        if pg.evaluate("g.fog.length") != fog - 3: bad.append((w, "Дарен", fog, pg.evaluate("g.fog.length")))
        pg.click("[data-who=Шанти]", force=True); pg.wait_for_timeout(900)
        if not pg.evaluate("g.cells.some(c=>c.kind==='бомба')"): bad.append((w, "Шанти"))
        pg.click("[data-who=Ведан]", force=True); pg.wait_for_timeout(500)
        if not pg.locator("#board .paw").count(): bad.append((w, "Ведан"))
        pg.screenshot(path=f"{OUT}/team_{w}.png")
        pg.evaluate("g.cells[45]=piece('голем');paint({type:'clear',cells:g.cells,fog:g.fog,goals:g.goals,moves:g.moves})"); pg.wait_for_timeout(300)
        pg.click("[data-who=Горн]", force=True)
        bb = pg.locator("#board").bounding_box(); cell = bb["width"] / 7
        pg.mouse.click(bb["x"] + cell * (45 % 7 + 0.5), bb["y"] + cell * (45 // 7 + 0.5)); pg.wait_for_timeout(900)
        if pg.evaluate("g.cells[45].kind") != "голем1": bad.append((w, "Горн", pg.evaluate("g.cells[45].kind")))
        if pg.evaluate("g.moves") != moves: bad.append((w, "ход потрачен"))
        if pg.locator("#team .ready").count(): bad.append((w, "кольца не опустели"))
        # Перетаскивание: Шанти на клетку 10 – находка там; Дарена на Ведана – общий приём, оба кольца пустые
        drag = lambda sel, x, y: (pg.mouse.move(*center(pg.locator(sel).bounding_box())), pg.mouse.down(), pg.mouse.move(x, y, steps=10), pg.mouse.up(), pg.wait_for_timeout(1000))
        pg.evaluate("g.got={лист:24,капля:24,ягода:24,огонёк:24};team()")
        drag("[data-who=Шанти]", bb["x"] + cell * (10 % 7 + 0.5), bb["y"] + cell * (10 // 7 + 0.5))
        kind = pg.evaluate("g.cells[10].kind")
        if kind not in ("бомба", "ракета-", "ракета|"): bad.append((w, "Шанти на клетку", kind))
        fog = pg.evaluate("g.fog.length")
        drag("[data-who=Дарен]", *center(pg.locator("[data-who=Ведан]").bounding_box()))
        if pg.evaluate("charge(g,'Дарен')+charge(g,'Ведан')") != 0 or pg.evaluate("g.fog.length") >= fog: bad.append((w, "пара", fog, pg.evaluate("g.fog.length")))
        pg.screenshot(path=f"{OUT}/team_pair_{w}.png")
        print(w, "низ ряда", round(bottom), "ходов", moves, "->", pg.evaluate("g.moves"))
        pg.close()
    print("bad:", bad, "errors:", errors); b.close()
    sys.exit(1 if bad or errors else 0)
