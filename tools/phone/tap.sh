#!/bin/bash
# tap.sh x y: настоящее касание в CSS-пикселях (у телефона devicePixelRatio 3).
source "$(dirname "$0")/common.sh"
"$ADB" shell input tap $(( $1 * 3 )) $(( $2 * 3 ))
