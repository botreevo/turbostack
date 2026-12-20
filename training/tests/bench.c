// Candidate enumeration only. Exclude inference, line clears and corpus generation.
#include "board.h"
#include <assert.h>
#include <time.h>
int main(void) {
    initTables();
    FILE *f = fopen("tests/boards.bin","rb");
    assert(f);
    Board b[2000];
    int p[2000],g[MAXC],y[MAXC],x[MAXC],h[10];
    for(int i=0;i<2000;i++){
        assert(fread(b+i,sizeof(Board),1,f)==1);
        assert(fread(p+i,sizeof(int),1,f)==1);
    }
    fclose(f);
    clock_t start=clock();
    uint64_t checksum=0;
    for(int k=0;k<100;k++)for(int i=0;i<2000;i++){
        int n=placements(b+i,p[i],g,y,x,h);
        for(int m=0;m<n;m++)checksum+=g[m]+y[m]*10+x[m];
    }
    printf("%.2f microseconds per board including checksum (%llu)\n",
        (clock()-start)*1e6/CLOCKS_PER_SEC/200000,(unsigned long long)checksum);
}
