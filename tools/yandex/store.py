# Картинки для витрины Яндекса в art/store: иконка 512×512, обложка 800×470 (рисунки без текста – одни на оба языка),
# скриншоты ПК 1920×1080 и телефона 1080×1920 на русском и английском: уровень в разгаре и деревня.
# PYTHONUTF8=1 python tools/yandex/store.py
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parents[2]; IMG = ROOT / "match3" / "img"; OUT = ROOT / "art" / "store"; OUT.mkdir(parents=True, exist_ok=True)
Image.open(ROOT / "art" / "10_icon.jpeg").convert("RGB").resize((512, 512), Image.LANCZOS).save(OUT / "icon_512.png")  # лист 10: иконка магазина
Image.open(IMG / "cg_arrive.webp").convert("RGB").crop((0, 120, 1200, 825)).resize((800, 470), Image.LANCZOS).save(OUT / "cover_800x470.png")

PLAY = """(async () => {  // несколько ходов с волшебством, чтобы на поле были стрелы и сферы
  for (let k = 0; k < 4; k++) { while (busy) await new Promise((r) => setTimeout(r, 100)); await move(...(giftMove(g) || allMoves(g)[0])); }
  while (busy) await new Promise((r) => setTimeout(r, 100));
})()"""
errors = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for lang in ("ru", "en", "tr"):
        for kind, view, scale in (("desktop", (1920, 1080), 1), ("phone", (360, 640), 3)):
            pg = b.new_page(viewport={"width": view[0], "height": view[1]}, device_scale_factor=scale)
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto((ROOT / "match3" / "index.html").as_uri() + ("" if lang == "ru" else "?lang=" + lang)); pg.wait_for_timeout(800)
            pg.evaluate("s.queue = []; delete s.prologue; s.level = 2; s.sparks = 1; save(); showVillage()"); pg.wait_for_timeout(3500)  # занавес из лиан уходит ~3 с
            pg.screenshot(path=str(OUT / f"{kind}_{lang}_village.png"))
            pg.evaluate("startLevel(); g.generous = true"); pg.wait_for_timeout(1200)
            pg.evaluate(PLAY); pg.wait_for_timeout(900)
            pg.screenshot(path=str(OUT / f"{kind}_{lang}_level.png"))
            pg.close()
    b.close()
print(sorted(x.name for x in OUT.iterdir()), "errors:", errors)
