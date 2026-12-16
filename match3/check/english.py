# Английский интерфейс: экраны, которых нет в check/lines.py en (книга, Мох, карта края, тропа, уровень, итоги, меню),
# и на каждом – ни одной русской буквы на экране. Запуск: PYTHONUTF8=1 python check/english.py <папка для снимков>
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; errors = []; left = {}
PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri() + "?lang=en"
# Русский текст, видимый на экране (текст и подписи), после перевода.
SEEN = """() => { trNode(document.body); const out = new Set();
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) { const e = n.parentElement; if (!e || e.closest('[hidden],dialog:not([open]),textarea,script,style')) continue;
    if (/[а-яё]/i.test(n.data)) out.add(n.data.trim()); }
  document.querySelectorAll('[alt],[title],[aria-label]').forEach((e) => ['alt', 'title', 'aria-label'].forEach((a) => { const v = e.getAttribute(a); if (v && /[а-яё]/i.test(v)) out.add(v); }));
  return [...out]; }"""
STEPS = [
    ("title", None),
    ("village", "document.getElementById('start').click()"),
    ("quests", "s.sparks = 99; home(); document.getElementById('more')?.click()"),
    ("book_mail", "s.level = 3; bookScreen('mail')"),
    ("book_fyr", "bookScreen('fyr')"),
    ("book_beasts", "bookScreen('beasts')"),
    ("moss", "mossScreen()"),
    ("level", "s.level = 0; startLevel()"),
    ("lose", "g.moves = 0; finish()"),
    ("win", "leaveLevel(); s.level = 0; startLevel(); g.goals = {}; finish()"),
    ("streak", "leaveLevel(); s.streak = 2; startLevel(); g.goals = {}; finish()"),  # итог с серией побед: абзац из нескольких записей словаря
    ("trail", "leaveLevel(); s.inForest = true; s.trailOf = 0; s.trail = 0; showForest()"),
    ("world", "s.inForest = false; useChapter(2); s.chapter = 2; worldScreen()"),
]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(PAGE); pg.wait_for_timeout(600)
    for name, js in STEPS:
        if js:
            try: pg.evaluate(js)
            except Exception as e: errors.append(f"{name}: {str(e)[:120]}"); continue
            pg.wait_for_timeout(500)
        rest = pg.evaluate(SEEN)
        if rest: left[name] = rest
        pg.screenshot(path=f"{OUT}/en_{name}.png")
    miss = pg.evaluate("[...I18N_MISS]")
    b.close()
for k, v in left.items(): print(k, "– на экране по-русски:", *v[:15], sep="\n    ")
print("всего без перевода за обход:", len(miss), "| errors:", errors)
sys.exit(1 if left or errors else 0)
