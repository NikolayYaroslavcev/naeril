"""Что из нарисованного не попало в игру: python art/unused.py
1) листы art/, которые не режет build.py и не берёт tall.py; 2) картинки match3/img, на которые не ссылается код.
Код ссылается и по шаблонам: 'deck' + look.deck, flower${n}, ${back}_tall, fx_${name}, fx_pair_${fx}, i_mute/i_sound.
Список предзагрузки SCENES в index.html за использование не считается. Причины – в таблице листов ПРОМПТЫ.md."""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ART = os.path.join(ROOT, "art"); IMG = os.path.join(ROOT, "match3", "img")
src = open(os.path.join(ART, "build.py"), encoding="utf-8").read()
ns = {"__file__": os.path.join(ART, "build.py"), "__name__": "unused"}; exec(src[:src.rindex("\nfor f in sorted")], ns)
handled = set(ns["BACKS"]) | set(ns["ITEMS"]) | set(ns["DARK"]) | {"01", "45", "69", "150"}
handled |= set(re.findall(r"\b(1\d\d)\b", open(os.path.join(ART, "tall.py"), encoding="utf-8").read().split('"""')[1]))  # полосы верха
print("== листы art/, которые не режутся:")
for f in sorted(glob.glob(os.path.join(ART, "*.jp*g"))):
    b = os.path.basename(f)
    if ns["sheet"](f) not in handled and not b.startswith("orcs_"): print("  ", b)

code = ""
for f in glob.glob(os.path.join(ROOT, "match3", "*.js")) + glob.glob(os.path.join(ROOT, "match3", "*.html")):
    if os.path.basename(f) in ("test.js", "en.js", "tr.js"): continue
    code += "\n".join(l for l in open(f, encoding="utf-8").read().splitlines()
                      if "const SCENES" not in l and "new Image().src" not in l and not l.lstrip().startswith((".concat(", "//")))
quoted = set(re.findall(r"['\"`]([A-Za-z0-9_\-]+)['\"`.]", code)) | set(re.findall(r"img/([A-Za-z0-9_\-]+)\.webp", code))
words = set(re.findall(r"[A-Za-z0-9_\-]+", code))
plus = set(re.findall(r"['\"`]([a-z_]+)['\"`]\s*\+", code)) | set(re.findall(r"img/([a-z_]+)\$\{", code))
fxs = set(w for m in re.findall(r"'([a-z ]+)'\.split\(' '\)", code) for w in m.split())
print("== картинки match3/img без ссылок в коде:")
for f in sorted(os.listdir(IMG)):
    n = os.path.splitext(f)[0]; m = re.match(r"(.+?)(\d)$", n)
    if (n in quoted or (m and m.group(1) in plus) or (n.endswith("_tall") and n[:-5] in words)
            or (n.startswith("fx_pair_") and n[8:] in quoted) or (n.startswith("fx_") and n[3:] in quoted | fxs) or n in ("i_mute", "i_sound")):
        continue
    print("  ", f)
