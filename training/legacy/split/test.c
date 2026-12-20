#define main train_main
#include "greedy.c"
#undef main
#include <assert.h>
static void valid(float v[41]){
  float last=1;
  assert(v[40]==0);
  for(int i=0;i<40;i++){
    float d=v[i]-v[i+1];
    assert(d>=-1e-5 && d<=last+1e-5 && d<=1.00001);
    last=d;
  }
}
// Independent search by explicit moves from above the stack.
typedef struct {int r,y,x;} Node;
static void check(Board *b,int p){
  int turns=FIRST[4*p+3]+1,g[MAXC],row[MAXC],col[MAXC],h[10];
  int n=placements(b,p,g,row,col,h);
  int mark[4][20][14]={0},head=0,tail=0,land=0;
  Node q[1120];
  #define ADD(R,Y,X) do{int rr=(R),yy=(Y),xx=(X);if(!overlapsAt(b,4*p+rr,yy,xx)&&!mark[rr][yy][xx+3]){mark[rr][yy][xx+3]=1;q[tail++]=(Node){rr,yy,xx};}}while(0)
  for(int r=0;r<turns;r++)for(int x=-2;x<=9;x++)ADD(r,0,x);
  while(head<tail){
    Node a=q[head++];int r=a.r,y=a.y,x=a.x;
    ADD((r+1)%turns,y,x);ADD((r+turns-1)%turns,y,x);
    ADD(r,y,x+1);ADD(r,y,x-1);ADD(r,y+1,x);
    if(overlapsAt(b,4*p+r,y+1,x)){mark[r][y][x+3]=2;land++;}
  }
  assert(n==land);
  for(int i=0;i<n;i++){
    int r=0;while(r<turns && GRIDS[4*p+r]!=g[i])r++;
    assert(r<turns && mark[r][row[i]][col[i]+3]==2);
    mark[r][row[i]][col[i]+3]=3;
  }
}
int main(void){
  initTables();
  Board b={.linesMax=130};
  int rows[]={512,920,924,574,798,830,830,894,894,894,1022,1022};
  for(int i=0;i<12;i++)for(int j=0;j<10;j++)if(rows[i]&(512>>j))flip(&b,i+8,j);
  int prefix[]={50,61,62,65,66,64,63,38,49,50,111,72,53,54,65,76,167};
  int g[MAXC],r[MAXC],c[MAXC],h[10],n=placements(&b,0,g,r,c,h),found=0;
  assert(n>17);
  for(int i=0;i<17;i++)assert(g[i]==(i<7?0xf0:0x2222) && r[i]*10+c[i]==prefix[i]);
  for(int i=17;i<n;i++)found|=g[i]==0x2222 && r[i]==14 && c[i]==0;
  assert(found);
  for(int t=0;t<500;t++){
    for(int p=0;p<7;p++)check(&b,p);
    memset(&b,0,sizeof b);
    for(int y=5;y<20;y++)for(int x=0;x<10;x++)if(rand()%16<y-4)flip(&b,y,x);
  }
  initBasis();emaPlayer=1;
  float v[41];
  trajectory[0]=(Board){.score=100,.linesMax=130};
  trajectory[1]=(Board){.score=400,.linesMax=130};
  trajectory[2]=(Board){.score=1600,.linesMax=130,.finished=1};
  trajectory[3]=(Board){.score=40,.linesMax=130};
  trajectory[4]=(Board){.score=140,.linesMax=130,.finished=1};
  labels(5);
  assert(remaining[0]==1500 && remaining[1]==1200 && remaining[3]==100);
  assert(td_points[0]==1350 && td_points[1]==1200 && td_points[3]==100);
  excess_labels(v,remaining[0]);
  assert(fabs(v[0]-1.5)<1e-6 && v[1]==.5 && v[2]==0);
  score_target[H][0]=7;
  predict(trajectory,v);valid(v);
  assert(v[0]==7 && value(trajectory)==0);
  s.target.dense[F-1][0]=1;s.target.out[0]=12;
  predict(trajectory,v);valid(v);
  assert(v[0]==7 && value(trajectory)==12000);
  for(int t=0;t<10000;t++){
    for(int k=0;k<=40;k++)v[k]=rand()%51-5;
    float mu=fmax(0,fmin(40,v[0]));project(v);valid(v);assert(v[0]==mu);
  }
  puts("Separate means and targets, WAC fixture, 3500 BFS and 10000 curve checks passed");
  return 0;
}
