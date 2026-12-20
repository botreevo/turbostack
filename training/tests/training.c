#define main trainer
#include "zen.c"
#undef main
int main(){
 init(714);int killed=0;
 for(int iter=0;iter<10;iter++){
  int first=cursor;Pieces rng[Streams];memcpy(rng,stream,sizeof rng);
  collect();
  for(int i=0;i<N;i++){
   int j=(first+i)%Streams;Board b=buf[i].b;
   Board a=move(b,nextPiece(&rng[j]),(ROLL?CAP:b.horizon)-1);
   if(a.finished || b.horizon==1){
    assert(buf[i].y==.001f*(a.score-b.score) && buf[i].alive==!a.finished);
   }
   if(a.finished)killed++;
   else {
    Board nb=i+Streams<N?buf[i+Streams].b:live[j];
    assert(!memcmp(nb.rows,a.rows,sizeof a.rows));
   }
  }
  assert(killed==train_deaths);
 }
 assert(killed>0);
}
