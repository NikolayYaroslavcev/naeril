"""lint.py: проверить текущий экран телефона: мелкие кнопки, обрезанный текст, кнопки за краем, прокрутка реплики, битые картинки, состояние."""
import os, sys
from playwright.sync_api import sync_playwright
JS = r"""(()=>{const out=[];const W=innerWidth,H=innerHeight;
const vis=e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);return r.width>0&&r.height>0&&cs.visibility!=='hidden'&&cs.opacity!=='0'};
for(const e of document.querySelectorAll('body *')){if(!vis(e))continue;const r=e.getBoundingClientRect();const id=e.tagName+(e.id?'#'+e.id:'');
 if(e.tagName=='BUTTON'&&(r.height<40||r.width<40))out.push('мелкая кнопка '+id+' '+Math.round(r.width)+'x'+Math.round(r.height)+' '+e.innerText.slice(0,20));
 if(e.children.length==0&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflowX!='visible')out.push('обрезано '+id+' '+e.innerText.slice(0,30));
 if(e.tagName=='BUTTON'&&(r.right>W+1||r.left<-1||r.bottom>H+1))out.push('кнопка за краем '+id+' '+e.innerText.slice(0,20));}
const t=document.querySelector('#text');if(t&&vis(t)&&t.scrollHeight>t.clientHeight+1)out.push('реплика не влезла '+t.scrollHeight+'>'+t.clientHeight);
const broken=[...document.images].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src.split('/').pop());if(broken.length)out.push('битые картинки '+broken);
if(document.documentElement.scrollHeight>H)out.push('страница прокручивается');
out.push(`глава ${s.chapter+1}, уровень ${s.level}, тропа ${s.inForest?s.trail:'-'}, искры ${s.sparks}, реплик в очереди ${(s.queue||[]).length}`);
return out})()"""
with sync_playwright() as p:
    try: pg = p.chromium.connect_over_cdp("http://localhost:9222").contexts[0].pages[0]
    except Exception: sys.exit("нет связи с отладчиком: запустите conn.sh")
    print("\n".join(pg.evaluate(JS)))
