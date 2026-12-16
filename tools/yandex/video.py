# Видео геймплея для витрины Яндекса: 16:9, до 28 с, MP4. Начинается с поля (заставка и деревня обрезаны), ходы с волшебством, пары волшебства.
# PYTHONUTF8=1 python tools/yandex/video.py <папка> [en|tr]
import shutil, subprocess, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
LANG = next((a for a in sys.argv[2:] if a in ("en", "tr")), "ru")
PAGE = (Path(__file__).parents[2] / "match3" / "index.html").as_uri() + ("" if LANG == "ru" else "?lang=" + LANG)
# Ход: сначала пара волшебства рядом, потом ход, дающий волшебство, потом любой.
PICK = """(() => {
  const sp = g.cells.map((p, i) => i).filter((i) => isSpecial(g.cells[i]));
  for (const i of sp) for (const j of sp) if (i < j && near(i, j)) return [i, j];
  return giftMove(g) || best?.(g) || allMoves(g)[0];
})()"""

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1280, "height": 720}, record_video_dir=str(OUT / "raw"), record_video_size={"width": 1280, "height": 720})
    pg = ctx.new_page(); errors = []; pg.on("pageerror", lambda e: errors.append(str(e)))
    t0 = time.time()
    pg.goto(PAGE); pg.wait_for_timeout(1200)
    pg.click("#start"); pg.wait_for_timeout(1600)
    while pg.is_hidden("#level") and time.time() - t0 < 15:
        pg.locator("#panel button:visible:not(.plain)").first.click(); pg.wait_for_timeout(1000)
    pg.evaluate("g.moves = 30; g.generous = true"); pg.wait_for_timeout(1200)
    start = time.time() - t0; moves = 0
    while time.time() - t0 < start + 26.5:
        pg.wait_for_function("!busy", timeout=8000)
        if moves and pg.evaluate("g.over || !document.getElementById('level').checkVisibility()"): break
        a, c = pg.evaluate(PICK)
        pg.evaluate(f"move({a}, {c})"); moves += 1; pg.wait_for_timeout(900)
    pg.wait_for_timeout(600)
    video = pg.video.path(); ctx.close(); b.close()

mp4 = OUT / f"gameplay_{LANG}.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start - 0.4:.2f}", "-i", video, "-t", "27.5", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-an", str(mp4)], check=True)
shutil.rmtree(OUT / "raw", ignore_errors=True)
print(mp4, f"поле с {start:.1f} c, ходов {moves}, errors: {errors}")
