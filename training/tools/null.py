from sym import *
rand=np.random.default_rng(20261221)
out=[]
for label,mask in [('opening',op),('all',reg),('high',chall),('perturbed',alt)]:
 v=s[:,mask,0]-s[:,mask,1]
 cols=[]
 for name,g in list(sets.items())[:4]:
  null=np.mean(abs(rand.choice([-1.,1.],(2048,16))@v[g]/16),axis=1)
  obs=np.abs(v[g].mean(0)).mean()
  out.append([name,label,obs,null.mean(),*np.quantile(null,[.025,.975])])
  cols.append(v[g].mean(0))
 print(label,'corr',np.corrcoef(cols)[np.triu_indices(4,1)].mean(),'mean abs',np.abs(cols).mean(),'null',np.mean([z[3] for z in out[-4:]]))
pd.DataFrame(out,columns=['group','sample','observed','random_sign_mean','low','high']).to_csv('random-sign.csv',index=False)
print(pd.read_csv('random-sign.csv').round(2).to_string(index=False))
