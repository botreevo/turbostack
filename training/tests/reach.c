// Independent breadth-first search over poses. No height masks or rest list.
#include "board.h"
#include <assert.h>
#include <time.h>
typedef struct {int r,y,x;} Pose;
static int fits(const Board *b,int piece,Pose p) {
    int g=GRIDS[4*piece+p.r];
    for(int i=0;i<16;i++) if(g & (0x8000>>i)){
        int y=p.y+i/4,x=p.x+i%4;
        if(x<0||x>=10||y>=20||(y>=0&&(b->rows[y]&(512>>x)))) return 0;
    }
    return 1;
}
static int check(Board *b,int piece) {
    Pose queue[4*24*14];
    unsigned char seen[4][24][14]={0},rest[4][24][14]={0};
    int head=0,tail=1,n=0,deep=0;
    queue[0]=(Pose){0,-4,3};
    seen[0][0][6]=1;
    while(head<tail){
        Pose p=queue[head++];
        Pose next[]={{p.r,p.y+1,p.x},{p.r,p.y,p.x-1},{p.r,p.y,p.x+1},
                     {(p.r+1)%4,p.y,p.x},{(p.r+3)%4,p.y,p.x}};
        for(int i=0;i<5;i++){
            Pose q=next[i];
            if(!fits(b,piece,q)){
                if(i==0){
                    int r=0;
                    while(GRIDS[4*piece+r]!=GRIDS[4*piece+p.r])r++;
                    unsigned char *v=&rest[r][p.y+4][p.x+3];
                    if(!*v){*v=1;n++;}
                }
                continue;
            }
            unsigned char *v=&seen[q.r][q.y+4][q.x+3];
            if(!*v){*v=1;queue[tail++]=q;}
        }
    }
    int g[MAXC],y[MAXC],x[MAXC],h[10],count=placements(b,piece,g,y,x,h);
    assert(count==n);
    for(int i=0;i<count;i++){
        int r=0;
        while(r<4&&GRIDS[4*piece+r]!=g[i])r++;
        assert(r<4&&rest[r][y[i]+4][x[i]+3]);
        rest[r][y[i]+4][x[i]+3]=0;
        // Check that our fixtures include landings beyond drop plus one action.
        int simple=0;
        Pose from[]={{r,y[i],x[i]},{r,y[i],x[i]-1},{r,y[i],x[i]+1},
                     {(r+1)%4,y[i],x[i]},{(r+3)%4,y[i],x[i]}};
        for(int j=0;j<5;j++){
            Pose p=from[j];
            while(p.y>=-4&&fits(b,piece,p))p.y--;
            simple|=p.y< -4;
        }
        deep+=!simple;
    }
    return deep;
}
// WAC regression. Preserve all 17 original I placements before the extra tuck.
static void ledge(void){
  Board b={0};
  int rows[]={512,920,924,574,798,830,830,894,894,894,1022,1022};
  for(int i=0;i<12;i++)for(int j=0;j<10;j++)if(rows[i]&(512>>j))flip(&b,i+8,j);
  int prefix[]={50,61,62,65,66,64,63,38,49,50,111,72,53,54,65,76,167};
  int g[MAXC],r[MAXC],c[MAXC],h[10],n=placements(&b,0,g,r,c,h),found=0;
  assert(n>17);
  for(int i=0;i<17;i++)assert(g[i]==(i<7?0xf0:0x2222) && r[i]*10+c[i]==prefix[i]);
  for(int i=17;i<n;i++)found|=g[i]==0x2222 && r[i]==14 && c[i]==0;
  assert(found);
  check(&b,0);
}
int main(void){
    initTables();
    ledge();
    Board b={0}; Pieces rng={728533};
    int deep=0;
    for(int i=0;i<1000;i++){
        if(i>=500){
            b=(Board){0};
            for(int y=5;y<20;y++){
                int bits=(int)(uniform(&rng)*1023);
                for(int x=0;x<10;x++)if(bits&(1<<x))flip(&b,y,x);
            }
        }
        for(int p=0;p<7;p++)deep+=check(&b,p);
        if(i<500){
            Board a[MAXC];int n=choices(&b,nextPiece(&rng),a);
            assert(n>0); b=a[(int)(uniform(&rng)*n)];
            if(b.finished)b=(Board){0};
        }
    }
    assert(deep>0);
    printf("7,000 board/piece comparisons passed, %d nontrivial landings\n",deep);
}
