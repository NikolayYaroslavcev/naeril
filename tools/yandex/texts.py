"""Длины текстов страницы Яндекс Игр (store/yandex.md) против лимитов Консоли: python tools/yandex/texts.py"""
import re
from pathlib import Path
LIM = {"Название": (1, 50), "Краткое описание": (1, 70), "Описание": (100, 1000), "Как играть": (100, 1000)}
md = (Path(__file__).resolve().parents[2] / "store" / "yandex.md").read_text(encoding="utf-8")
bad = 0
for lang, body in re.findall(r"^## ([a-z][a-z])\n(.*?)(?=^## |\Z)", md, re.S | re.M):
    for name, text in re.findall(r"^### ([^\n]+)\n(.*?)(?=^### |\Z)", body, re.S | re.M):
        n = len(text.strip()); lo, hi = LIM[name]; ok = lo <= n <= hi and not re.search("[–—]", text)
        bad += not ok
        print(lang, name, n, "ok" if ok else f"ПЛОХО ({lo}–{hi}, без тире)")
print("ошибок:", bad)
