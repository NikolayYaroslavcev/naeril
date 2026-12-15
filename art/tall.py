"""Временный высокий фон места для вытянутых экранов: python tall.py [имена фонов]
Над картинкой 1200x900 дорисовывается полоса 300 px: размытое отражение верхнего края, уходящее в цвет неба.
Получается img/<имя>_tall.webp 1200x1200. Настоящие высокие фоны – промпты 110–117, их режет build.py."""
import os
import sys

from PIL import Image, ImageFilter

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "match3", "img")
PLACES = "bridge tea glade mills bakery nest market foundry".split()

for name in sys.argv[1:] or PLACES:
    im = Image.open(os.path.join(IMG, name + ".webp")).convert("RGB")
    top = im.crop((0, 0, 1200, 300)).transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(28))
    sky = im.crop((450, 0, 750, 40)).resize((1, 1), Image.LANCZOS).getpixel((0, 0))  # середина: по краям бывают кроны
    fade = Image.linear_gradient("L").resize((1200, 300)).point(lambda v: v ** 3 // 65025)  # сверху небо, отражение только у стыка
    top = Image.composite(top, Image.new("RGB", (1200, 300), sky), fade)
    out = Image.new("RGB", (1200, 1200))
    out.paste(top, (0, 0))
    out.paste(im, (0, 300))
    out.save(os.path.join(IMG, name + "_tall.webp"), quality=80, method=6)
    print(name, sky)
