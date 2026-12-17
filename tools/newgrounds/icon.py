# Иконка Newgrounds 960×540 (16:9) только из шрифтов игры на однотонном фоне: правила Newgrounds запрещают
# ИИ-картинку в иконке («Don't use an AI-generated thumbnail»), а весь арт игры сделан в Gemini.
# PYTHONUTF8=1 python tools/newgrounds/icon.py  →  art/store/newgrounds_icon_960x540.png
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parents[2]; GAME = ROOT / "match3"; OUT = ROOT / "art" / "store" / "newgrounds_icon_960x540.png"
PAGE = GAME / "_ngicon.html"  # рядом с игрой: шрифты грузятся по относительным путям
PAGE.write_text("""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face { font-family: 'Great Vibes'; src: url(fonts/greatvibes-lat.woff2) format('woff2'); }
@font-face { font-family: 'Alice'; src: url(fonts/alice-lat.woff2) format('woff2'); }
html, body { margin: 0; width: 960px; height: 540px; overflow: hidden; }
body { display: grid; place-content: center; text-align: center; background: radial-gradient(ellipse at 50% 45%, #3d5a4c, #1d2b25 75%); }
.n { font: 190px/1 'Great Vibes'; color: #f3e6c4; text-shadow: 0 0 30px #f3cf7255; }
.s { margin-top: 18px; font: 38px 'Alice'; letter-spacing: .14em; color: #cfe0d2; }
.m { margin-top: 30px; font: 26px 'Alice'; letter-spacing: .3em; color: #e9c46a; }
</style></head><body><div class="n">Naeril</div><div class="s">A Thousand-Year Journey</div><div class="m">STORY MATCH-3</div></body></html>""", encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 960, "height": 540})
    pg.goto(PAGE.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
    pg.screenshot(path=str(OUT)); b.close()
PAGE.unlink(); print(OUT)
