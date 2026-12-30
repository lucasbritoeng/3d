import numpy as np
def boxuv(v,f,size):
  t=v[f].astype(float); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.abs(n).argmax(1); uv=np.zeros((len(f),3,2))
  for ax,(p,q) in {0:(1,2),1:(0,2),2:(0,1)}.items():
    s=a==ax; uv[s]=t[s][:,:,[p,q]]
  return uv/np.asarray(size)[:,None,None]
