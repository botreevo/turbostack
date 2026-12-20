#include "zen.c"
int main(){
 init(1981832);Board b={0};b.horizon=60;Pieces r={9531};
 for(int i=0;i<5;i++)b=move(b,nextPiece(&r),59);assert(!b.finished);
 Cache c;forward(&b,&s.net,&online,&c);
 for(int a=0;a<Bands;a++)for(int k=0;k<H;k++){
  double x=0;
  for(int y=a;y<a+5;y++)for(int j=0;j<10;j++)x+=online.t[patch(row(&b,y-1),row(&b,y),row(&b,y+1),j)][k];
  assert(fabs(c.x[a*H+k]-x*.1)<2e-6);
 }
 Net g={0};Table dt={0},ref={0};
 back(&c,1,.7,&g,&dt,&b);
 for(int a=0;a<Bands;a++)for(int y=a;y<a+5;y++)for(int j=0;j<10;j++){
 int p=patch(row(&b,y-1),row(&b,y),row(&b,y+1),j);
 for(int k=0;k<H;k++)ref.t[p][k]+=c.x[a*H+k];
 }
 for(int p=0;p<512;p++)for(int k=0;k<H;k++)assert(fabs(dt.t[p][k]-ref.t[p][k])<1e-4);
 puts("forward and backward match direct window loops");
}
