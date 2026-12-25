# make.sh CANARY HUMBOLDT OUT: the functions of kernels/, checked, and a humboldt command that has them (OUT), and OUT.canary, the module
set -e
cd "$(dirname "$0")/../kernels"
# nothing old stays behind when something goes wrong
rm -f "$3" "$3.canary"
"$1" make [0-9]_*.txt -o "$3.canary"
"$1" humboldt "$3.canary" "$2" -o "$3" 2>&1 | grep -v "is left out" || true
chmod +x "$3"
