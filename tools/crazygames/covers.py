# Обложки CrazyGames: 1920×1080, 800×1200, 800×800 в art/store/crazygames/. Одна картина (лист 38, приход к мосту) и название
# в рамке игры: CrazyGames просит единый стиль трёх обложек и из текста только название, без рамок по краю.
# PYTHONUTF8=1 python tools/crazygames/covers.py; с аргументом playgama – вертикаль 9:16 для Playgama в art/store/playgama/
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parents[2]; GAME = ROOT / "match3"; OUT = ROOT / "art" / "store" / "crazygames"; OUT.mkdir(parents=True, exist_ok=True)
ART = (ROOT / "art" / "38_cg_arrive.jpeg").as_uri()
PAGE = GAME / "_cover.html"  # рядом с игрой: шрифты и рамка грузятся по относительным путям
# размер, кадр картины (object-position), ширина рамки названия. Название справа: левый верхний угол (~40% ширины) CrazyGames
# закрывает метками «New», «Hot» (Show label zone в форме), туда ничего важного не класть.
PG = sys.argv[1:] == ["playgama"]
if PG: OUT = OUT.parent / "playgama"; OUT.mkdir(exist_ok=True)
SIZES = [("portrait_1080x1920", 1080, 1920, "22% 50%", 600)] if PG else [("landscape_1920x1080", 1920, 1080, "50% 60%", 640), ("portrait_800x1200", 800, 1200, "38% 50%", 440), ("square_800x800", 800, 800, "30% 60%", 460)]
HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face { font-family: 'Great Vibes'; src: url(fonts/greatvibes-lat.woff2) format('woff2'); }
@font-face { font-family: 'Alice'; src: url(fonts/alice-lat.woff2) format('woff2'); }
html, body { margin: 0; width: %(w)dpx; height: %(h)dpx; overflow: hidden; }
body > img { position: absolute; inset: 0; width: 100%%; height: 100%%; object-fit: cover; object-position: %(pos)s; }
.t { position: absolute; top: %(top)dpx; right: %(top)dpx; width: %(fw)dpx; text-align: center; }
.f { aspect-ratio: 900 / 220; background: url(img/ornament.webp) center / 100%% 100%% no-repeat; display: grid; place-items: center; padding: 0 24%% 0 26%%; box-sizing: border-box;
     filter: drop-shadow(0 4px 14px rgba(255, 248, 230, .55)); }
.f span { font: %(fs)dpx/1 'Great Vibes'; color: #26393a; }
.s { margin-top: %(gap)dpx; font: %(ss)dpx 'Alice'; letter-spacing: .12em; color: #fffaf0; text-shadow: 0 2px 8px rgba(20, 30, 25, .9), 0 0 24px rgba(20, 30, 25, .6); }
</style></head><body><img src="%(art)s"><div class="t"><div class="f"><span>Naeril</span></div><div class="s">A Thousand-Year Journey</div></div></body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for name, w, h, pos, fw in SIZES:
        PAGE.write_text(HTML % dict(w=w, h=h, pos=pos, fw=fw, top=round(h * .04), fs=round(fw * .14), ss=round(fw * .062), gap=round(fw * .01), art=ART), encoding="utf-8")
        pg = b.new_page(viewport={"width": w, "height": h}); pg.goto(PAGE.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / f"{name}.png")); pg.close(); print(OUT / f"{name}.png")
    b.close()
PAGE.unlink()
