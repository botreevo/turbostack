#define CNN_LIBRARY
#define CNN_RBF
#include "cnn.c"
#include <time.h>
enum { N = B * 2 };
static Board trajectory[3 * N];
static int ids[3*N];
#include "curve.h"
static double td_points[3*N];
static int remaining[3*N];
static void labels(int count){
  int final_score=0;
  for(int i=count-1;i>=0;i--){
    Board *b=trajectory+i;
    if(b->finished){
      final_score=b->score;
      td_points[i]=0;
    }else{
      td_points[i]=b[1].score-b->score + value(b+1)/HORIZON +
                   (1.-1./HORIZON)*td_points[i+1];
    }
    remaining[i]=final_score-b->score;
  }
}
static void excess_labels(float *out,int points){
  for(int k=0;k<ScoreBins;k++)out[k]=fmaxf(0,points-1000*k)*.001f;
}
static void measure(int depth, int seed, int it, int n, int offset, double cpu) {
  Board start = {.linesMax = 130};
  if(n>=1000){
    float curve[41]; predict(&start,curve);
    FILE *f=fopen("forecast.csv","w");
    if(!f)abort();
    for(int k=0;k<=40;k++)fprintf(f,"%d,%.9g\n",k,curve[k]);
    if(fclose(f))abort();
  }
  double score = 0, lines = 0, finish = 0;
  for (int j = 0; j < n; j++) {
    Pieces rng = {offset + j};
    Board b = start;
    while (!b.finished)
      advance(&b, nextPiece(&rng), NULL);
    score += b.score;
    lines += b.linesCleared;
    finish += b.linesCleared >= 130;
    if (n >= 1000)
      fprintf(stderr, "%d,%d,%d,%d,%d,%d\n", depth, seed, it, offset + j, b.score, b.linesCleared);
  }
  printf("%d,%d,%d,%d,%.2f,%.3f,%.3f,%.2f,%.3f\n", depth, seed, it, n, score / n, lines / n, finish / n,
         value(&start), cpu);
  fflush(stdout);
}
int main(int argc, char **argv) {
#ifdef SOLO_DISTRIBUTION
  if (argc != 4 || atoi(argv[1]) != -1)
#else
  if (argc != 4 && argc != 5)
#endif
    return 2;
  int depth = atoi(argv[1]), seed = atoi(argv[2]), limit = atoi(argv[3]);
  initTables();
  initBasis();
  emaPlayer = 1;
  s.magic = MAGIC;
  s.depth = s.reps = 1;
  Pieces init = {seed}, shuffle = {4567 + seed};
  for (int j = 0; j < H; j++) {
    for (int i = 0; i < 10; i++)
      s.net.kernel[i][j] = .7 * (uniform(&init) - .5);
    for (int i = 0; i < F; i++)
      if (i < 4 * H || i >= F - 2)
        s.net.dense[i][j] = .3 * (uniform(&init) - .5);
  }
  s.target = s.net;
  build(&s.target, &slow);
  build(&s.net, &online);
  double cpu = 0;
  int begin = 0;
  if (argc == 5) {
    load(argv[4]);
    begin = s.iter;
    shuffle.state += 0x6D2B79F5u * N * begin;
    build(&s.net, &online);
    build(&s.target, &slow);
  }
  for (int r = begin; r <= limit; r++) {
    if ((r == 0 || r > begin) && (r % 250 == 0 || r == 10 || r == 30 || r == limit)) {
      measure(depth, seed, r, r == limit ? 1000 : 100, r == limit ? 8100001 : 8000001, cpu);
      char f[120];
      sprintf(f, "m%d-%d-%d.ckpt", depth, seed, r);
      if (r % 2000 == 0 || r == limit) {
#ifdef SOLO_DISTRIBUTION
        char path[160], temporary[168];
        snprintf(path, sizeof path, "%s.excess", f);
        snprintf(temporary, sizeof temporary, "%s.tmp", path);
        FILE *file = fopen(temporary, "wb");
        if (!file || fwrite(&score_target, sizeof score_target, 1, file) != 1 ||
            fwrite(&score_head, sizeof score_head, 1, file) != 1 ||
            fwrite(&score_first, sizeof score_first, 1, file) != 1 ||
            fwrite(&score_second, sizeof score_second, 1, file) != 1 ||
            fclose(file) || rename(temporary, path))
          fail("cannot save EMA score head");
#endif
        save(f);
      }
    }
    if (r == limit)
      break;
    clock_t t = clock();
    int count = 0, j = 0;
    for (int g = 0; count < N; g++) {
      Pieces rng = {10000000u * seed + 1000u * r + g + (r / 10000) * 40000000u};
      Board b = {.linesMax = 130};

      while (!b.finished) {
        if (j >= 3 * N - 1 || count >= 3 * N)
          abort();
        ids[count++] = j;
        trajectory[j++] = b;
        advance(&b, nextPiece(&rng), NULL);
      }

      trajectory[j++] = b;
    }
    labels(j);
    for (int i = 0; i < N; i++) {
      int k = i + (int)(uniform(&shuffle) * (count - i)), a = ids[k];
      ids[k] = ids[i];
      ids[i] = a;
      Pair *p = &batch[i / 2];
      double y = td_points[a];
      excess_labels(curve_target[i/2][i%2],remaining[a]);
      if (i % 2) {
        p->b = trajectory[a];
        p->v = y;
      } else {
        p->a = trajectory[a];
        p->u = y;
      }
    }
    fit(Absolute);
    s.iter++;
    cpu += (clock() - t) / (double)CLOCKS_PER_SEC;
  }
}
