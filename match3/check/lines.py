"""Все реплики всех глав и троп влезают в пергамент и у говорящих есть портрет: PYTHONUTF8=1 python check/lines.py
phone – то же в игре на телефоне (WebView переносит строки иначе, чем Chromium): сначала tools/phone/conn.sh и save.py backup, после – save.py restore."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

PAGE = (Path(__file__).resolve().parent.parent / "index.html").as_uri()
EN = next((a for a in sys.argv[1:] if a in ("en", "tr")), "")  # перевод (en, tr) на экране тоже влезает, и нет непереведённых строк
if EN: PAGE += "?lang=" + EN
# Реплики тропы показываются на экране тропы (карта выше места в деревне, пергамент ниже), остальные – в деревне.
JS = """async()=>{const bad=[];const T=()=>{if(typeof trNode==="function"&&LANG!=="ru")trNode(document.body)};
  // Портреты загружаются заранее: без них пергамент шире, и реплика, которая на телефоне не влезает, проходила проверку.
  const faces=[...new Set([...Object.values(PORTRAITS),...Object.values(MOODS),...Object.values(VEDAN),...Object.values(SHANTI)])];
  await Promise.all(faces.map(f=>{const i=new Image();i.src=`img/${f}.webp`;return i.decode().catch(()=>{})}));
  const check=(n,l,show)=>{s.queue=[l];show();T();const t=document.querySelector('#text');
    if(t.scrollHeight>t.clientHeight+1)bad.push(`глава ${n+1}: не влезло ${t.scrollHeight}>${t.clientHeight}: ${l[1].slice(0,50)}`);
    const who=l[0].split('|')[0];if(who&&who!=='Голос в тумане'&&!document.querySelector('#talk img'))bad.push('нет портрета: '+who);};
  for(let n=0;n<CHAPTERS.length;n++){useChapter(n);s.inForest=false;
    for(const l of [...INTRO.flat(),...QUESTS.flatMap(q=>q.options.flatMap((_,i)=>q.done(i))),...ERRANDS.flatMap(e=>e.done),...(VILLAGE.teaser||[])])check(n,l,()=>talk(0));
    // Ответы на встрече идут, как в choose(): с картинкой существа (вид встречи, пергамент ниже) и уже на следующей остановке.
    (TRAILS[n]||[]).forEach((x,i)=>{for(const [l,at] of [...[...(x.intro||[]),...(x.after||[])].map(l=>[l,i]),
        ...(x.choices||[]).flatMap(c=>[...c[2],...(x.outro||[])].map(([w,t,sh=c[3]||x.pic])=>[[w,t,sh],i+1])),...(x.choices?[]:(x.outro||[]).map(l=>[l,i]))])
      check(n,l,()=>{s.inForest=true;s.trailOf=n;s.trail=Math.min(at,TRAILS[n].length-1);showForest()});});}
  // Просьба задания на главном экране деревни (пергамент ниже: под ним кнопка задания и уровня); ниже 600 px её обрезают 3 строками.
  for(let n=0;n<CHAPTERS.length;n++){useChapter(n);s.inForest=false;s.queue=[];s.sparks=99;s.level=0;s.done={};s.ended=false;
    for(const q of [...QUESTS,...ERRANDS]){home();document.querySelector('#text').textContent=q.text;T();const t=document.querySelector('#text');
      if(!document.querySelector('#do'))bad.push('нет кнопки задания на главном экране');
      if(getComputedStyle(t).webkitLineClamp==='none'&&t.scrollHeight>t.clientHeight+1)bad.push(`глава ${n+1}: просьба не влезла ${t.scrollHeight}>${t.clientHeight}: ${q.text.slice(0,50)}`);}}
  // Экран выбора варианта: просьба под карточками (обрезалась на ключевых выборах «посох удержит одно»).
  for(let n=0;n<CHAPTERS.length;n++){useChapter(n);
    for(const q of QUESTS){chooser(q.id);T();const t=document.querySelector('#text');
      if(t.scrollHeight>t.clientHeight+1)bad.push(`глава ${n+1}: просьба в выборе не влезла ${t.scrollHeight}>${t.clientHeight}: ${q.title}`);}}
  s.inForest=false;useChapter(0);return bad}"""
with sync_playwright() as p:
    if sys.argv[1:2] == ["phone"]:
        pg = p.chromium.connect_over_cdp("http://localhost:9222").contexts[0].pages[0]
        if EN:  # язык выбирается при запуске: перезапуск страницы WebView с ?lang=
            pg.goto(pg.url.split("?")[0] + "?lang=" + EN); pg.click("#start")
        bad = pg.evaluate(JS)
        if EN: print("язык:", pg.evaluate("LANG"), "| без перевода:", pg.evaluate("[...I18N_MISS].length"))
        sys.exit(print(pg.evaluate("[innerWidth, innerHeight]"), "ok" if not bad else "\n  ".join(["плохо:"] + bad)))
    b = p.chromium.launch()
    # «телефон»: Xiaomi 406×904 с системными отступами (строка состояния 41 px, полоска жестов 16 px): Chromium их не знает,
    # а на телефоне из-за них пергамент ниже и реплики, прошедшие проверку, не влезали.
    for w, h, inset in [(390, 844, 0), (320, 568, 0), (406, 904, 0), (360, 640, 0), (406, 904, 1)]:
        pg = b.new_page(viewport={"width": w, "height": h}); errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(PAGE)
        if inset: pg.add_style_tag(content="main { padding-top: 41px !important; padding-bottom: 26px !important; }")
        pg.click("#start")
        bad = pg.evaluate(JS)
        print(w, h, "телефон" if inset else "", "ok" if not bad else "\n  ".join(["плохо:"] + bad), "| ошибки:", errors)
        miss = pg.evaluate("typeof I18N_MISS === 'undefined' ? [] : [...I18N_MISS]") if EN else []
        if miss: print("  без перевода:", len(miss), *miss[:40], sep="\n    ")
    b.close()
