# Скриншоты ПК для витрины Яндекса: три настоящих экрана игры рядом в кадре 1920×1080.
# Игра вертикальная, и снимок окна ПК даёт геймплей на треть кадра, а п. 5.1.1.2 требует не меньше 70%
# (пример отказа у Яндекса – «геймплей ~32%, по бокам пусто»). Три экрана дают ~88%.
# PYTHONUTF8=1 python tools/yandex/desk.py [ru en tr]  → art/store/desktop_<lang>_{a,b}.png и .jpg
import sys
from pathlib import Path
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parents[2]; OUT = ROOT / "art" / "store"; IMG = ROOT / "match3" / "img"
W, H, PH, GAP = 1920, 1080, 1040, 36
PW = PH * 9 // 16
PLAY = """(async () => {
  for (let k = 0; k < 4; k++) { while (busy) await new Promise((r) => setTimeout(r, 100)); await move(...(giftMove(g) || allMoves(g)[0])); }
  while (busy) await new Promise((r) => setTimeout(r, 100));
})()"""
# Состояние игры → экран. Каждый шаг: код для evaluate, ожидание.
SCREENS = {
    "village": [("s.queue = []; delete s.prologue; s.level = 2; s.sparks = 1; save(); showVillage()", 3500)],
    "level": [("s.queue = []; delete s.prologue; s.level = 2; save(); startLevel(); g.generous = true", 1200), (PLAY, 900)],
    "trail": [("QUESTS.forEach(q => s.done[q.id] = 0); s.level = 13; s.sparks = 0; s.queue = []; delete s.prologue; save(); showVillage()", 3500),
              ("document.getElementById('forest').click()", 2500)],
    "village2": [("s.queue = []; delete s.prologue; s.level = 7; s.sparks = 1; moss(s).days = 1; save(); showVillage()", 3500),
                 ("const p = document.getElementById('places'); p.scrollLeft = p.scrollWidth", 1200)],
    "level2": [("s.queue = []; delete s.prologue; s.level = 10; save(); startLevel()", 1500), (PLAY, 900)],
    "moss": [("s.queue = []; delete s.prologue; s.level = 7; save(); showVillage()", 3500), ("mossScreen()", 1800)],
}
SETS = {"a": ("village", "level", "trail"), "b": ("village2", "level2", "moss")}


def shoot(b, lang, name, errors):
    pg = b.new_page(viewport={"width": 360, "height": 640}, device_scale_factor=3)
    pg.on("pageerror", lambda e: errors.append(f"{lang} {name}: {e}"))
    pg.goto((ROOT / "match3" / "index.html").as_uri() + ("" if lang == "ru" else "?lang=" + lang)); pg.wait_for_timeout(800)
    for code, wait in SCREENS[name]:
        pg.evaluate(code); pg.wait_for_timeout(wait)
    path = OUT / f"_{lang}_{name}.png"; pg.screenshot(path=str(path)); pg.close()
    return Image.open(path).convert("RGB")


def compose(shots):
    bg = Image.open(IMG / "levelbg.webp").convert("RGB")
    k = max(W / bg.width, H / bg.height)
    bg = bg.resize((round(bg.width * k), round(bg.height * k)), Image.LANCZOS).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(18))
    x = (W - 3 * PW - 2 * GAP) // 2; y = (H - PH) // 2
    for im in shots:
        bg.paste(im.resize((PW, PH), Image.LANCZOS), (x, y)); x += PW + GAP
    return bg


langs = sys.argv[1:] or ["ru", "en", "tr"]
errors = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for lang in langs:
        for key, names in SETS.items():
            im = compose([shoot(b, lang, n, errors) for n in names])
            im.save(OUT / f"desktop_{lang}_{key}.png"); im.save(OUT / "jpg" / f"desktop_{lang}_{key}.jpg", quality=90)
    b.close()
for f in OUT.glob("_*.png"): f.unlink()
print(f"геймплей {3 * PW * PH / (W * H):.0%} кадра", "errors:", errors)
