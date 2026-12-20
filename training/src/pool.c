#include "zen.c"
int main(int argc,char**argv){
 if(argc==2 && strcmp(argv[1],"--config")==0){
   printf("{\"width\":%d,\"cap\":%d,\"rolling\":%d,\"sliding\":%d,\"model_bytes\":%zu}\n",
          WIDTH,CAP,ROLL,SLIDING,sizeof(Net));
   return 0;
 }
 assert(argc==3);int rounds=atoi(argv[2]);assert(rounds>0&&rounds%4==0);
 init(strtoul(argv[1],NULL,10));double start=now();
 int stalled=0;
 FILE *logfile=fopen("training.csv","w");assert(logfile);
 fprintf(logfile,"update,seconds,points,topouts,tetrises,height_sum,empty_visits\n");
 for(int r=1;r<=rounds;r++){
  long long before=train_deaths;
  train();
  stalled=train_deaths-before==N?stalled+1:0;
  if(stalled>=100){printf("collapsed,%d\n",r);return 42;}
  double elapsed=now()-start;
  fprintf(logfile,"%d,%.6f,%d,%lld,%d,%d,%lld\n",r,elapsed,points,train_deaths-before,quads,heights,empty_visits);
  if(r==rounds || r%1000==0 || r==10 || r==25 || r==50 || r==100 || r==200 || r==400 || r==800){
   assert(!fflush(logfile));
   char name[80];sprintf(name,"model-%d.bin",r);
   FILE *out=fopen(name,"wb");assert(out && fwrite(&s.target,sizeof(Net),1,out)==1);
   assert(!fclose(out));
   printf("%d,%.4f,%lld\n",r,elapsed,train_deaths);fflush(stdout);
  }
 }
 FILE *f=fopen("state.bin","wb");assert(f);
 assert(fwrite(&s,sizeof s,1,f)==1 && fwrite(live,sizeof live,1,f)==1 &&
 fwrite(stream,sizeof stream,1,f)==1 && fwrite(&shuffle,sizeof shuffle,1,f)==1 &&
 fwrite(&donors,sizeof donors,1,f)==1 && fwrite(phase,sizeof phase,1,f)==1 &&
 fwrite(&cursor,sizeof cursor,1,f)==1 && fwrite(&rounds,sizeof rounds,1,f)==1);
 assert(!fclose(f));assert(!fclose(logfile));
}
