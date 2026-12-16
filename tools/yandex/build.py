"""Сборка для Яндекс Игр: dist/yandex/ и dist/naeril-yandex.zip (index.html в корне архива).
Копирует match3/ без тестов и проверок, кладёт yandex.js и подключает /sdk.js площадки перед game.js.
Запуск: python tools/yandex/build.py"""
import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC, OUT = ROOT / "match3", ROOT / "dist" / "yandex"
ZIP = ROOT / "dist" / "naeril-yandex.zip"

shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns("test.js", "check", "__pycache__"))
shutil.copy(Path(__file__).with_name("yandex.js"), OUT / "yandex.js")

page = (OUT / "index.html").read_text(encoding="utf-8")
hook = '<script src="en.js"></script>'  # SDK и yandex.js – до словаря, переводчика и игры
assert page.count(hook) == 1, "в index.html нет единственного en.js"
page = page.replace(hook, '<script src="/sdk.js"></script>\n<script src="yandex.js"></script>\n' + hook)
page = re.sub(r'<meta name="claude:search"[^>]*>\n?', "", page)  # описание для claude.ai, площадке не нужно
(OUT / "index.html").write_text(page, encoding="utf-8")

ZIP.unlink(missing_ok=True)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(OUT.rglob("*")):
        if f.is_file():
            z.write(f, f.relative_to(OUT).as_posix())
size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
print(f"{ZIP} – {size / 1e6:.1f} МБ без сжатия, {ZIP.stat().st_size / 1e6:.1f} МБ архив")
