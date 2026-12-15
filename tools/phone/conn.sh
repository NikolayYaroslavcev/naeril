#!/bin/bash
# conn.sh: запустить игру на телефоне и пробросить отладчик WebView на localhost:9222. Сокет меняется после каждой установки APK.
source "$(dirname "$0")/common.sh"
"$ADB" shell monkey -p com.pokapomnyat.game -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
for i in $(seq 15); do S=$("$ADB" shell cat /proc/net/unix | grep -o 'webview_devtools_remote_[0-9]*' | head -1); [ -n "$S" ] && break; sleep 1; done
[ -z "$S" ] && { echo "нет сокета отладчика: игра не запустилась?"; exit 1; }; sleep 1
"$ADB" forward --remove-all; "$ADB" forward tcp:9222 localabstract:$S && echo "$S"
