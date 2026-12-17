# Ролики CrazyGames: 16:9 (1920×1080) и 2:3 (720×1080), 18 с без звука, первый кадр – обложка (covers.py), дальше уровень
# с ходами волшебства, как в tools/yandex/video.py. На английском: английский на CrazyGames обязателен.
# PYTHONUTF8=1 python tools/crazygames/video.py
import shutil, subprocess, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parents[2]; OUT = ROOT / "art" / "store" / "crazygames"; RAW = OUT / "raw"
PAGE = (ROOT / "match3" / "index.html").as_uri() + "?lang=en"
PICK = """(() => {
  const sp = g.cells.map((p, i) => i).filter((i) => isSpecial(g.cells[i]));
  for (const i of sp) for (const j of sp) if (i < j && near(i, j)) return [i, j];
  return giftMove(g) || best?.(g) || allMoves(g)[0];
})()"""
PLAY = 17  # секунд геймплея после секунды обложки

for name, w, h, cover in [("landscape", 1920, 1080, "landscape_1920x1080.png"), ("portrait", 720, 1080, "portrait_800x1200.png")]:
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": w, "height": h}, record_video_dir=str(RAW), record_video_size={"width": w, "height": h})
        pg = ctx.new_page(); errors = []; pg.on("pageerror", lambda e: errors.append(str(e)))
        t0 = time.time()
        pg.goto(PAGE); pg.wait_for_timeout(1200)
        pg.click("#start"); pg.wait_for_timeout(1600)
        while pg.is_hidden("#level") and time.time() - t0 < 15:
            pg.locator("#panel button:visible:not(.plain)").first.click(); pg.wait_for_timeout(1000)
        pg.evaluate("g.moves = 30; g.generous = true"); pg.wait_for_timeout(1200)
        start = time.time() - t0; moves = 0
        while time.time() - t0 < start + PLAY + 0.5:
            pg.wait_for_function("!busy", timeout=8000)
            if moves and pg.evaluate("g.over || !document.getElementById('level').checkVisibility()"): break
            a, c = pg.evaluate(PICK)
            pg.evaluate(f"move({a}, {c})"); moves += 1; pg.wait_for_timeout(900)
        pg.wait_for_timeout(600)
        video = pg.video.path(); ctx.close(); b.close()
    mp4 = OUT / f"preview_{name}_{w}x{h}.mp4"
    graph = (f"[0:v]scale={w}:{h},setsar=1,fps=25,trim=duration=1[c];"
             f"[1:v]trim=start={start - 0.2:.2f}:duration={PLAY},setpts=PTS-STARTPTS,scale={w}:{h},setsar=1,fps=25[g];[c][g]concat=n=2:v=1[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", "1", "-i", str(OUT / cover), "-i", video,
                    "-filter_complex", graph, "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-an", str(mp4)], check=True)
    print(mp4, f"{mp4.stat().st_size / 1e6:.1f} МБ, ходов {moves}, errors: {errors}")
shutil.rmtree(RAW, ignore_errors=True)
