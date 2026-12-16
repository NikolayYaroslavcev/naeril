"""Все просьбы жителей (квесты и поручения) в пергаменте деревни с двумя кнопками – задание и уровень – влезают без прокрутки на 406×904 с отступами телефона, 390×844, 360×640, 320×568. Запуск: PYTHONUTF8=1 python check/asks.py"""
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    worst = []
    for w, h, inset in ((406, 904, 1), (390, 844, 0), (360, 640, 0), (320, 568, 0)):
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto("file:///D:/MIE/poka-pomnyat/match3/index.html"); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(2000)
        if inset: pg.add_style_tag(content="main { padding-top: 41px !important; padding-bottom: 26px !important; }")
        res = pg.evaluate("""async () => { const out = [];
          for (let ch = 0; ch < CHAPTERS.length; ch++) {
            if (!CHAPTERS[ch].quests || ch === 4) continue;
            s.queue=[]; s.mossTold=true; s.prolog=true; s.chapter=ch; useChapter(ch); s.done={}; s.level=1; s.sparks=1; showVillage(0);
            await new Promise(r => setTimeout(r, 300));
            const t = document.querySelector('#text');
            const texts = [...QUESTS.map(q => q.text), ...((VILLAGE.errands || []).map(e => e.text))].filter(Boolean);
            for (const x of texts) { t.textContent = x; fitText(t); const over = t.scrollHeight - t.clientHeight; if (over > 1) out.push([ch, over, x.slice(0, 50)]); }
            const btn = document.querySelector('#book').getBoundingClientRect().bottom;
            if (btn > innerHeight) out.push([ch, 'ряд за краем', btn]);
          } return out; }""")
        print(w, h, "телефон" if inset else "", "не влезло:", len(res))
        for r in res: print("   ", r)
        worst += res
    b.close()
    sys.exit(1 if worst else 0)
