#!/bin/sh
# to_system.sh HUMBOLDT TAILORBIRD-OS: puts Macaw into the folder macaw/ of the system: the program in one text, and the functions for its hall
set -e
cd "$(dirname "$0")/.."
C="base doc show adjust tools paint path letters filter mend move do act packing pixels_in pixels_out zip file"
A="state parts view panels menus cards hand taylor files main"
L=""; for f in $C; do L="$L,core/$f.txt"; done; for f in $A; do L="$L,app/$f.txt"; done
mkdir -p "$2/macaw/kernels"
"$1" run tools/gather.txt "=${L#,}" --read . --steps 100000000000 --output "$2/macaw/macaw.txt"
rm -f "$2"/macaw/kernels/*.txt
cp kernels/[0-9]_*.txt "$2/macaw/kernels/"
cp brand/window.png "$2/macaw/rodrick.png"
cp brand/macaw.icon "$2/assets/icons/macaw.icon"
