"""Проверка сборки Playgama на mock-площадке Bridge: python tools/playgama/check.py dist/playgama [en-US|tr-TR|ru-RU]."""
import http.server, threading, functools, sys
from playwright.sync_api import sync_playwright

root, loc = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'en-US')
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None}), directory=root))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}/index.html'
errs, bad, msgs = [], [], []
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, locale=loc)
    pg = ctx.new_page()
    pg.on('console', lambda m: (m.type == 'error' and errs.append(m.text)) or msgs.append(m.text))
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('response', lambda r: r.status >= 400 and bad.append(f'{r.status} {r.url}'))
    pg.add_init_script("""window.__ready = 0; const t = setInterval(() => { if (!window.bridge?.isInitialized) return; clearInterval(t);
      const pr = Object.getPrototypeOf(bridge.platform), f = pr.sendMessage; // на прототипе: SDK оборачивает методы объекта
      pr.sendMessage = function (m, ...a) { if (m === 'game_ready') window.__ready++; return f.call(this, m, ...a); }; }, 1);""")
    pg.goto(url)
    pg.wait_for_function("!document.documentElement.classList.contains('pg-wait')", timeout=20000)
    pg.wait_for_timeout(800)
    print('площадка:', pg.evaluate('bridge.platform.id'), '| язык площадки:', pg.evaluate('window.STORE_LANG'), '| язык игры:', pg.evaluate('document.documentElement.lang'))
    print('ошибки при запуске:', errs)
    print('game_ready отправлен раз:', pg.evaluate('window.__ready'))
    print('тело видно:', pg.evaluate("getComputedStyle(document.body).visibility"))
    pg.screenshot(path=f'{root}/../pg_{loc}.png')
    # сохранение: пометка в состоянии, запись через 3 с в bridge.storage, перезагрузка
    pg.evaluate("s.pgMark = 42; save()")
    pg.wait_for_timeout(3500)
    print('в bridge.storage:', pg.evaluate("bridge.storage.get(['naeril-save']).then(([d]) => !!d && (typeof d === 'string' ? JSON.parse(d) : d).pgMark)"))
    print('ключ игры в localStorage напрямую:', pg.evaluate("Object.keys(localStorage).join(',')"))
    pg.reload()
    pg.wait_for_function("!document.documentElement.classList.contains('pg-wait')", timeout=20000)
    print('после перезагрузки s.pgMark =', pg.evaluate('s.pgMark'))
    for _ in range(5): pg.evaluate('CG.between()')
    pg.wait_for_timeout(500)
    pg.mouse.click(195, 700); pg.wait_for_timeout(2000)
    print('эффекты:', len(pg.evaluate('Object.keys(buf)')), '| музыка играет:', pg.evaluate('!!music && !music.paused'))
    pg.evaluate("background(true, 'platform')"); pg.wait_for_timeout(300)
    print('пауза площадки – музыка стоит:', pg.evaluate('music.paused'))
    pg.evaluate("background(false, 'platform')")
    b.close()
print('консоль:', errs or 'чисто'); print('404:', bad or 'нет')
srv.shutdown()
