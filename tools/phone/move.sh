#!/bin/bash
# move.sh: сделать ход настоящим свайпом. Как живой игрок: сначала стрела или сфера, потом ход рядом с помехой или врагом и фишкой нужного цвета, иначе первый попавшийся.
source "$(dirname "$0")/common.sh"
c=$(PYTHONUTF8=1 timeout 25 python "$HERE/ev.py" "(()=>{const sc=([a,b])=>[a,b].reduce((n,i)=>n+(isSpecial(g.cells[i])?5:0)+((g.goals[g.cells[i].kind]||0)>0?1:0)+2*g.cells.filter((p,j)=>p&&isBlocker(p)&&near(i,j)).length,0);const ms=allMoves(g);const m=ms.reduce((x,y)=>sc(y)>sc(x)?y:x,ms[0]);const r=document.querySelector('#board').getBoundingClientRect(),z=r.width/7;return m.map(i=>[Math.round((r.left+(i%7+.5)*z)*3),Math.round((r.top+((i/7|0)+.5)*z)*3)]).flat().join(' ')})()" | tr -d '"')
"$ADB" shell input swipe $c 120
