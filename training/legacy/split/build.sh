set -eu
mkdir -p bin
gcc -O3 -march=x86-64 -static -s -fopenmp -DSOLO_DISTRIBUTION -DHORIZON=8 greedy.c -lm -o bin/excess
