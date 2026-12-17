"""Сборка для Яндекс Игр с поддельным SDK: Game Ready после загрузки, касания до него не проходят, пауза площадки глушит звук,
ролик даёт +5 ходов только за просмотр, ошибка ролика – без награды, отметки игры, нет контекстного меню и отчёта.
Сначала python tools/yandex/build.py, потом: PYTHONUTF8=1 python tools/yandex/check.py <папка для снимков>"""
import functools
import http.server
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = sys.argv[1]
DIST = Path(__file__).resolve().parents[2] / "dist" / "yandex"
MOCK = Path(__file__).with_name("mock-sdk.js").read_text(encoding="utf-8")
# Аудит на 93 пункта (навык yandex-games-dev): с ключом --audit проверка кладётся сразу за SDK и в конце печатает свой отчёт.
CHECKER = Path(__file__).resolve().parents[2] / ".claude/skills/yandex-games-dev/vendor/yandex-games-debug-checker/debugcheck.js"
AUDIT = "--audit" in sys.argv
if AUDIT: MOCK += "\n" + CHECKER.read_text(encoding="utf-8")
bad, errors = [], []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
handler = functools.partial(Quiet, directory=str(DIST))
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.route("**/sdk.js", lambda r: r.fulfill(content_type="text/javascript", body=MOCK))
    pg.goto(f"http://127.0.0.1:{srv.server_port}/index.html", wait_until="domcontentloaded")  # до load: SDK ждёт загрузки, касания ещё закрыты
    if pg.evaluate("document.documentElement.classList.contains('ya-wait')") is not True: bad.append("касания открыты до SDK")
    pg.wait_for_load_state()
    # Заставка не тратится под загрузкой площадки: появляется только после Game Ready
    if pg.evaluate("!!document.getElementById('splash')"): bad.append("заставка до Game Ready (игрок её не увидит)")
    pg.wait_for_function("__ya.calls.includes('ready')", timeout=10000)
    try: pg.wait_for_selector("#splash", state="attached", timeout=2000)
    except Exception: bad.append("нет заставки после Game Ready")
    calls = pg.evaluate("__ya.calls")
    print("старт:", calls)
    if calls[:2] != ["lang", "ready"]: bad.append(("порядок старта", calls))
    if pg.evaluate("document.documentElement.classList.contains('ya-wait')"): bad.append("касания закрыты после Game Ready")
    if not pg.evaluate("typeof YA === 'object' && ADS"): bad.append("ролики не включились")

    # Пауза площадки (реклама на старте, другая вкладка) и снятие
    pg.evaluate("__ya.on.game_api_pause()")
    if not pg.evaluate("holds.has('platform')"): bad.append("пауза площадки не глушит")
    pg.evaluate("__ya.on.game_api_resume()")
    if pg.evaluate("holds.size"): bad.append("после паузы звук не вернулся")

    # Контекстное меню и отчёт
    if not pg.evaluate("!document.body.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))"): bad.append("контекстное меню")
    pg.click("#start"); pg.wait_for_timeout(400)
    pg.evaluate("__ya.on.game_api_pause(); __ya.on.game_api_resume()")
    if pg.evaluate("!!document.getElementById('splash')"): bad.append("заставка повторилась после касания игрока")
    pg.evaluate("s.level = 0; startLevel()"); pg.wait_for_timeout(500)
    if pg.evaluate("__ya.calls.at(-1)") != "start": bad.append("нет GameplayAPI.start на уровне")

    def lose():
        pg.evaluate("g.moves = 0; finish()"); pg.wait_for_timeout(400)
        if pg.evaluate("__ya.calls.at(-1)") != "stop": bad.append("нет GameplayAPI.stop на итоге")
        return pg.evaluate("g.moves")

    # Ролик не показался: награды нет, кнопку можно нажать снова
    lose(); pg.evaluate("__ya.mode = 'error'")
    text0 = pg.inner_text("#extra"); print("кнопка:", text0)
    if "ролик" not in text0.lower(): bad.append(("кнопка не говорит про ролик", text0))
    pg.click("#extra"); pg.wait_for_timeout(100)
    if not pg.evaluate("holds.has('ad')"): bad.append("звук не заглушён на ролик")
    pg.wait_for_timeout(600)
    print("после ошибки:", pg.inner_text("#extra"), "ходов", pg.evaluate("g.moves"))
    if pg.evaluate("g.moves") != 0 or pg.is_hidden("#result"): bad.append("награда без просмотра")
    if pg.is_disabled("#extra"): bad.append("кнопка не вернулась после ошибки")
    pg.screenshot(path=f"{OUT}/ya_ad_error.png")

    # Ролик досмотрен: +5 ходов, игра снова идёт, звук вернулся
    pg.evaluate("__ya.mode = 'reward'"); pg.click("#extra"); pg.wait_for_timeout(800)
    print("после ролика: ходов", pg.evaluate("g.moves"), pg.evaluate("__ya.calls.slice(-3)"))
    if pg.evaluate("g.moves") != 5: bad.append("нет +5 ходов за ролик")
    if pg.evaluate("__ya.calls.at(-1)") != "start": bad.append("нет GameplayAPI.start после ролика")
    if pg.evaluate("holds.size"): bad.append("после ролика тишина осталась")
    pg.screenshot(path=f"{OUT}/ya_after_ad.png")

    # Выход в деревню: игра остановлена; отчёта в меню нет
    pg.evaluate("leaveLevel()"); pg.wait_for_timeout(300)
    if pg.evaluate("__ya.calls.at(-1)") != "stop": bad.append("нет GameplayAPI.stop при выходе")
    pg.evaluate("showTitle?.()") if pg.evaluate("typeof showTitle === 'function'") else None
    if pg.evaluate("!document.getElementById('report').hidden"): bad.append("кнопка отчёта видна")
    # Язык площадки: турецкий (tr) – турецкий, немецкий (de) – английский, белорусский (be) – остаётся русской.
    for code, want in [("be", "ru"), ("tr", "tr"), ("de", "en")]:  # английский последним: на нём идёт аудит
        pg.goto(f"http://127.0.0.1:{srv.server_port}/index.html?yalang={code}")
        pg.wait_for_function("__ya.calls.includes('ready')", timeout=10000)
        got = pg.evaluate("[LANG, document.documentElement.lang, document.getElementById('start').textContent.trim()]")
        print(f"язык площадки {code}:", got)
        if got[0] != want: bad.append(("язык", code, got))
    if AUDIT:
        pg.evaluate("YGDebugChecker.refresh()")
        pg.wait_for_selector(".dc-body .dc-sum", timeout=30000); pg.wait_for_timeout(1500)
        Path(OUT, "audit.txt").write_text(pg.inner_text(".dc-body"), encoding="utf-8")
        pg.screenshot(path=f"{OUT}/audit.png")
        print("аудит:", Path(OUT, "audit.txt"), "мелкие кнопки:", pg.evaluate("window.__dbg?.RT?._smallButtons || []"))
    b.close()
srv.shutdown()
print("bad:", bad, "errors:", errors)
sys.exit(1 if bad or errors else 0)
