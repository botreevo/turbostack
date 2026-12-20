#define ONLYVAL
#include "eval.c"
static Board mirror(Board b){
 Board z=b;for(int j=0;j<10;j++)z.cols[9-j]=b.cols[j];
 for(int r=0;r<20;r++){z.rows[r]=0;for(int j=0;j<10;j++)z.rows[r]|=getCell(&b,r,j)<<j;}
 return z;
}
static int flipPiece[]={0,1,3,2,5,4,6};
static int match(Board a,Board b){return a.score==b.score&&a.finished==b.finished&&!memcmp(a.rows,b.rows,sizeof a.rows);}
static FILE*o;
static void inspect(Board b,int p,int id){
 Board z=mirror(b),a[MAXC],c[MAXC];int n=choices(&b,p,a),m=choices(&z,flipPiece[p],c);
 int taken[MAXC]={0},idx[MAXC],ok=n==m && n;
 for(int j=0;j<n&&ok;j++){
  Board t=mirror(a[j]);int k=0;
  while(k<m&&(taken[k]||!match(t,c[k])))k++;
  if(k==m){ok=0;break;}
  taken[k]=1;idx[j]=k;
 }
 if(!ok)assert(id>=0);
 fprintf(o,"%d,%d,-1,%d,%d,%.6f,%.6f\n",id,p,ok?n:0,maxHeight(&b),value(b,100),value(z,100));
 if(!ok)return;
 for(int j=0;j<n;j++){
  int k=idx[j];
  int x=0;if(id<0)for(int col=0;col<10;col++)x+=(2*col-9)*__builtin_popcount(a[j].cols[col]);
  fprintf(o,"%d,%d,%d,%d,%d,%.6f,%.6f\n",id,p,j,k,x,a[j].score-b.score+value(a[j],99),c[k].score-z.score+value(c[k],99));
 }
}
int main(int argc,char**argv){
 setup(argc,argv);o=stdout;
 for(int p=0;p<7;p++)inspect((Board){0},p,p-7);
 FILE*f=fopen("tests/boards.bin","rb");assert(f);Board b;int p;
 Pieces rand={39055772};int i=0;
 while(fread(&b,sizeof b,1,f)==1){
  assert(fread(&p,sizeof p,1,f)==1);
  inspect(b,p,i);
  Board q=b;
  for(int t=0;t<4;t++){
   Board cand[MAXC];int n=choices(&q,t?nextPiece(&rand):p,cand),live=0;
   for(int j=0;j<n;j++)if(!cand[j].finished)cand[live++]=cand[j];
   if(!live)break;
   q=cand[(int)(uniform(&rand)*live)];
  }
  Board z=mirror(q);
  fprintf(o,"%d,%d,-2,0,%d,%.6f,%.6f\n",i,p,maxHeight(&q),value(q,100),value(z,100));
  i++;
 }
 assert(i==2000);fclose(f);fclose(o);
}
