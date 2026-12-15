#!/bin/bash
# perf.sh [ходов]: замер плавности на поле: сделать ходы (move.sh) и вывести кадры дольше 34 мс и длинные задачи (>50 мс) с временем от начала замера.
# Во время хода отладчик не трогает страницу: запись идёт в самой игре, читается после.
source "$(dirname "$0")/common.sh"
E() { PYTHONUTF8=1 timeout 25 python "$HERE/ev.py" "$1"; }
E '(()=>{const P=window.__perf={t0:performance.now(),f:[],lt:[]};let last=0;const step=(t)=>{if(last)P.f.push([Math.round(last-P.t0),Math.round(t-last)]);last=t;if(t-P.t0<60000)requestAnimationFrame(step)};requestAnimationFrame(step);try{new PerformanceObserver(l=>l.getEntries().forEach(e=>P.lt.push([Math.round(e.startTime-P.t0),Math.round(e.duration)]))).observe({type:"longtask",buffered:false})}catch(e){P.lt.push("нет longtask")}return 1})()' >/dev/null
for i in $(seq ${1:-3}); do "$HERE/move.sh"; sleep 2.5; done
E '(()=>{const P=window.__perf,f=P.f.filter(x=>x[1]>34);return {кадров:P.f.length,средний:Math.round(P.f.reduce((a,x)=>a+x[1],0)/P.f.length),долгие:f.slice(0,40),длинные_задачи:P.lt.slice(0,30)}})()' | tr -d '\r\n '
echo
