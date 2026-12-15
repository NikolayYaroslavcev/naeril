#!/bin/bash
# trail.sh [вариант]: пройти тропу до конца: реплики листать, камни подставлять победой (бой с врагом играется по-настоящему, SKIP_FIGHT=1 – тоже подставить), во встречах нажимать вариант (по кругу с данного), привал – «Идти дальше».
# Останавливается в конце тропы и печатает, что прошёл. Камни, которые надо сыграть по-настоящему, играть до запуска.
source "$(dirname "$0")/common.sh"
E() { PYTHONUTF8=1 timeout 25 python "$HERE/ev.py" "$1" | tr -d '\r\n"'; }
k=${1:-0}
for i in $(seq 80); do
  "$HERE/talk.sh" >/dev/null
  st=$(E '!document.getElementById("level").hidden?"result":document.querySelector("#village:not([hidden]) #go")?(path(s)[s.trail].level?"level":"rest"):document.querySelector(".choice")?"choice":"end"')
  case $st in
    result) "$HERE/btn.sh" '#home'; sleep 1.2;;
    level) "$HERE/btn.sh" '#go'; sleep 1.2; if [ -z "$SKIP_FIGHT" ] && [ "$(E 'g&&enemy?1:0')" = 1 ]; then echo "бой: $("$HERE/play.sh" 40)"; else E 'for(const k in g.goals)g.goals[k]=0;finish();1' >/dev/null; fi; sleep 1; "$HERE/btn.sh" '#home'; sleep 1.5; echo "камень $(E 's.trail')";;
    rest) "$HERE/btn.sh" '#go'; sleep 1.2; echo привал;;
    choice) n=$(E 'document.querySelectorAll(".choice").length'); "$HERE/btn.sh" '.choice' $((k % n)); echo "встреча: вариант $((k % n)) – $(E 'path(s)[s.trail-1]?.title')"; k=$((k+1)); sleep 1.2;;
    end) echo "конец: $(E 'document.getElementById("panel").innerText.slice(0,120)')"; break;;
  esac
done
