#!/bin/bash
# play.sh [ходов]: играть уровень настоящими свайпами (move.sh), пока он не кончится или не выйдет число ходов; в конце цели и ходы.
source "$(dirname "$0")/common.sh"
for i in $(seq ${1:-60}); do
  st=$(PYTHONUTF8=1 timeout 25 python "$HERE/ev.py" 'g&&!busy?status(g):(g?"busy":"none")' | tr -d '"')
  [ "$st" = busy ] && { sleep 0.5; continue; }
  [ "$st" != play ] && break
  "$HERE/move.sh"; sleep 1.2
done
PYTHONUTF8=1 timeout 25 python "$HERE/ev.py" '[g&&status(g), g&&g.moves, g&&g.goals]' | tr -d '\n '; echo
