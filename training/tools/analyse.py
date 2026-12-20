from run import configs
from pathlib import Path
import pandas as pd,numpy as np
d=pd.read_csv('symmetry.csv').set_index('name')
s=[];races={}
for k,v in configs().items():
 f=Path('data')/(k+'.csv')
 if not f.exists() or not f.stat().st_size:continue
 t=pd.read_csv(f,header=None)
 if len(t)!=537:continue
 z=t.iloc[:25];r=t.iloc[25:];races[k]=r[2].to_numpy()
 s.append(dict(name=k,score=z[2].sum()/1000,death_M=z[3].sum()*10,quad100=z[4].sum()/1000,height=z[5].sum()/100000,race=r[2].mean(),survival=100*(1-r[3].mean())))
if not s:exit()
d=d.join(pd.DataFrame(s).set_index('name'),how='inner')
print(len(d));print(d.groupby('size')[['score','death_M','quad100','height','race','survival','opening','ordinary','high','perturbed','move_disagree']].mean().round(2).to_string())
if len(s)==124:
 d.to_csv('zen-ensemble-results.csv',float_format='%.6f')
 t=d.groupby(['group','size']).mean(numeric_only=True)
 t.to_csv('groups.csv')
 print(t[['score','death_M','race','survival','ordinary']].round(1).to_string())
 rr=pd.DataFrame(races)
 for size in [2,4,8,16]:
  z=rr[d.index[d['size']==size]].mean(axis=1)-rr[d.index[d['size']==1]].mean(axis=1)
  print(size,'race gain',z.mean(),1.96*z.sem())
 z=rr[d.index[d['size']==16]].mean(axis=1)-rr[d.index[d['size']==8]].mean(axis=1)
 print('16 vs 8 race gain',z.mean(),1.96*z.sem())
