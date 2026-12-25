#!/bin/sh
# make.sh CANARY HUMBOLDT HUMBOLDT-FOLDER OUT: the command `macaw` for Linux. HUMBOLDT is a plain humboldt command, HUMBOLDT-FOLDER has its sources (src/build.hb)
set -e
cd "$(dirname "$0")/.."
mkdir -p build; B="$PWD/build"
[ -f "$B/m.humboldt.canary" ] && [ -z "$(find kernels -newer "$B/m.humboldt.canary" -name '[0-9]_*.txt')" ] || sh tools/make.sh "$1" "$2" "$B/m.humboldt"
C="base doc show adjust tools paint path letters filter mend move do act packing pixels_in pixels_out zip file"
L=""; for f in $C; do L="$L,core/$f.txt"; done
"$2" run command/page.txt guide/commands.md --output "$B/page_.txt"
"$2" run tools/gather.txt "=${L#,},build/page_.txt,command/engine.txt" --read . --steps 100000000000 --output "$B/engine_.txt"
"$2" make "$B/engine_.txt" "$B/engine.hb" > /dev/null
"$2" make command/front.txt "$B/front.hb" > /dev/null
"$2" run command/fonts.txt fonts/IBMPlexSans-Regular.ttf fonts/IBMPlexSans-SemiBold.ttf fonts/IBMPlexMono-Regular.ttf fonts/IBMPlexSerif-Medium.ttf --output "$B/fonts.bin"
# the functions in Canary come out of the command that has them
"$B/m.humboldt" run command/pack.txt "$B/front.hb" "$B/engine.hb" "$B/fonts.bin" --allow programs --steps 100000000000 --memory 800000000 --output "$B/archive"
rm -f "$4"
"$2" run "$3/src/build.hb" "$B/archive" --read "$3/src" --allow programs --steps 100000000000 --memory 800000000 --output "$4" --executable
