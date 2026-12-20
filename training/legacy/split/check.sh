set -eu
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
gcc -g -O1 -fsanitize=address,undefined -fno-sanitize-recover=all -fopenmp -DSOLO_DISTRIBUTION -DHORIZON=8 test.c -lm -o "$tmp"
ASAN_OPTIONS=detect_leaks=0 "$tmp"
