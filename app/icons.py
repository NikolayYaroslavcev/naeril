# Иконка и заставка Android из art/10_icon.jpeg и art/01_title.jpeg. Запуск: python app/icons.py (после npx cap add android).
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
RES = ROOT / "android/app/src/main/res"
icon = Image.open(ROOT.parent / "art/10_icon.jpeg").convert("RGBA")
title = Image.open(ROOT.parent / "art/01_title.jpeg").convert("RGB")

for dpi, k in {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}.items():
    d = RES / f"mipmap-{dpi}"
    s = round(48 * k)
    icon.resize((s, s), Image.LANCZOS).save(d / "ic_launcher.png")
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, s - 1, s - 1), fill=255)
    rnd = icon.resize((s, s), Image.LANCZOS)
    rnd.putalpha(mask)
    rnd.save(d / "ic_launcher_round.png")
    # Адаптивная иконка: 108dp, лицо Моха в центре попадает в безопасную зону 66dp.
    f = round(108 * k)
    icon.resize((f, f), Image.LANCZOS).save(d / "ic_launcher_foreground.png")

# Заставка в WebP: PNG во всех плотностях весили 18 МБ из 34 МБ сборки.
for p in [*RES.glob("drawable*/splash.png"), *RES.glob("drawable*/splash.webp")]:
    w, h = Image.open(p).size
    ImageOps.fit(title, (w, h), Image.LANCZOS).save(p.with_suffix(".webp"), quality=82)
    if p.suffix == ".png":
        p.unlink()
print("иконки и заставки готовы")
