#!/bin/bash
# shot.sh имя: снимок экрана телефона, уменьшенный вдвое, в out/имя.jpg. Координаты на снимке × 2/3 = CSS-пиксели.
source "$(dirname "$0")/common.sh"
"$ADB" exec-out screencap -p > "$OUT/raw.png" && python -c "from PIL import Image;i=Image.open(r'$OUT/raw.png');i.resize((i.width//2,i.height//2)).convert('RGB').save(r'$OUT/$1.jpg',quality=80)" && echo "$OUT/$1.jpg"
