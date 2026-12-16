"""full.py [new]: пройти игру на телефоне настоящими касаниями от текущего места до конца (new – с нуля, сохранение стирается: сначала save.py backup).
Реплики листает, туман стирает, действия руками делает, вид построек выбирает по кругу, уровни играет свайпами как живой игрок
(сначала бонусы и пары бонусов); два проигрыша подряд – уровень засчитывается, в журнал «бот не прошёл».
Пишет out/full.log: реплики, выборы, итоги уровней, замечания lint.py; снимки out/f_*.jpg на кадрах, действиях и первом экране каждого вида.
Нужен conn.sh. Запуск: PYTHONUTF8=1 python full.py [new]"""
import os, re, subprocess, sys, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
ADB = os.path.join(os.environ["LOCALAPPDATA"], "Android", "Sdk", "platform-tools", "adb.exe")
LOG = open(os.path.join(OUT, "full.log"), "w", encoding="utf8")
LINT = re.search(r'JS = r"""(.*?)"""', open(os.path.join(HERE, "lint.py"), encoding="utf8").read(), re.S).group(1)


def log(*a):
    line = " ".join(str(x) for x in a)
    print(line, flush=True)
    LOG.write(line + "\n"); LOG.flush()


def adb(*a):
    subprocess.run([ADB, "shell", "input", *map(str, a)], check=False)


