"""Высокий фон места для вытянутых экранов: python tall.py [--top art/144_….jpeg] [имена фонов]
С --top сверху встаёт общая полоса (небо, своды – промпты 144–147): берётся её нижняя часть 4:1, средний цвет
подгоняется к краю фона, у стыка её встречает зеркало края фона. Без --top – временная заливка, как раньше.
Группы (16.12.2026): 144 – bridge tea glade; 145 – mills bakery nest market foundry dolls; 146 – pier stilts willow;
147 – hall0 hall1 hall2 hall3 archive; 148 – hall4. Новое место – добавить его в подходящую группу и прогнать её.
Над картинкой 1200x900 дорисовывается полоса 300 px: цвет верхнего края, размытый по горизонтали, уходит в цвет неба
(отражение края давало тёмные пятна от крон).
Получается img/<имя>_tall.webp 1200x1200. Настоящие высокие фоны – промпты 110–117, их режет build.py."""
import os
import sys

from PIL import Image

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "match3", "img")
PLACES = "bridge tea glade mills bakery nest market foundry".split()

args = sys.argv[1:]
strip = None
if args[:1] == ["--top"]:
    src = Image.open(args[1]).convert("RGB")
    w, h = src.size
    hh = min(h, w // 4)
    strip = src.crop((0, h - hh, w, h)).resize((1200, 300), Image.LANCZOS)
    args = args[2:]

for name in args or PLACES:
    im = Image.open(os.path.join(IMG, name + ".webp")).convert("RGB")
    top = im.crop((0, 0, 1200, 10)).resize((12, 1), Image.BOX).resize((1200, 1), Image.BICUBIC).resize((1200, 300))
    sky = im.crop((450, 0, 750, 40)).resize((1, 1), Image.LANCZOS).getpixel((0, 0))  # середина: по краям бывают кроны
    fade = Image.linear_gradient("L").resize((1200, 300)).point(lambda v: v * v // 255)  # сверху небо, цвет края только у стыка
    sky_img = Image.new("RGB", (1200, 300), sky)
    if strip:  # полоса со своим рисунком, средний цвет сдвинут к небу этого фона
        mean = strip.resize((1, 1), Image.LANCZOS).getpixel((0, 0))
        sky_img = Image.merge("RGB", [ch.point(lambda v, d=sky[i] - mean[i]: max(0, min(255, v + d * 0.7))) for i, ch in enumerate(strip.split())])
        # у стыка – зеркало верхних 60 px фона, оно растворяется в полосе: шов не виден, кроны и крыши не обрезаны ровной линией
        top = Image.new("RGB", (1200, 300))
        top.paste(im.crop((0, 0, 1200, 60)).transpose(Image.FLIP_TOP_BOTTOM), (0, 240))
        fade = Image.linear_gradient("L").resize((1200, 300)).point(lambda v: max(0, (v - 200) * 255 // 55))
    top = Image.composite(top, sky_img, fade)
    out = Image.new("RGB", (1200, 1200))
    out.paste(top, (0, 0))
    out.paste(im, (0, 300))
    out.save(os.path.join(IMG, name + "_tall.webp"), quality=80, method=6)
    print(name, sky)
