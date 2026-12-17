"""Сборка для CrazyGames: dist/crazygames/ и dist/naeril-crazygames.zip (index.html в корне архива).
Веб-сборка (window.STORE: язык браузера, без «Отчёта») плюс SDK v3 и crazygames.js: сохранение через Data Module, отметки уровня.
Запуск: python tools/crazygames/build.py"""
import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC, OUT = ROOT / "match3", ROOT / "dist" / "crazygames"
ZIP = ROOT / "dist" / "naeril-crazygames.zip"

shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns("test.js", "check", "__pycache__"))
shutil.copy(Path(__file__).with_name("crazygames.js"), OUT / "crazygames.js")

page = (OUT / "index.html").read_text(encoding="utf-8")
hook = '<script src="en.js"></script>'
assert page.count(hook) == 1, "в index.html нет единственного en.js"
page = page.replace(hook, '<script>window.STORE = true</script>\n<script src="https://sdk.crazygames.com/crazygames-sdk-v3.js"></script>\n'
                          '<script src="crazygames.js"></script>\n' + hook)
page = re.sub(r'<meta name="claude:search"[^>]*>\n?', "", page)
(OUT / "index.html").write_text(page, encoding="utf-8")

ZIP.unlink(missing_ok=True)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(OUT.rglob("*")):
        if f.is_file():
            z.write(f, f.relative_to(OUT).as_posix())
files = [f for f in OUT.rglob("*") if f.is_file()]
print(f"{ZIP} – {len(files)} файлов, {sum(f.stat().st_size for f in files) / 1e6:.1f} МБ без сжатия, {ZIP.stat().st_size / 1e6:.1f} МБ архив")
