import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
from standin import failed  # картинки с заглушкой не считаются ошибкой
OUT = sys.argv[1]; errors = []; shots = []
PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()  # игра рядом с проверкой, в любой копии папки
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(390, 844), (320, 568)]:
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.on("pageerror", lambda e: errors.append(str(e))); pg.on("requestfailed", failed(errors))
        pg.goto(PAGE); pg.wait_for_timeout(500)
        pg.evaluate("QUESTS.forEach(q=>s.done[q.id]=0);s.level=13;s.sparks=0;s.queue=[];s.log=[[0,'x']];save()"); pg.click("#start")
        pg.click("#forest"); bad = []; n = 0
        def fit(tag):
            if pg.evaluate("(()=>{const t=document.querySelector('#text');return t.scrollHeight>t.clientHeight+1||document.documentElement.scrollHeight>innerHeight})()"): bad.append(tag + ": " + pg.inner_text("#text")[:40])
        while True:
            while pg.is_visible("#next"): fit("talk"); pg.click("#next")
            i = pg.evaluate("s.trail"); fit(f"stop{i}"); pg.wait_for_timeout(150)
            if w == 390 and i in (0, 1, 3, 5, 7): f = f"{OUT}/fo{i}.png"; pg.screenshot(path=f); shots.append(f)
            if w == 320 and i == 3: f = f"{OUT}/fo_s.png"; pg.screenshot(path=f); shots.append(f)
            if pg.is_visible("#enter"): break
            if pg.locator(".choice").count(): pg.locator(".choice").nth(n % 2).click(); n += 1; pg.click("#skipact"); pg.wait_for_timeout(600); i == 3 and w == 390 and (pg.wait_for_timeout(200), pg.screenshot(path=f"{OUT}/fo_h.png"), shots.append(f"{OUT}/fo_h.png")); continue
            if i == 2:  # назад в деревню, перезагрузка и возврат
                pg.click("#back"); pg.reload(); pg.click("#start"); assert pg.inner_text("#where") == "Лунный Брод"; pg.click("#forest"); assert pg.evaluate("s.trail") == 2
            pg.click("#go"); pg.wait_for_timeout(200)
            if i == 2 and w == 390:
                f = f"{OUT}/fo_l.png"; pg.screenshot(path=f); shots.append(f)
                pg.evaluate("g.moves=0;finish()"); pg.click("#again"); pg.wait_for_timeout(200); assert pg.evaluate("s.gift"), "подарок пропал"
            pg.evaluate("for(const k in g.goals)g.goals[k]=0;finish()"); assert "Идти дальше" in pg.inner_text("#home"); pg.click("#home")
        pg.click("#enter"); pg.click("#enter")  # конец тропы, затем вход с карты края
        print(w, "bad", bad, "|", pg.inner_text("#text")[:40], "| trail", pg.evaluate("s.trail"), "level", pg.evaluate("s.level"), "sparks", pg.evaluate("s.sparks"))
        print(pg.evaluate("s.log.map(x=>x[1]).join('; ')")[-600:])
    print("errors", errors); b.close()
o = Image.new("RGB", (400 * len(shots), 844), "white")
for i, f in enumerate(shots): o.paste(Image.open(f).convert("RGB"), (i * 400, 0))
o.resize((o.width * 2 // 3, o.height * 2 // 3)).save(f"{OUT}/forest.png")
