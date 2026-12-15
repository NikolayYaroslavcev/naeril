"""save.py backup | restore: сохранить прогресс игрока с телефона в out/save.json или вернуть его (с перезагрузкой игры).
Перед прыжками по игре через отладчик всегда backup, в конце restore."""
import json, os, sys
from playwright.sync_api import sync_playwright
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "save.json")
with sync_playwright() as p:
    pg = p.chromium.connect_over_cdp("http://localhost:9222").contexts[0].pages[0]
    if sys.argv[1] == "backup":
        v = pg.evaluate("localStorage.getItem('poka-pomnyat-match3')")
        if os.path.exists(F): sys.exit("out/save.json уже есть: сначала restore или удалите его вручную")
        json.dump(v, open(F, "w", encoding="utf8")); print("сохранено", len(v or ""))
    else:
        pg.evaluate("v=>{localStorage.setItem('poka-pomnyat-match3',v);location.reload()}", json.load(open(F, encoding="utf8")))
        pg.wait_for_timeout(2500); print("вернул: уровень, искры, записей", pg.evaluate("[s.level,s.sparks,s.log.length]")); os.replace(F, F + ".restored")
