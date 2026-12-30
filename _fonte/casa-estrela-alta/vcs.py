import numpy as np,pickle
C=pickle.load(open('/tmp/jf/charts.pkl','rb')); import os
R='/tmp/jf/bkv_raw.npy'
if not os.path.exists(R): os.rename('/tmp/jf/bkv.npy',R)
b=np.clip(np.nan_to_num(np.load(R)),0,4); o=np.zeros_like(b); k=0
for p in C:
  s=np.where(p['page']==-1)[0]; n=len(s)
  if not n: continue
  c=b[k:k+n]; f=p['f'][s]; v=p['v'].astype(float); t=v[f]; N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); A=np.linalg.norm(N,axis=1); N/=np.maximum(A,1e-12)[:,None]
  key=np.concatenate([np.repeat(v[f].round(3).reshape(-1,3),1,0),np.repeat((N*1.2).round(0),3,0)],1); _,w=np.unique(key,axis=0,return_inverse=True); w=w.ravel(); q=c.reshape(-1,3); a=np.repeat(np.sqrt(A)+1e-6,3); W=w.max()+1
  def avg(x,wt): z=np.zeros((W,3)); np.add.at(z,w,x*wt[:,None]); return z/np.bincount(w,wt,W)[:,None]
  z=avg(q,a)
  for _ in range(3): # suaviza pela face
    fz=z[w].reshape(-1,3,3); m=fz.mean(1,keepdims=True); z=avg((.5*fz+.5*m).reshape(-1,3),a)
  o[k:k+n]=z[w].reshape(-1,3,3); k+=n
np.save('/tmp/jf/bkv.npy',o.astype(np.float32)); print('ok',k)
