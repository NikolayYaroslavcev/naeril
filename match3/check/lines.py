"""Все реплики всех глав и троп влезают в пергамент и у говорящих есть портрет: PYTHONUTF8=1 python check/lines.py
phone – то же в игре на телефоне (WebView переносит строки иначе, чем Chromium): сначала tools/phone/conn.sh и save.py backup, после – save.py restore."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()
# Реплики тропы показываются на экране тропы (карта выше места в деревне, пергамент ниже), остальные – в деревне.
JS = """()=>{const bad=[];
  const check=(n,l,show)=>{s.queue=[l];show();const t=document.querySelector('#text');
    if(t.scrollHeight>t.clientHeight+1)bad.push(`глава ${n+1}: не влезло ${t.scrollHeight}>${t.clientHeight}: ${l[1].slice(0,50)}`);
    const who=l[0].split('|')[0];if(who&&who!=='Голос в тумане'&&!document.querySelector('#talk img'))bad.push('нет портрета: '+who);};
  for(let n=0;n<CHAPTERS.length;n++){useChapter(n);s.inForest=false;
    for(const l of [...INTRO.flat(),...QUESTS.flatMap(q=>q.options.flatMap((_,i)=>q.done(i))),...ERRANDS.flatMap(e=>e.done),...(VILLAGE.teaser||[])])check(n,l,()=>talk(0));
    (TRAILS[n]||[]).forEach((x,i)=>{for(const l of [...(x.intro||[]),...(x.after||[]),...(x.outro||[]),...(x.choices||[]).flatMap(c=>c[2])])
      check(n,l,()=>{s.inForest=true;s.trailOf=n;s.trail=i;showForest()});});}
  // Просьба задания на главном экране деревни (пергамент ниже: под ним кнопка задания и уровня); ниже 600 px её обрезают 3 строками.
  for(let n=0;n<CHAPTERS.length;n++){useChapter(n);s.inForest=false;s.queue=[];s.sparks=99;s.level=0;
    for(const q of [...QUESTS,...ERRANDS]){home();document.querySelector('#text').textContent=q.text;const t=document.querySelector('#text');
      if(!document.querySelector('#do'))bad.push('нет кнопки задания на главном экране');
      if(getComputedStyle(t).webkitLineClamp==='none'&&t.scrollHeight>t.clientHeight+1)bad.push(`глава ${n+1}: просьба не влезла ${t.scrollHeight}>${t.clientHeight}: ${q.text.slice(0,50)}`);}}
  // Экран выбора варианта: просьба под карточками (обрезалась на ключевых выборах «посох удержит одно»).
  for(let n=0;n<CHAPTERS.length;n++){useChapter(n);
    for(const q of QUESTS){chooser(q.id);const t=document.querySelector('#text');
      if(t.scrollHeight>t.clientHeight+1)bad.push(`глава ${n+1}: просьба в выборе не влезла ${t.scrollHeight}>${t.clientHeight}: ${q.title}`);}}
  s.inForest=false;useChapter(0);return bad}"""
with sync_playwright() as p:
    if sys.argv[1:] == ["phone"]:
        pg = p.chromium.connect_over_cdp("http://localhost:9222").contexts[0].pages[0]
        bad = pg.evaluate(JS)
        sys.exit(print(pg.evaluate("[innerWidth, innerHeight]"), "ok" if not bad else "\n  ".join(["плохо:"] + bad)))
    b = p.chromium.launch()
    for w, h in [(390, 844), (320, 568), (406, 904), (360, 640)]:
        pg = b.new_page(viewport={"width": w, "height": h}); errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(PAGE); pg.click("#start")
        bad = pg.evaluate(JS)
        print(w, h, "ok" if not bad else "\n  ".join(["плохо:"] + bad), "| ошибки:", errors)
    b.close()
