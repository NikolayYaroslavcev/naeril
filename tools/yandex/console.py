"""Черновик игры в Консоли Яндекс Игр через настоящий Chrome, в который пользователь сам вошёл.
Почему так и какие грабли обходит – docs/выкладка-яндекс.md. Сначала запустить Chrome (PowerShell):
  & "C:/Program Files/Google/Chrome/Application/chrome.exe" --remote-debugging-port=9333 --user-data-dir=C:/Users/sweet/.agent-browser-profiles/yandex-chrome https://games.yandex.ru/console-new/
и открыть в нём черновик игры. Команды (PYTHONUTF8=1 python tools/yandex/console.py ...):
  texts ЯЗЫК_ВКЛАДКИ ru|en|tr      тексты страницы из store/yandex.md, потом «Сохранить»
  up ЯЗЫК_ВКЛАДКИ "ПОДПИСЬ" ФАЙЛ…   загрузить файлы в поле, дождаться каждого, «Сохранить»
  reuse ЯЗЫК_ВКЛАДКИ "ПОДПИСЬ"…    «Использовать значение … черновика» (иконка, обложка без текста), «Сохранить»
  rm ЯЗЫК_ВКЛАДКИ ИМЯ_ФАЙЛА        убрать последнюю загрузку с этим именем (дубль), «Сохранить»
  swap ЯЗЫК_ВКЛАДКИ "ПОДПИСЬ" СТАРОЕ_ИМЯ НОВЫЙ_ФАЙЛ   заменить файл одним сохранением (обязательный минимум не нарушается)
  addlang Турецкий                 добавить язык страницы
  zip ПУТЬ.zip                     заменить сборку, дождаться «Готово»
  list [ЯЗЫК_ВКЛАДКИ]              перезагрузить и показать, что реально сохранено (проверка после каждого шага)
  timeline [ID]                    черновик в чистом профиле: когда заставка, Game Ready, пауза площадки"""
import re, sys, os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
P = sync_playwright().start()
B = P.chromium.connect_over_cdp('http://127.0.0.1:9333')
GID = '676409'  # черновик «Наэриль»
pg = next(x for x in B.contexts[0].pages if 'console-new' in x.url)
pg.set_default_timeout(8000)
# Всегда свежая страница: сервер сам меняет черновик (обработка видео и архива), и старая выдаёт «Черновик изменился»
pg.goto(f'https://games.yandex.ru/console-new/games/{GID}'); pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(2000)
ERR = "[...document.querySelectorAll('.g-color-text_color_danger')].map(e=>e.innerText).join('|')"


def tab(name):
    """Вкладка языка. Лишние языки Консоль прячет под «Ещё N», и пункт там подписан «Английский 83%»."""
    t = pg.locator('[role=tab]', has_text=name)
    if t.count():
        t.first.click()
    else:
        pg.locator('xpath=//*[@role="tab"]/following::*[starts-with(normalize-space(.),"Ещё")][1]').click()
        pg.wait_for_timeout(800)
        pg.get_by_text(name, exact=True).last.click()
    pg.wait_for_timeout(1500)


def save():
    """Консоль не сохраняет сама. Кнопка выключена, пока в любом поле ошибка: тогда пропадает всё несохранённое."""
    s = pg.get_by_role('button', name='Сохранить')
    for _ in range(30):
        if s.is_enabled(): break
        pg.wait_for_timeout(1000)
    if not s.is_enabled():
        sys.exit('«Сохранить» выключена: ошибки ' + pg.evaluate(ERR))
    with pg.expect_response(lambda r: '/draft' in r.url and r.request.method in ('POST', 'PUT', 'PATCH') and 'upload' not in r.url, timeout=30000) as r:
        s.click()
    print('сохранено:', r.value.status)
    pg.wait_for_timeout(2000)


def field(label):
    return pg.locator(f'xpath=(//*[normalize-space(text())="{label}"])[last()]/following::*[self::input or self::textarea][1]')


def texts(name, lang):
    tab(name)
    md = (ROOT / 'store/yandex.md').read_text(encoding='utf-8')
    body = re.search(r'^## ' + lang + r'\n(.*?)(?=^## |\Z)', md, re.S | re.M).group(1)
    T = {k: v.strip() for k, v in re.findall(r'^### ([^\n]+)\n(.*?)(?=^### |\Z)', body, re.S | re.M)}
    for label, key in [('Название', 'Название'), ('Описание', 'Описание'), ('Короткое описание', 'Краткое описание'),
                       ('Как играть', 'Как играть'), ('Описание для поисковиков', 'Краткое описание')]:
        field(label).fill(T[key])
    save()


def swap(name, label, old, new):
    """Заменить файл одним сохранением: сначала убрать, потом загрузить. Порознь «Сохранить» выключится –
    в поле на миг меньше обязательных двух скриншотов."""
    tab(name)
    pg.locator(f'[aria-label="Remove {old}"], [aria-label="Убрать файл: {old}"]').last.dispatch_event('click')
    pg.wait_for_timeout(1500)
    up(name, label, new, keep_tab=True)


