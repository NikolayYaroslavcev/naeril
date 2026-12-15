"""Временный высокий фон места для вытянутых экранов: python tall.py [имена фонов]
Над картинкой 1200x900 дорисовывается полоса 300 px: цвет верхнего края, размытый по горизонтали, уходит в цвет неба
(отражение края давало тёмные пятна от крон).
Получается img/<имя>_tall.webp 1200x1200. Настоящие высокие фоны – промпты 110–117, их режет build.py."""
import os
import sys

from PIL import Image

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "match3", "img")
PLACES = "bridge tea glade mills bakery nest market foundry".split()

for name in sys.argv[1:] or PLACES:
    im = Image.open(os.path.join(IMG, name + ".webp")).convert("RGB")
    top = im.crop((0, 0, 1200, 10)).resize((12, 1), Image.BOX).resize((1200, 1), Image.BICUBIC).resize((1200, 300))
    sky = im.crop((450, 0, 750, 40)).resize((1, 1), Image.LANCZOS).getpixel((0, 0))  # середина: по краям бывают кроны
    fade = Image.linear_gradient("L").resize((1200, 300)).point(lambda v: v * v // 255)  # сверху небо, цвет края только у стыка
    top = Image.composite(top, Image.new("RGB", (1200, 300), sky), fade)
    out = Image.new("RGB", (1200, 1200))
    out.paste(top, (0, 0))
    out.paste(im, (0, 300))
    out.save(os.path.join(IMG, name + "_tall.webp"), quality=80, method=6)
    print(name, sky)
