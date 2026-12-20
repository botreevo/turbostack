import numpy as np,pandas as pd
from scipy.stats import t
from pathlib import Path
def stats(v):
 return (round(float(np.mean(v)),3),round(float(t.ppf(.975,len(v)-1)*np.std(v,ddof=1)/np.sqrt(len(v))),3))
def load(tag):
 a=np.array([pd.read_csv(f'duel/{i}-{tag}.csv',header=None).values[:,2:5].astype(float) for i in range(8)])
 assert a.shape==(8,281,3)
 pop=a[:,:25].sum(axis=1)
 race=a[:,25:].reshape(-1,3)
 return dict(score=pop[:,0]/200,topouts=pop[:,1]*50,race=race[:,0],survival=100*(1-race[:,1]))
z={}
for tag in ['38','39','63','49','all']:
 assert all(Path(f'duel/{i}-{tag}.csv').exists() and len(open(f'duel/{i}-{tag}.csv').readlines())==281 for i in range(8))
 d=z[tag]=load(tag)
 print(tag,{k:stats(v) for k,v in d.items()})
if 'all' in z:
 for tag in ['38','39','63','49']:
  print('diff vs',tag,{k:stats(v-z[tag][k]) for k,v in z['all'].items()})
  delta=z['all']['race']-z[tag]['race']
  print('win tie loss',[(np.sign(delta)==s).sum() for s in (1,0,-1)],'win share',stats(50+50*np.sign(delta)))
