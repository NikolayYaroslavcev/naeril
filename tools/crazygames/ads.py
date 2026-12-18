"""Реклама в сборке CrazyGames с SDK-заглушкой: PYTHONUTF8=1 python tools/crazygames/ads.py dist/crazygames (после build.py)"""
import http.server, threading, functools, sys
from playwright.sync_api import sync_playwright

root = sys.argv[1]
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None}), directory=root))
threading.Thread(target=srv.serve_forever, daemon=True).start()
FAKE = """window.__mode = 'ok'; window.__asked = [];
const store = {};
window.CrazyGames = { SDK: {
  init: () => Promise.resolve(), environment: 'local',
  data: { getItem: (k) => store[k] ?? null, setItem: (k, v) => { store[k] = v; }, removeItem: (k) => { delete store[k]; } },
  user: { systemInfo: { locale: 'ru-RU' } },
  game: { gameplayStart() {}, gameplayStop() {} },
  ad: { requestAd(kind, cb) { __asked.push(kind); setTimeout(() => {
    if (__mode === 'error') return cb.adError({ code: 'unfilled' });
    if (__mode === 'disabled') return cb.adError({ code: 'adsDisabled' });
    cb.adStarted(); setTimeout(() => cb.adFinished(), 200); }, 100); } },
} };"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/crazygames-sdk-v3.js', lambda r: r.fulfill(body='', content_type='text/javascript'))
    pg.add_init_script(FAKE)
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html')
    pg.wait_for_function("!document.documentElement.classList.contains('cg-wait')", timeout=20000)
    print('ADS:', pg.evaluate('ADS'))
    def run(mode):
        pg.evaluate(f"""window.__mode = '{mode}'; window.__got = 0; window.__mute = [];
          document.getElementById('tbtn')?.remove();
          const btn = document.createElement('button'); btn.id = 'tbtn'; btn.textContent = 'ролик'; document.body.append(btn);
          rewarded(btn, () => {{ __got++; __mute.push(holds.has('ad')); }});""")
        pg.wait_for_timeout(600)
        print('rewarded', mode, '-> grant:', pg.evaluate('__got'), '| muted at grant:', pg.evaluate('__mute'),
              '| btn:', pg.evaluate('tbtn.disabled'), pg.evaluate('tbtn.textContent'), '| muted after:', pg.evaluate("holds.has('ad')"))
    run('ok'); run('error')
    # между уровнями: первый возврат без рекламы, второй – midgame; пока идёт запрос, касания заблокированы
    pg.evaluate("__asked = []; __mode = 'ok'; CG.between()")
    print('1st between asked:', pg.evaluate('__asked'), '| blocked:', pg.evaluate("document.documentElement.classList.contains('cg-wait')"))
    pg.evaluate("CG.between()")
    print('2nd between asked:', pg.evaluate('__asked'), '| blocked during:', pg.evaluate("document.documentElement.classList.contains('cg-wait')"))
    pg.wait_for_timeout(600)
    print('after: blocked:', pg.evaluate("document.documentElement.classList.contains('cg-wait')"), '| muted:', pg.evaluate("holds.has('ad')"))
    pg.evaluate("__mode = 'error'; CG.between()"); pg.wait_for_timeout(300)
    print('error between: blocked:', pg.evaluate("document.documentElement.classList.contains('cg-wait')"), '| muted:', pg.evaluate("holds.has('ad')"))
    # Basic Launch: площадка выключила рекламу – награда всё равно есть (подарок Моха), дальше игра без роликов
    run('disabled')
    pg.evaluate("__asked = []; CG.between()")
    print('после adsDisabled: ADS =', pg.evaluate('ADS'), '| between asked:', pg.evaluate('__asked'), '(ждём grant 1, ADS false, [])')
    print('errors:', errs)
    b.close()
