# Общее для скриптов телефона: adb и папка снимков. Подключается через source.
export MSYS_NO_PATHCONV=1
ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -W 2>/dev/null || pwd)"
OUT="$HERE/out"; mkdir -p "$OUT"
