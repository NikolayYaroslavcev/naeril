"""Ролик за награду в сборке Playgama: площадка-заглушка отвечает состояниями ролика.
PYTHONUTF8=1 python tools/playgama/ads.py dist/playgama (после build.py)"""
import http.server, threading, functools, sys
from playwright.sync_api import sync_playwright

root = sys.argv[1]
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(type('Q', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: None}), directory=root))
threading.Thread(target=srv.serve_forever, daemon=True).start()
FAKE = """window.__seq = ['loading', 'opened', 'rewarded', 'closed'];
let real;
Object.defineProperty(window, 'bridge', { configurable: true, get: () => real, set(v) {
  real = v; const init = v.initialize.bind(v);
  v.initialize = (...x) => init(...x).then((r) => { const a = v.advertisement;
    Object.defineProperty(a, 'isRewardedSupported', { configurable: true, get: () => true });
    if (window.__p) return r; window.__p = 1; const P = Object.getPrototypeOf(a), on0 = P.on; let h = null;
    P.on = function (ev, f) { if (ev === v.EVENT_NAME.REWARDED_STATE_CHANGED) h = f; else return on0.call(this, ev, f); };
    P.showRewarded = (place) => { window.__place = place; __seq.forEach((s, i) => setTimeout(() => h(s), 100 * (i + 1))); };
    return r; });
} });"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(FAKE)
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html')
    pg.wait_for_function("!document.documentElement.classList.contains('pg-wait')", timeout=20000)
    print('ADS:', pg.evaluate('ADS'))
    def run(seq):
        pg.evaluate(f"""window.__seq = {seq}; window.__got = 0; window.__mute = [];
          document.getElementById('tbtn')?.remove();
          const btn = document.createElement('button'); btn.id = 'tbtn'; btn.textContent = 'ролик'; document.body.append(btn);
          rewarded(btn, () => {{ __got++; __mute.push(holds.has('ad')); }});""")
        pg.wait_for_timeout(800)
        print(seq, '-> grant:', pg.evaluate('__got'), '| muted at grant:', pg.evaluate('__mute'),
              '| btn disabled:', pg.evaluate("tbtn.disabled"), '| btn text:', pg.evaluate("tbtn.textContent"),
              '| muted after:', pg.evaluate("holds.has('ad')"), '| place:', pg.evaluate('__place'))
    run("['loading','opened','rewarded','closed']")
    run("['loading','failed']")
    run("['loading','opened','closed']")
    print('errors:', errs)
    b.close()
