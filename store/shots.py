"""Снимки экрана и картинки для Android-магазинов из самой игры: PYTHONUTF8=1 python store/shots.py [ru|en|tr]
Кладёт в store/out/ (для en и tr – в store/out/<язык>/): 1–7 shot_*.png (1080×1920), feature.png (1024×500, обложка Google Play), icon512.png.
Снимки в режиме магазина (window.STORE): без кнопки «Отчёт», как в сборке.
Запускать после новых картинок: снимки берут то, что сейчас в match3/img."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
LANG = sys.argv[1] if len(sys.argv) > 1 else "ru"
OUT = ROOT / "store/out" / ("" if LANG == "ru" else LANG)
OUT.mkdir(parents=True, exist_ok=True)
PAGE = (ROOT / "match3/index.html").as_uri() + "?lang=" + LANG

# Состояние игры перед каждым снимком: JS, затем что нажать.
SCREENS = [
    ("title", "s.log=[[0,'x']];startChapter(s,0);s.queue=[];save();showTitle()", []),
    ("village", "startChapter(s,0);s.level=LEVELS.length;QUESTS.forEach(q=>s.done[q.id]=0);s.ended=true;s.sparks=4;s.log=[[0,'x']];s.queue=[];save();showVillage()", []),
    ("talk", "startChapter(s,0);s.level=LEVELS.length;QUESTS.forEach(q=>s.done[q.id]=0);s.ended=true;s.sparks=4;s.log=[[0,'x']];s.queue=[QUESTS.flatMap(q=>q.done(0)).find(l=>l[0]&&l[0]!=='Наэриль'&&l[0]!=='Мох'&&l[1].length>50)];save();showVillage()", []),
    ("level", "startChapter(s,0);s.queue=[];s.done={};s.level=6;save();showVillage()", ["#go"]),
    ("trail", "startChapter(s,0);s.level=LEVELS.length;s.inForest=true;s.trailOf=0;s.trail=TRAIL.findIndex((x,i)=>i>1&&x.level);s.queue=[];save();showForest()", []),
    ("meeting", "startChapter(s,1);s.level=LEVELS.length;s.inForest=true;s.trailOf=1;s.trail=PASS.findIndex(x=>x.choices);s.queue=[];save();showForest()", []),
    ("fight", "startChapter(s,2);s.level=LEVELS.length;s.inForest=true;s.trailOf=2;s.trail=DARK.findIndex(x=>x.level&&x.level.enemy);s.queue=[];save();showForest()", ["#go"]),
]
# На поле – несколько бонусов, чтобы было видно стрелы и сферу.
BONUS = "['ракета-','ракета|','бомба'].forEach((k,i)=>{g.cells[23+i*2]=piece(k)});paint({type:'clear',cells:g.cells,fog:g.fog,goals:g.goals,moves:g.moves})"

with sync_playwright() as p:
    b = p.chromium.launch()
    errors = []
    pg = b.new_page(viewport={"width": 360, "height": 640}, device_scale_factor=3, reduced_motion="reduce")
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.add_init_script("window.STORE = true")
    pg.goto(PAGE)
    pg.wait_for_timeout(500)
    for i, (name, js, clicks) in enumerate(SCREENS, 1):
        pg.evaluate(js)
        pg.wait_for_timeout(300)
        for c in clicks:
            pg.click(c, force=True)
            pg.wait_for_timeout(400)
        if name in ("level", "fight"):
            pg.evaluate(BONUS)
        pg.wait_for_timeout(700)
        pg.screenshot(path=OUT / f"shot_{i}_{name}.png")
        pg.evaluate("if(g)leaveLevel()")
    # Обложка 1024×500: картина заставки и название вязью игры.
    art = (ROOT / "art/01_title.jpeg").as_uri()
    sub = "cyr" if LANG == "ru" else "lat"
    title, tag = {"ru": ("Наэриль", "тысяча лет пути"), "en": ("Naeril", "A Thousand-Year Journey"), "tr": ("Naeril", "Bin Yıllık Yolculuk")}[LANG]
    font = (ROOT / f"match3/fonts/greatvibes-{sub}.woff2").as_uri()
    alice = (ROOT / f"match3/fonts/alice-{sub}.woff2").as_uri()
    fg = b.new_page(viewport={"width": 1024, "height": 500})
    page = OUT / "_feature.html"  # из файла, а не set_content: с about:blank картинка и шрифты по file:// не грузятся
    page.write_text(f"""<meta charset="utf-8"><style>@font-face{{font-family:V;src:url({font})}}@font-face{{font-family:A;src:url({alice})}}
      body{{margin:0;width:1024px;height:500px;background:url({art}) center 38%/cover;display:flex;flex-direction:column;justify-content:center;padding-left:64px;box-sizing:border-box;
      font-family:A}} h1{{font:400 120px/1 V;margin:0;color:#fff7e0;text-shadow:0 0 18px #000c,0 0 40px #0008}}
      p{{margin:6px 0 0 8px;font-size:34px;color:#fff3d0;text-shadow:0 0 12px #000}}</style><h1>{title}</h1><p>{tag}</p>""", encoding="utf-8")
    fg.goto(page.as_uri()); fg.evaluate("document.fonts.ready"); fg.wait_for_timeout(600)
    fg.screenshot(path=OUT / "feature.png"); page.unlink()
    b.close()

Image.open(ROOT / "art/10_icon.jpeg").convert("RGB").resize((512, 512), Image.LANCZOS).save(OUT / "icon512.png")
print("готово:", sorted(x.name for x in OUT.iterdir()), "ошибки:", errors)
