"""Сборка для веб-площадок (itch.io, CrazyGames, Newgrounds): dist/web/ и dist/naeril-web.zip (index.html в корне архива).
Копирует match3/ без тестов и проверок и ставит window.STORE: язык браузера, без кнопки «Отчёт».
Запуск: python tools/web/build.py"""
import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC, OUT = ROOT / "match3", ROOT / "dist" / "web"
ZIP = ROOT / "dist" / "naeril-web.zip"

shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns("test.js", "check", "__pycache__"))

page = (OUT / "index.html").read_text(encoding="utf-8")
hook = '<script src="en.js"></script>'
assert page.count(hook) == 1, "в index.html нет единственного en.js"
page = page.replace(hook, "<script>window.STORE = true</script>\n" + hook)
page = re.sub(r'<meta name="claude:search"[^>]*>\n?', "", page)
(OUT / "index.html").write_text(page, encoding="utf-8")

ZIP.unlink(missing_ok=True)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(OUT.rglob("*")):
        if f.is_file():
            z.write(f, f.relative_to(OUT).as_posix())
files = [f for f in OUT.rglob("*") if f.is_file()]
print(f"{ZIP} – {len(files)} файлов, {sum(f.stat().st_size for f in files) / 1e6:.1f} МБ без сжатия, {ZIP.stat().st_size / 1e6:.1f} МБ архив")
