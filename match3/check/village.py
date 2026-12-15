import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = sys.argv[1]; errors = []
PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()  # игра рядом с проверкой, в любой копии папки
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(PAGE); pg.click("#start"); pg.screenshot(path=f"{OUT}/e0.png")
    pg.evaluate("s.level=2;s.sparks=13;s.got={'ягода':80,'ракета':8,'терновник':25}")
    n = 0; overflow = []
    while True:
        while pg.is_visible("#next"):
            if pg.evaluate("document.querySelector('#text').scrollHeight>document.querySelector('#text').clientHeight+1"): overflow.append(pg.inner_text("#text"))
            pg.click("#next")
        if pg.is_visible("#forest"): break
        e = pg.evaluate("openErrands(s).filter(e=>(s.got[e.key]||0)>=e.need).map(e=>e.id)")
        pg.click("#quests")
        if e: pg.click(f"[data-errand={e[0]}]"); continue
        if n == 5: pg.screenshot(path=f"{OUT}/e1.png")
        q = pg.evaluate("openQuests(s)[0].id"); pg.click(f"[data-quest={q}]")
        k = pg.locator(".options button").count(); pg.locator(".options button").nth(n % k).click(); pg.click("#ok"); pg.click("#skipwipe"); pg.wait_for_timeout(700)
        if pg.is_visible("#skipact"): pg.click("#skipact"); pg.wait_for_timeout(600)  # действие руками после некоторых квестов
        n += 1  # новое задание: шаг «стереть туман»
    pg.wait_for_timeout(1100); pg.screenshot(path=f"{OUT}/e2.png"); print("quests", n, "overflow", overflow)
    pg.click("#stay"); pg.click("#go"); pg.wait_for_timeout(300); pg.screenshot(path=f"{OUT}/e3.png")
    pg.evaluate("g.cells[10]=piece('бомба');g.cells[12]=piece('ракета-');paint({type:'clear',cells:g.cells,fog:g.fog,goals:g.goals,moves:g.moves})"); pg.wait_for_timeout(300)
    pg.screenshot(path=f"{OUT}/e4.png")
    pg.evaluate("""()=>{localStorage.setItem(KEY,JSON.stringify({...newState(),got:{'ящик':7},log:[[0,'x']]}))}"""); pg.reload()
    print("old save:", pg.evaluate("s.got['терновник']"))
    pg.evaluate("""()=>{document.body.innerHTML='<div id=x style="display:grid;grid-template-columns:repeat(3,400px);gap:6px"></div>';
      const x=document.getElementById('x'); for(let pl=0;pl<3;pl++) for(let v=0;v<3;v++){const look={};QUESTS.filter(q=>q.place===pl).forEach(q=>look[q.id]=Math.min(v,q.options.length-1));
      x.insertAdjacentHTML('beforeend','<div style="height:300px">'+drawPlace(pl,look,v?['scarf','boat','flowers']:[])+'</div>')}}""")
    pg.set_viewport_size({"width": 1212, "height": 912}); pg.screenshot(path=f"{OUT}/ev.png"); print("errors", errors); b.close()
ims = [Image.open(f"{OUT}/e{i}.png").convert("RGB") for i in range(5)]
o = Image.new("RGB", (400 * 5, 844 + 10 + 700), "white")
for i, im in enumerate(ims): o.paste(im, (i * 400, 0))
v = Image.open(f"{OUT}/ev.png").convert("RGB"); v = v.resize((930, 700)); o.paste(v, (0, 854)); o.save(f"{OUT}/elf_sheet.png")
