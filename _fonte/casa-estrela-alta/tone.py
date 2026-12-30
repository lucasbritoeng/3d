import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np
def agx(x):
  A=np.array([[.842479062253094,.0423282422610123,.0423756549057051],[.0784335999999992,.878468636469772,.0784336],[.0792237451477643,.0791661274605434,.879142973793104]]).T
  B=np.array([[1.19687900512017,-.0528968517574562,-.0529716355144438],[-.0980208811401368,1.15190312990417,-.0980434501171241],[-.0990297440797205,-.0989611768448433,1.15107367264116]]).T
  x=np.maximum(x,0)@A.T; x=(np.clip(np.log2(np.maximum(x,1e-10)),-12.47393,4.026069)+12.47393)/(16.5); x2=x*x;x4=x2*x2
  y=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232
  l=y@np.array([.2126,.7152,.0722]); y=(np.clip(y,0,None))**1.12; l=y@np.array([.2126,.7152,.0722]); y=l[...,None]+1.22*(y-l[...,None])
  y=np.maximum(y@B.T,0); return np.clip(y,0,1)
def rd(p):
  import OpenEXR
  with OpenEXR.File(p) as f:
    c=f.channels(); return (c['RGB'].pixels if 'RGB' in c else np.stack([c[k].pixels for k in 'RGB'],-1))[...,:3].astype(np.float32)
def tone(src,dst,ev=None,key=.19,size=None,q=88,vib=1.,wb=None,comp=.35,con=.45):
  x=rd(src); x=np.nan_to_num(x,posinf=100)
  if wb is not None: x=x*np.array(wb,np.float32)
  L=x@np.array([.2126,.7152,.0722],np.float32); h=L.shape[0]; w=np.cos(np.linspace(-np.pi/2,np.pi/2,h))[:,None] if L.shape[1]==2*h else np.ones((h,1)); w=np.broadcast_to(w,L.shape)
  e=key/np.exp((np.log(L+1e-4)*w).sum()/w.sum()) if ev is None else 2**ev
  # compressao local de altas luzes (janelas)
  lb=cv2.resize(cv2.GaussianBlur(cv2.resize(np.log2(L*e+1e-4),(L.shape[1]//8,h//8),interpolation=cv2.INTER_AREA),(0,0),h/8/28),(L.shape[1],h)); g=2.**(-comp*np.maximum(lb-np.log2(.5),0)+.04*np.maximum(np.log2(.09)-lb,0).clip(0,3)); y=agx(x*e*g[...,None]*1.0)
  y=np.clip(y,0,1); y=y+con*(y*y*(3-2*y)-y)
  if size: y=cv2.resize(y,size,interpolation=cv2.INTER_AREA)
  cv2.imwrite(dst,(y[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,q] if dst.endswith('jpg') else [cv2.IMWRITE_WEBP_QUALITY,q] if dst.endswith('webp') else []); return float(np.log2(e))
