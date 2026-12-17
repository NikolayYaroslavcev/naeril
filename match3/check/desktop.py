# ПК и планшет (Яндекс Игры, п. 1.6.2 и 1.10): колонка растёт с высотой окна, не уже 1:2, без прокрутки и вылезаний; на телефоне как было.
# Запуск: PYTHONUTF8=1 python check/desktop.py <папка для снимков>
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; bad = []; errors = []
PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()
SIZES = [(1600, 900), (1920, 1080), (1280, 600), (1024, 768), (768, 1024), (390, 844), (360, 640)]
MEASURE = """(id) => { const m = document.querySelector('#' + id).getBoundingClientRect();
  const out = [...document.querySelectorAll('#' + id + ' *')].filter(e => { const r = e.getBoundingClientRect();
    return r.width && getComputedStyle(e).position !== 'fixed' && (r.left < m.left - 1 || r.right > m.right + 1); }).map(e => e.id || e.className || e.tagName);
  const se = document.scrollingElement;
  return { w: m.width, h: m.height, scroll: se.scrollHeight > innerHeight + 1 || se.scrollWidth > innerWidth + 1, out: out.slice(0, 3) }; }"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in SIZES:
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(PAGE); pg.wait_for_timeout(300)
        # слово «Наэриль» – по центру окна рамки: отступы считаются от рамки, а не от колонки (16.12.2026 на ПК уезжало вправо)
        gap = pg.evaluate("""async () => { await document.fonts.ready; const h = document.querySelector('#title h1'), cs = getComputedStyle(h);
          const r = h.getBoundingClientRect(), t = h.querySelector('span').getBoundingClientRect();
          return [t.left - r.left - parseFloat(cs.paddingLeft), r.right - parseFloat(cs.paddingRight) - t.right]; }""")
        if min(gap) < 0 or abs(gap[0] - gap[1]) > 2: bad.append((w, h, "title", "название не по центру рамки", [round(g) for g in gap]))
        for name, go in [("title", None), ("village", "#start"), ("level", "s.level=0;startLevel()")]:
            if go == "#start": pg.click(go); pg.wait_for_timeout(400)
            elif go: pg.evaluate(go); pg.wait_for_timeout(500)
            r = pg.evaluate(MEASURE, name)
            ratio = max(r["w"], r["h"]) / min(r["w"], r["h"])
            print(f"{w}x{h} {name}: колонка {r['w']:.0f}x{r['h']:.0f} (1:{ratio:.2f})", "прокрутка" if r["scroll"] else "", r["out"] or "")
            if w > h and ratio > 2: bad.append((w, h, name, "уже 1:2"))
            if r["scroll"]: bad.append((w, h, name, "прокрутка"))
            if r["out"]: bad.append((w, h, name, "вылезает", r["out"]))
            if w < 500 and r["w"] < w - 1: bad.append((w, h, name, "на телефоне не во всю ширину"))
            pg.screenshot(path=f"{OUT}/desk_{w}x{h}_{name}.png")
        pg.close()
    print("bad:", bad, "errors:", errors); b.close()
    sys.exit(1 if bad or errors else 0)
