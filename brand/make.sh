#!/bin/sh
# make.sh MACAW: paints every picture of the brand anew, with the command that command/make.sh makes and nothing else, and compares with the digests
set -e
cd "$(dirname "$0")/.."
for f in emblem wordmark hero; do "$1" brand/$f.macaw; done
cd brand; [ "$2" = new ] && sha256sum *.png rodrick.ora > SHA256SUMS; sha256sum --check --strict SHA256SUMS
