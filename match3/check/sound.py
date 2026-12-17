"""Проверка звука: python snd_check.py ПАПКА_ИГРЫ. Ошибки консоли, загрузка эффектов, музыка по главам, выключение звука."""
import http.server, threading, functools, sys
from playwright.sync_api import sync_playwright

root = sys.argv[1]
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None}), directory=root))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}/index.html'
errs, bad = [], []
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('response', lambda r: r.status >= 400 and bad.append(f'{r.status} {r.url}'))
    pg.goto(url); pg.wait_for_timeout(1500)
    pg.mouse.click(195, 700); pg.wait_for_timeout(2500)
    print('эффекты загружены:', pg.evaluate('Object.keys(buf).sort().join(",")'))
    print('музыка:', pg.evaluate('music && [music.src.split("/").pop(), music.paused, music.playbackRate, music.volume]'))
    for name in ['match', 'boom', 'build', 'bell', 'win', 'lose', 'wind', 'water', 'creak', 'purr', 'rattle', 'wrong', 'swap']:
        pg.evaluate(f'sounds.{name}(3)')
    pg.wait_for_timeout(500)
    print('после всех эффектов ошибок нет' if not errs else 'ОШИБКИ')
    for ch, f in [(2, 'town'), (3, 'marsh'), (4, 'village')]:
        pg.evaluate(f'useChapter({ch})'); pg.mouse.click(5, 5); pg.wait_for_timeout(500)
        print(f'глава {ch + 1}:', pg.evaluate('[music.src.split("/").pop(), music.paused, music.playbackRate]'))
    pg.evaluate('background(true)'); pg.wait_for_timeout(300)
    print('свёрнуто – музыка на паузе:', pg.evaluate('music.paused'), '| контекст:', pg.evaluate('audio.state'))
    pg.evaluate('background(false)'); pg.wait_for_timeout(500)
    print('вернулись – играет:', not pg.evaluate('music.paused'))
    pg.evaluate("document.getElementById('sound').click()"); pg.wait_for_timeout(300)
    print('кнопка звука выкл – музыка на паузе:', pg.evaluate('music.paused'), 'mute', pg.evaluate('s.mute'))
    pg.evaluate("document.getElementById('sound').click()"); pg.wait_for_timeout(500)
    print('кнопка звука вкл – играет:', not pg.evaluate('music.paused'))
    b.close()
print('консоль:', errs or 'чисто'); print('404:', bad or 'нет')
srv.shutdown()
