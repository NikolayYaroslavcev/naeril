# Реплики по касанию предметов деревни: у каждой реплики есть картинка на сцене, касание показывает облачко.
# Запуск: PYTHONUTF8=1 python check/pokes.py <папка для снимка>
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; errors = []
PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(PAGE); pg.click("#start")
    report = pg.evaluate("""() => {
      const out = [];
      CHAPTERS.forEach((c, ch) => { useChapter(ch);
        PLACES.forEach((_, pl) => {
          const seen = new Set();
          for (let v = 0; v < 3; v++) for (const extra of [[], ERRANDS.map((e) => e.id)]) {
            const look = {}; QUESTS.forEach((q) => look[q.id] = Math.min(v, q.options.length - 1));
            (drawPlace(pl, look, extra).match(/img\\/[a-z0-9_]+(?=\\.webp)/g) || []).forEach((h) => seen.add(h.slice(4)));
            const none = {}; (drawPlace(pl, none, extra).match(/img\\/[a-z0-9_]+(?=\\.webp)/g) || []).forEach((h) => seen.add(h.slice(4)));
          }
          const keys = Object.keys((c.pokes || [])[pl] || {});
          const stems = [...seen].filter((s) => !/^(bridge|tea|glade|mills|bakery|nest|market|foundry)(_tall)?$/.test(s) && s !== 'moh');
          const has = (s) => keys.includes(s) || keys.includes(s.replace(/\\d+$/, ''));
          out.push({ ch, pl, dead: keys.filter((k) => !stems.some((s) => s === k || s.replace(/\\d+$/, '') === k)), silent: stems.filter((s) => !has(s)) });
        });
      });
      useChapter(0); return out;
    }""")
    for r in report: print(r)
    dead = [r for r in report if r["dead"]]
    # Живое касание: глава 1, всё построено, касание моста.
    pg.evaluate("QUESTS.forEach(q=>s.done[q.id]=0);s.queue=[];save();showVillage();$('places').style.scrollBehavior='auto';$('places').scrollLeft=0"); pg.wait_for_timeout(600)
    def tap():  # по низу рисунка моста: середина рамки пустая и накрыта перилами
        x, y = pg.evaluate("""() => { const im = document.querySelector('#places > div image[href*="deck"]'); const r = im.getBoundingClientRect();
          const n = natOf(im.getAttribute('href')); const h = Math.min(r.width / n.naturalWidth, r.height / n.naturalHeight) * n.naturalHeight;
          return [r.left + r.width / 2, r.bottom - h * 0.2]; }""")
        pg.mouse.click(x, y); pg.wait_for_timeout(400)
    tap()
    text = pg.inner_text("#places .say") if pg.is_visible("#places .say") else None
    pg.screenshot(path=f"{OUT}/pokes.png"); tap()
    text2 = pg.inner_text("#places .say") if pg.is_visible("#places .say") else None
    print("say:", text, "| again:", text2, "| count:", pg.locator("#places .say").count())
    print("dead keys:", dead, "errors:", errors); b.close()
    sys.exit(1 if dead or errors or not text or text == text2 else 0)