def shot(name):
    raw = os.path.join(OUT, "raw.png")
    with open(raw, "wb") as f:
        f.write(subprocess.run([ADB, "exec-out", "screencap", "-p"], capture_output=True).stdout)
    from PIL import Image
    i = Image.open(raw)
    i.resize((i.width // 2, i.height // 2)).convert("RGB").save(os.path.join(OUT, f"f_{name}.jpg"), quality=75)


SCREEN = r"""(()=>{const q=x=>document.querySelector(x);const v=e=>!!e&&e.offsetParent!==null;
const c=e=>{e.scrollIntoView({block:'nearest'});const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]};
const dpr=devicePixelRatio;
if(!q('#level').hidden&&!q('#result').hidden)return {k:'result',again:v(q('#again'))?c(q('#again')):null,home:c(q('#home'))};
if(!q('#level').hidden)return {k:busy?'busy':'level',m:g&&g.moves,t:Date.now()>>12};
const w=q('canvas.wipe');if(w){const r=w.getBoundingClientRect();return {k:'wipe',r:[r.x,r.y,r.width,r.height]}}
const a=q('#places .act');if(a){const t=a.querySelector('.token'),g=a.querySelector('.goal'),rg=a.querySelector('.ring');
  return {k:'act',sparks:[...a.querySelectorAll('.spark:not(.on)')].map(c),token:t&&c(t),goal:g&&c(g),ring:rg&&c(rg)}}
if(v(q('#next')))return {k:'talk',who:q('#who').innerText,text:q('#text').innerText,cg:(q('#places .cg')||{}).dataset?.cg||'',at:c(q('#next'))};
if(v(q('#ok'))){const o=[...document.querySelectorAll('.options button')];return {k:'choose',title:q('#panel h2').innerText,opts:o.map(b=>b.innerText),pos:o.map(c),ok:c(q('#ok'))}}
if(v(q('#start')))return {k:'start',at:c(q('#start'))};
const ch=[...document.querySelectorAll('.choice')].filter(v);if(ch.length)return {k:'meet',where:q('#where').innerText,opts:ch.map(b=>b.innerText),pos:ch.map(c)};
for(const id of ['#enter','#do','#go','#forest'])if(v(q(id)))return {k:id.slice(1),label:q(id).innerText,at:c(q(id)),where:q('#where').innerText,text:(q('#text')||{}).innerText||''};
return {k:'end',where:q('#where').innerText,text:q('#panel').innerText.slice(0,300)}})()"""

MOVE = r"""(()=>{const sc=([a,b])=>[a,b].reduce((n,i)=>n+(isSpecial(g.cells[i])?5:0)+((g.goals[g.cells[i].kind]||0)>0?1:0)+2*g.cells.filter((p,j)=>p&&isBlocker(p)&&near(i,j)).length,0);
const ms=allMoves(g);if(!ms.length)return null;const m=ms.reduce((x,y)=>sc(y)>sc(x)?y:x,ms[0]);const r=document.querySelector('#board').getBoundingClientRect(),z=r.width/7;
const pair=m[0]!==m[1]&&isSpecial(g.cells[m[0]])&&isSpecial(g.cells[m[1]]);
return {pair,xy:m.map(i=>[(r.left+(i%7+.5)*z),(r.top+((i/7|0)+.5)*z)]).flat()}})()"""


def main():
    with sync_playwright() as p:
        pg = p.chromium.connect_over_cdp("http://localhost:9222").contexts[0].pages[0]
        pg.on("pageerror", lambda e: log("!! ошибка JS:", e))
        pg.on("console", lambda m: m.type == "error" and log("!! console:", m.text))
        k = pg.evaluate("devicePixelRatio")
        tap = lambda xy: adb("tap", round(xy[0] * k), round(xy[1] * k))
        if sys.argv[1:] == ["new"]:
            pg.evaluate("localStorage.removeItem('poka-pomnyat-match3');location.reload()")
            time.sleep(3)
        seen, issues, last, same, losses, n_choice, n_meet, cg = set(), set(), None, 0, 0, 0, 0, None
        for step in range(5000):
            st = pg.evaluate(SCREEN)
            kind = st["k"]
            sig = str(st)
            same = same + 1 if sig == last else 0
            last = sig
            if same > (60 if kind == "busy" else 6):
                log("!! экран не меняется:", sig[:200]); shot(f"stuck{step}"); break
            if kind in ("talk", "choose", "do", "go", "forest", "enter", "meet"):
                for x in pg.evaluate(LINT):
                    if not x.startswith("глава") and x not in issues:
                        issues.add(x); log("!! lint:", x, "|", st.get("text", st.get("title", ""))[:60]); shot(f"lint{step}")
            first = kind not in seen
            seen.add(kind)
            if kind == "busy":
                time.sleep(0.4); continue
            if kind == "result":
                won = pg.evaluate("status(g)") == "win"
                info = pg.evaluate("[levelName(), g.moves, JSON.stringify(g.goals)]")
                if won:
                    losses = 0; log(f"   уровень {info[0]}: победа, осталось ходов {info[1]}")
                    tap(st["home"])
                else:
                    losses += 1; log(f"   уровень {info[0]}: проигрыш {losses}, не хватило {info[2]}")
                    tap(st["again"] or st["home"])
                time.sleep(1.5); continue
            if kind == "level":
                if losses >= 2:
                    log("   бот не прошёл дважды: засчитываю"); pg.evaluate("for(const k in g.goals)g.goals[k]=0;finish();1"); losses = 0; time.sleep(1); continue
                if first: shot(f"level{step}")
                m = pg.evaluate(MOVE)
                if not m: time.sleep(0.5); continue
                if m["pair"]: log("   пара бонусов!")
                x1, y1, x2, y2 = [round(v * k) for v in m["xy"]]
                adb("swipe", x1, y1, x2, y2, 120); time.sleep(0.9); continue
            if kind == "talk":
                if st["cg"] != cg and st["cg"]:
                    shot(st["cg"])
                cg = st["cg"]
                log(f"{st['who'] or '—'}: {st['text']}")
                tap(st["at"]); time.sleep(0.6); continue
            if kind == "wipe":
                x, y, w, h = st["r"]
                for f in (0.2, 0.4, 0.6, 0.8, 0.3, 0.7):  # как игрок: трёт, пока туман не начал таять; лишний свайп листал бы место вбок
                    if pg.evaluate("!document.querySelector('canvas.wipe') || document.querySelector('canvas.wipe').style.opacity === '0'"): break
                    adb("swipe", round((x + 10) * k), round((y + h * f) * k), round((x + w - 10) * k), round((y + h * f) * k), 250)
                log("   туман стёрт"); time.sleep(1); continue
            if kind == "act":
                shot(f"act{step}")
                if st["sparks"]:
                    for xy in st["sparks"]: tap(xy); time.sleep(0.3)
                    log("   действие: огоньки")
                elif st["token"]:
                    t, gl = st["token"], st["goal"]
                    adb("swipe", round(t[0] * k), round(t[1] * k), round(gl[0] * k), round(gl[1] * k), 900); log("   действие: донести")
                elif st["ring"]:
                    r = st["ring"]; adb("swipe", round(r[0] * k), round(r[1] * k), round(r[0] * k), round(r[1] * k), 2600); log("   действие: удержать")
                time.sleep(1.5); continue
            if kind == "choose":
                i = n_choice % len(st["opts"]); n_choice += 1
                if first: shot(f"choose{step}")
                log(f"   задание «{st['title']}»: {st['opts'][i]} (из {', '.join(st['opts'])})")
                tap(st["pos"][i]); time.sleep(0.8); tap(st["ok"]); time.sleep(1.5); continue
            if kind == "meet":
                i = n_meet % len(st["opts"]); n_meet += 1
                log(f"   встреча {st['where']}: {st['opts'][i]}")
                tap(st["pos"][i]); time.sleep(1.2); continue
            if kind == "end":
                log("== конец:", st["where"], "|", st["text"]); shot("end"); break
            if kind == "start" or first:
                pass
            log(f"   [{kind}] {st.get('label', '')} – {st.get('where', '')}")
            tap(st["at"]); time.sleep(1.5)
        log("замечаний lint:", len(issues))


main()
