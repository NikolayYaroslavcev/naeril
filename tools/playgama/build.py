"""Сборка для Playgama: dist/playgama/ и dist/naeril-playgama.zip (index.html в корне архива).
Веб-сборка (window.STORE) плюс Playgama Bridge v2: SDK первым в <head>, скрипты игры помечены type="text/x-game"
и запускаются из playgama.js после bridge.initialize(); рядом playgama-bridge-config.json.
Запуск: python tools/playgama/build.py"""
import json
import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC, OUT = ROOT / "match3", ROOT / "dist" / "playgama"
ZIP = ROOT / "dist" / "naeril-playgama.zip"

shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns("test.js", "check", "__pycache__"))
shutil.copy(Path(__file__).with_name("playgama.js"), OUT / "playgama.js")
(OUT / "playgama-bridge-config.json").write_text(json.dumps({
    "advertisement": {"interstitial": {
        "preloadOnStart": "level_completed", "placementFallback": "level_completed",
        "placements": [{"id": "level_completed"}],
    }},
}, indent=2), encoding="utf-8")

page = (OUT / "index.html").read_text(encoding="utf-8")
head = "<head>"
assert page.count(head) == 1, "в index.html нет единственного <head>"
page = page.replace(head, head + '\n<script src="https://bridge.playgama.com/v2/stable/playgama-bridge.js"></script>', 1)
n_ext = len(re.findall(r'<script src="([^"]+)"></script>', page)) - 1  # минус сам SDK
page = re.sub(r'<script src="(?!https://bridge)([^"]+)"></script>', r'<script type="text/x-game" data-src="\1"></script>', page)
assert page.count("<script>\n") == 1, "ожидался один встроенный скрипт игры"
page = page.replace("<script>\n", '<script type="text/x-game">\n')
hook = '<script type="text/x-game" data-src="en.js"></script>'
assert page.count(hook) == 1, "в index.html нет единственного en.js"
page = page.replace(hook, '<script>window.STORE = true</script>\n<script src="playgama.js"></script>\n' + hook)
page = re.sub(r'<meta name="claude:search"[^>]*>\n?', "", page)
(OUT / "index.html").write_text(page, encoding="utf-8")
print(f"отложено скриптов: {n_ext} внешних + 1 встроенный")

ZIP.unlink(missing_ok=True)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(OUT.rglob("*")):
        if f.is_file():
            z.write(f, f.relative_to(OUT).as_posix())
files = [f for f in OUT.rglob("*") if f.is_file()]
print(f"{ZIP} – {len(files)} файлов, {sum(f.stat().st_size for f in files) / 1e6:.1f} МБ без сжатия, {ZIP.stat().st_size / 1e6:.1f} МБ архив")
