#!/bin/bash
# btn.sh 'селектор' [n]: настоящее касание по центру n-го (с 0) видимого элемента, например btn.sh '#next' или btn.sh '.options button' 1.
# JS для ev.py писать в одинарных кавычках: в двойных bash примет $('id') за команду и запустит Windows start.
source "$(dirname "$0")/common.sh"
c=$(PYTHONUTF8=1 timeout 25 python "$HERE/ev.py" "(()=>{const e=[...document.querySelectorAll('$1')].filter(e=>e.offsetParent)[${2:-0}];if(!e)return '';const r=e.getBoundingClientRect();return Math.round((r.x+r.width/2)*3)+' '+Math.round((r.y+r.height/2)*3)})()" | tr -d '"')
[ -z "$c" ] && { echo "нет элемента $1"; exit 1; }
"$ADB" shell input tap $c
