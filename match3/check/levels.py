import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
from standin import failed  # картинки с заглушкой не считаются ошибкой
OUT = sys.argv[1]; errors = []; shots = []
PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()  # игра рядом с проверкой, в любой копии папки
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(320, 568), (390, 844), (1280, 800)]:
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.on("pageerror", lambda e: errors.append(str(e))); pg.on("requestfailed", failed(errors))
        def shot(n):
            f = f"{OUT}/a_{w}_{n}.png"; pg.wait_for_timeout(250); pg.screenshot(path=f); shots.append(f)
        pg.goto(PAGE); pg.click("#start")
        # все реплики: влезают ли, есть ли портрет
        bad = pg.evaluate("""()=>{const all=[...INTRO.flat(),...QUESTS.flatMap(q=>q.options.flatMap((_,i)=>q.done(i))),...ERRANDS.flatMap(e=>e.done)];const bad=[];
          for(const l of all){s.queue=[l];talk(0);const t=document.querySelector('#text');if(t.scrollHeight>t.clientHeight+1)bad.push('scroll '+t.scrollHeight+'>'+t.clientHeight+' '+l[1].slice(0,40));
          if(l[0]&&!document.querySelector('#talk img'))bad.push('no portrait '+l[0]);}
          s.queue=[...INTRO[0]];talk(0);return bad}""")
        print(w, h, "bad:", bad)
        pg.click("#next"); pg.click("#next"); shot(1)
        pg.evaluate("s.queue=[];s.mossTold=true;s.level=6;showVillage()"); pg.click("#go")
        pg.evaluate("['ракета-','ракета|','бомба','гриб'].forEach((k,i)=>{g.cells[9+i]=piece(k)});paint({type:'clear',cells:g.cells,fog:g.fog,goals:g.goals,moves:g.moves})")
        shot(2)
        # перетаскивание мышью
        m = pg.evaluate("(()=>{const m=allMoves(g).find(([a,b])=>a!==b);const r=document.querySelector('#board').getBoundingClientRect(),z=r.width/7;return m.map(i=>[r.left+(i%7+.5)*z,r.top+((i/7|0)+.5)*z])})()")
        before = pg.evaluate("g.moves"); pg.mouse.move(*m[0]); pg.mouse.down(); pg.mouse.move(*m[1], steps=5); pg.mouse.up(); pg.wait_for_timeout(2500)
        print("drag:", before, "->", pg.evaluate("g.moves"))
        pg.evaluate("for(const k in g.goals)g.goals[k]=0;finish()"); pg.wait_for_timeout(700); shot(3)
        print("overflow", pg.evaluate("[document.documentElement.scrollWidth>innerWidth,document.documentElement.scrollHeight>innerHeight]"),
              "broken", pg.evaluate("[...document.images].filter(i=>!i.naturalWidth).length"))
    print("errors", errors); b.close()
ims = [Image.open(f).convert("RGB") for f in shots]
for i in ims: i.thumbnail((620, 760))
o = Image.new("RGB", (sum(i.width + 8 for i in ims[:6]), 770 + 400), "white"); x = 0
for i in ims[:6]: o.paste(i, (x, 0)); x += i.width + 8
x = 0
for i in ims[6:]: o.paste(i, (x, 775)); x += i.width + 8
o.save(f"{OUT}/art_sheet.png")
