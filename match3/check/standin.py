"""Картинки, которых ещё нет, но у них есть заглушка (STANDIN в index.html): их неудачная загрузка – не ошибка."""
import re
from pathlib import Path

_html = (Path(__file__).resolve().parent.parent / "index.html").read_text(encoding="utf8")
_names = re.findall(r"(\w+):", re.search(r"const STANDIN = \{([^}]*)\}", _html).group(1))
_late = re.compile(r"/img/(%s)(_tall)?\.webp$" % "|".join(_names))


def failed(errors):
    """Обработчик requestfailed: пишет в errors всё, кроме картинок с заглушкой."""
    return lambda r: None if _late.search(r.url) else errors.append(r.url)
