// Units are thousands of points. Pool adjacent violators on the 40 survival
// estimates, then shift and clip so their sum equals the distribution mean.
static void project(float v[41]){
  double avg[40],mu=fmin(40,fmax(0,v[0]));
  int len[40],n=0;
  v[0]=mu; v[40]=0;
  for(int k=0;k<40;k++){
    avg[n]=(double)v[k]-v[k+1];len[n++]=1;
    while(n>1 && avg[n-2]<avg[n-1]){
      n--;
      avg[n-1]=(avg[n-1]*len[n-1]+avg[n]*len[n])/(len[n-1]+len[n]);
      len[n-1]+=len[n];
    }
  }
  double lo=-avg[0],hi=1-avg[n-1];
  for(int t=0;t<32;t++){
    double mid=(lo+hi)*.5,total=0;
    for(int j=0;j<n;j++){
      double x=avg[j]+mid;
      total+=len[j]*(x<0?0:x>1?1:x);
    }
    if(total<mu)lo=mid;else hi=mid;
  }
  double sum=0;
  int k=40;
  for(int j=n-1;j>=0;j--){
    double x=fmin(1,fmax(0,avg[j]+(lo+hi)*.5));
    for(int l=0;l<len[j];l++)v[--k]=(sum+=x);
  }
  v[0]=mu;
}
static void predict(const Board *b,float v[41]){
  if(b->finished){memset(v,0,41*sizeof(float));return;}
  Cache c;
  forward(b,&s.target,&slow,&c);
  memcpy(v,score_target[H],ScoreBins*sizeof(float));
  for(int j=0;j<H;j++)for(int k=0;k<ScoreBins;k++)v[k]+=c.h[j]*score_target[j][k];
  project(v);
}
