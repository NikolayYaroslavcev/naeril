# «Книга пути»: кнопка в деревне, письмо дня с подарком, вкладки, влезает ли на узком экране.
# Запуск: PYTHONUTF8=1 python check/book.py <папка для снимков>
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; errors = []; bad = []
PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()
fits = "(() => { const p = document.getElementById('panel'); return p.scrollHeight <= p.clientHeight + 1; })()"
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(320, 568), (390, 844)]:
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(PAGE); pg.evaluate("localStorage.clear()"); pg.reload(); pg.click("#start")
        pg.evaluate("QUESTS.forEach(q=>s.done[q.id]=0);s.queue=[];s.chapter=1;useChapter(1);s.inForest=false;save();showVillage()"); pg.wait_for_timeout(400)
        label = pg.inner_text("#book")
        if "✦" not in label: bad.append((w, "нет метки письма", label))
        if not pg.evaluate(fits): bad.append((w, "главный экран не влез"))
        pg.screenshot(path=f"{OUT}/book_home_{w}.png")
        pg.click("#book"); pg.click("#open"); pg.wait_for_timeout(300)
        if pg.locator("#list.book .quest").count() != 1: bad.append((w, "письмо не легло"))
        if not pg.evaluate("!!s.mailGift"): bad.append((w, "нет подарка"))
        pg.screenshot(path=f"{OUT}/book_mail_{w}.png")
        pg.click("[data-tab=fyr]"); n_fyr = pg.locator("#list.book .quest").count()
        pg.click("[data-tab=beasts]"); n_beasts = pg.locator("#list.book .quest").count()
        pg.screenshot(path=f"{OUT}/book_beasts_{w}.png")
        print(w, "фыр", n_fyr, "существа", n_beasts)
        if n_fyr < 2 or n_beasts != 3: bad.append((w, "вкладки", n_fyr, n_beasts))
        pg.click("#back"); pg.wait_for_timeout(200)
        if "✦" in pg.inner_text("#book"): bad.append((w, "второе письмо в тот же день"))
        pg.evaluate("s.level=0;startLevel()"); pg.wait_for_timeout(300)
        if pg.evaluate("g.cells.filter(c=>c.kind==='светлячок').length") < 1: bad.append((w, "подарок не на поле"))
        pg.close()
    print("bad:", bad, "errors:", errors); b.close()
    sys.exit(1 if bad or errors else 0)
