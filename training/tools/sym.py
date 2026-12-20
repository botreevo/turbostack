from run import configs
import numpy as np,pandas as pd
from pathlib import Path
def load():
 a=[]
 for i in range(64):
  t=np.loadtxt(f'symmetry/{i}.csv',delimiter=',')
  if not a:r=t[:,:5].astype(int)
  assert np.array_equal(r,t[:,:5])
  a.append(t[:,5:])
 return r,np.stack(a)
r,s=load()
ids,p,idx,k,x=r.T
op=(ids<0)&(idx>=0)
reg=(ids>=0)&(idx==-1)
chall=reg&(x>=13)
alt=idx==-2
cand=idx>=0
beg=np.where(idx[cand]==0)[0]
ends=np.r_[beg[1:],sum(cand)]
lengths=ends-beg
order=np.argsort(ids[cand]*2048+k[cand])
assert np.array_equal(k[cand][order],idx[cand])
assert (ids[cand][order]==ids[cand]).all()
valid=ids[cand][beg]>=0
def choices(v):
 best=np.maximum.reduceat(v,beg)
 win=v==np.repeat(best,lengths)
 return np.minimum.reduceat(np.where(win,np.arange(len(v)),len(v)),beg),np.add.reduceat(win,beg)>1
def analyze(name,group,save=True):
 u=s[group].mean(axis=0)
 diff=u[:,0]-u[:,1]
 orig,tie=choices(u[cand,0])
 rev,tie2=choices(u[cand,1][order])
 rev=order[rev]
 # The network may have more than one maximizer. Mirror matches within tied maxima count separately.
 mismatch=orig!=rev
 strict=(u[cand,0][orig]>u[cand,0][rev])&(u[cand,1][rev]>u[cand,1][orig])
 def mae(z):return np.mean(abs(diff[z]))
 result=dict(name=name,group=name[0],size=len(group),members=' '.join(map(str,group)),opening=mae(op),ordinary=mae(reg),high=mae(chall),perturbed=mae(alt),move_disagree=100*mismatch[valid].mean(),strict=100*strict[valid].mean(),ties=100*(tie|tie2)[valid].mean(),opening_center=x[cand][orig[:7]].mean()/8,opening_agree=7-sum(mismatch[:7]),opening_ties=sum((tie|tie2)[:7]))
 if save:
  for j in range(7):
   ix=(p==j)&op
   for n,row in enumerate(np.flatnonzero(ix)):
    opening.append([name,'IOJLSZT'[j],idx[row],k[row],x[row]/8,*u[row],diff[row],int(orig[j]-beg[j]==n)])
  if save:
   winners[name]=idx[cand][orig[valid]]
   gaps[name]=diff[reg]
 return result
winners={};gaps={};opening=[]
sets=configs()
df=pd.DataFrame([analyze(n,g) for n,g in sets.items()])
df.to_csv('symmetry.csv',index=False)
print('n',op.sum(),reg.sum(),chall.sum(),alt.sum(),sum(valid))
print(df.groupby('size').mean(numeric_only=True).round(3).to_string())
print(df[df['size']==16].round(2).to_string(index=False))
opdf=pd.DataFrame(opening,columns=['name','piece','move','mirror_move','center','value','mirror_value','gap','best'])
opdf.to_csv('opening.csv',index=False)
print(opdf.query('best==1 and name.str.contains("-16-")',engine='python').pivot(index='name',columns='piece',values='center'))
w=pd.DataFrame(winners,index=ids[cand][beg][valid])
g=pd.DataFrame(gaps)
w.to_csv('moves.csv');g.to_csv('signed-gaps.csv')
for size in [1,2,4,8,16]:
 cols=df[df['size']==size].name
 y=w[cols].values.T
 print(size,np.mean([(v==t).mean() for j,v in enumerate(y) for t in y[:j]]),np.corrcoef(g[cols].values.T)[np.triu_indices(len(cols),1)].mean())
print('16 gap corr',g[df[df['size']==16].name].corr().round(2))
print('exclude',ids[reg&(k==0)])
