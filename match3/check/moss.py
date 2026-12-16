"""Экран Моха: все его реплики влезают в пергамент, кнопки не уходят за край – на ru/en/tr, пяти размерах экрана,
без ролика (приложение) и с кнопкой ролика (Яндекс Игры). Раньше на 360×640 реплика обрезалась, на 320×568 пропадала.
PYTHONUTF8=1 python check/moss.py"""
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = (Path(__file__).resolve().parents[1] / "index.html").as_uri()
SIZES = [(320, 568), (360, 640), (375, 667), (390, 844), (1920, 1080)]
LINES = """['Фыр! Мох сегодня кое-что вспомнил.', 'Проведите пальцем по Моху: он любит, когда гладят.', ...PET_STEPS.map((x) => x[1]),
  ...Object.values(MOSS_GIFT_TEXT).flatMap((t) => [`Находка ждёт на уровне: ${t}.`, `Фыр! Мох принёс ${t}. Находка ждёт на уровне.`])]"""
FIT = r"""(() => { const t = document.getElementById('text'), last = [...document.querySelectorAll('#panel button')].at(-1).getBoundingClientRect();
  return t.clientHeight >= 20 && t.scrollHeight <= t.clientHeight + 1 && last.bottom <= innerHeight + 1 && t.textContent; })()"""
# Сборка Яндекса: yandex.js задаёт window.YA до игры, а с ним и кнопку ролика
YA = "window.YA = { lang: 'ru', gameplay() {}, rewarded({ done }) { done(false); } };"
bad, errors = [], []
with sync_playwright() as p:
    b = p.chromium.launch()
    for ads in (False, True):
        for lang in ("ru", "en", "tr"):
            for w, h in SIZES:
                ctx = b.new_context(viewport={"width": w, "height": h})
                if ads: ctx.add_init_script(YA)
                pg = ctx.new_page(); pg.on("pageerror", lambda e: errors.append(str(e)))
                pg.goto(URL + ("" if lang == "ru" else "?lang=" + lang)); pg.wait_for_timeout(500)
                # без ролика – кнопка «Что ты нашёл?»; с роликом – находка дня взята, кнопка «ещё находка за ролик»
                pg.evaluate(f"s.queue = []; delete s.prologue; s.level = 7; delete s.mossGift; moss(s).found = {'mossDay()' if ads else -1}; save(); showVillage()"); pg.wait_for_timeout(300)
                pg.evaluate("mossScreen()"); pg.wait_for_timeout(300)
                if ads and not pg.evaluate("!!document.getElementById('adfind')"): bad.append("нет кнопки ролика")
                for line in pg.evaluate(LINES):
                    pg.evaluate("(l) => { document.getElementById('text').textContent = l; }", line); pg.wait_for_timeout(60)
                    if not pg.evaluate(FIT): bad.append(f"{'ролик ' if ads else ''}{lang} {w}x{h}: {pg.inner_text('#text')[:50]!r}")
                ctx.close()
    b.close()
print("bad:", bad[:20], len(bad), "errors:", errors[:3])
