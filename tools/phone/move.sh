#!/bin/bash
# move.sh: найти на поле допустимый ход и сделать его настоящим свайпом.
source "$(dirname "$0")/common.sh"
c=$(PYTHONUTF8=1 python "$HERE/ev.py" "(()=>{const m=allMoves(g).find(([a,b])=>a!==b);const r=document.querySelector('#board').getBoundingClientRect(),z=r.width/7;return m.map(i=>[Math.round((r.left+(i%7+.5)*z)*3),Math.round((r.top+((i/7|0)+.5)*z)*3)]).flat().join(' ')})()" | tr -d '"')
"$ADB" shell input swipe $c 120