def up(name, label, *files, keep_tab=False):
    """По одному файлу: ждём, пока у файла появится кнопка удаления (значит, сервер его принял), и только потом
    «Сохранить». Кнопка «Сохранить» включена и во время загрузки – если нажать раньше, файл молча теряется."""
    if not keep_tab: tab(name)
    for f in files:
        n = os.path.basename(f)
        mark = pg.locator(f'[aria-label="Remove {n}"], [aria-label="Убрать файл: {n}"]')
        before = mark.count()
        # кнопка удаления появляется ещё до ответа сервера (видео так терялось): ждём и ответ на саму загрузку
        with pg.expect_response(lambda r: 'upload' in r.url and r.request.method == 'POST', timeout=300000) as r:
            pg.locator(f'xpath=(//*[starts-with(normalize-space(text()),"{label}")])[last()]/following::input[@type="file"][1]').set_input_files(f, timeout=180000)
        if r.value.status != 200: sys.exit(f'{n}: загрузка {r.value.status}')
        for _ in range(120):
            if mark.count() > before: break
            pg.wait_for_timeout(1500)
        err = pg.evaluate(ERR)
        if mark.count() <= before or err:
            sys.exit(f'{n}: не принят. {err}')
        print(n, 'в поле')
    save()


def reuse(name, *labels):
    tab(name)
    for label in labels:
        pg.locator(f'xpath=(//*[starts-with(normalize-space(text()),"{label}")])[last()]/following::*[contains(normalize-space(.),"Использовать значение")][not(*[contains(normalize-space(.),"Использовать значение")])][1]').click()
        pg.wait_for_timeout(1000)
    save()


def rm(name, fname):
    tab(name)
    pg.locator(f'[aria-label="Remove {fname}"], [aria-label="Убрать файл: {fname}"]').last.dispatch_event('click')
    pg.wait_for_timeout(1500)
    save()


def addlang(name):
    pg.get_by_text('Добавить язык', exact=True).first.click(); pg.wait_for_timeout(1500)
    o = pg.get_by_role('option', name=name)
    (o if o.count() else pg.get_by_text(name, exact=True)).last.click(); pg.wait_for_timeout(1500)
    print(pg.evaluate(r"[...document.querySelectorAll('[role=tab]')].map(e=>e.innerText.replace(/\n/g,' ')).join(' / ')"))


def zipup(path):
    pg.reload(); pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(2000)
    with pg.expect_response(lambda r: 'upload' in r.url and r.request.method == 'POST', timeout=300000) as r:
        pg.locator('input[type=file][accept*="zip"]').set_input_files(path, timeout=300000)
    print('загрузка:', r.value.status)
    save()  # без «Сохранить» Консоль покажет «Готово», но черновик останется на старой сборке
    for _ in range(120):  # после загрузки статус «Обрабатывается», черновик до «Готово» отдаёт старую сборку
        pg.reload(); pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(3000)
        t = pg.evaluate('document.body.innerText'); seg = t[t.find('ZIP-архив сборки'):][:160]
        if 'Обрабатывается' not in seg: break
        pg.wait_for_timeout(10000)
    print(seg.replace('\n', ' | '))


def listing(name=None):
    pg.reload(); pg.wait_for_load_state('networkidle'); pg.wait_for_timeout(3000)
    if name: tab(name)
    print(pg.evaluate(r"""[...document.querySelectorAll('[aria-label^="Remove "],[aria-label^="Убрать файл: "]')].map(e=>e.getAttribute('aria-label').replace(/^(Remove |Убрать файл: )/,'')).join('\n')"""))
    print(pg.evaluate(r"""[...document.querySelectorAll('input:not([type=file]):not([type=radio]):not([type=checkbox]),textarea')].map(e=>e.value.length+' '+e.value.slice(0,40)).join('\n')"""))
    t = pg.evaluate('document.body.innerText'); i = t.find('Страница игры'); print(t[i:i + 80].replace('\n', ' '))


TIMELINE = r"""
if (/^app-\d+\./.test(location.host)) {
  window.__t = []; const t0 = performance.now();
  const L = (m) => __t.push([Math.round(performance.now() - t0), m]);
  new MutationObserver(() => {
    const s = !!document.getElementById('splash');
    if (s !== !!window.__s) { window.__s = s; L(s ? 'заставка' : 'заставка кончилась'); }
    const w = document.documentElement.classList.contains('ya-wait');
    if (w !== window.__w) { window.__w = w; L(w ? 'ждёт SDK' : 'Game Ready'); }
  }).observe(document, { childList: true, subtree: true, attributes: true });
  const iv = setInterval(() => { if (typeof background === 'function' && !background.__w) {
    const o = background; window.background = function (a, b) { L((a ? 'пауза ' : 'снята пауза ') + b); return o.apply(this, arguments); };
    window.background.__w = 1; clearInterval(iv); } }, 5);
}"""


def timeline(gid):
    """Как черновик видит новый игрок: чистый профиль, согласие на cookie, карточка «Играть», стартовая реклама."""
    ctx = B.new_context(viewport={'width': 1280, 'height': 800})
    ctx.add_init_script(TIMELINE)
    d = ctx.new_page()
    d.goto(f'https://yandex.ru/games/app/{gid}?draft=true', timeout=60000); d.wait_for_timeout(15000)
    game = lambda: next(f for f in d.frames if re.match(r'https://app-\d+\.', f.url))
    now = lambda: game().evaluate('Math.round(performance.now())')
    for f in d.frames:
        try:
            b = f.get_by_role('button', name='AGREE')
            if b.count(): print(now(), 'согласие на cookie'); b.first.click(); d.wait_for_timeout(3000); break
        except Exception: pass
    p = d.get_by_role('button', name='Играть')
    if p.count(): print(now(), 'карточка «Играть» нажата'); p.first.click()
    d.wait_for_timeout(40000)
    for t, m in game().evaluate('__t'): print(t, m)
    d.screenshot(path=str(ROOT / 'dist/timeline.png'))
    ctx.close()


cmd, *a = sys.argv[1:]
{'texts': texts, 'up': up, 'swap': swap, 'reuse': reuse, 'rm': rm, 'addlang': addlang, 'zip': zipup, 'list': listing,
 'timeline': lambda gid=GID: timeline(gid)}[cmd](*a)
