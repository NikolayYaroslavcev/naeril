#!/bin/bash
# talk.sh: листать реплики настоящими касаниями «Дальше», пока они есть; печатает, сколько пролистано.
source "$(dirname "$0")/common.sh"
n=0; while "$HERE/btn.sh" '#next' >/dev/null 2>&1; do n=$((n+1)); sleep 0.7; [ $n -gt 40 ] && break; done; echo "реплик: $n"
