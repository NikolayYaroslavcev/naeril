"""ev.py 'выражение JS': выполнить в игре на телефоне (нужен conn.sh) и напечатать результат. Видны s (сохранение), g (поле), все функции index.html."""
import json, sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    try: pg = p.chromium.connect_over_cdp("http://localhost:9222").contexts[0].pages[0]
    except Exception: sys.exit("нет связи с отладчиком: запустите conn.sh")
    print(json.dumps(pg.evaluate(sys.argv[1]), ensure_ascii=False, indent=1)[:6000])
