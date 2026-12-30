import sys; sys.path.insert(0,'/tmp/jf')
import numpy as np,cv2,pickle
from dn import oidn,dilate
from scipy.sparse import coo_matrix
C=pickle.load(open('charts.pkl','rb')); S=2048
def chartid(g):
  # desenha id por carta (faces coplanares ligadas no mesmo retangulo)
  im=np.zeros((S,S),np.int32); n=0; rects=[]
  from scipy.sparse.csgraph import connected_components
  for p in C:
    s=np.where(p['page']==g)[0]
    if not len(s): continue
    q=p['luv'][s]*S; k=np.round(q*4).astype(np.int64); _,w=np.unique(k.reshape(-1,2),axis=0,return_inverse=True); w=w.ravel().reshape(-1,3); m=len(s); cm=coo_matrix((np.ones(m*3),(np.tile(np.arange(m),3),m+w.T.ravel())),shape=(m+w.max()+1,)*2); lab=connected_components(cm,directed=False)[1][:m]
    for L in np.unique(lab):
      n+=1; t=q[lab==L]; 
      for a in t: cv2.fillPoly(im,[np.round((a-.5)*16).astype(np.int32)],n,lineType=8,shift=4)
      lo=t.reshape(-1,2).min(0); hi=t.reshape(-1,2).max(0); rects.append((n,lo,hi))
  return im,rects
for g in map(int,sys.argv[1:]):
  a=np.load(f'bk{g}.npy').astype(np.float32); m=(a[...,3]>.5)&np.isfinite(a[...,:3]).all(-1); rgb=np.clip(np.nan_to_num(a[...,:3]),0,12)*m[...,None]
  id,rects=chartid(g); big=np.zeros((S,S),bool); out=np.zeros_like(rgb); W=np.zeros((S,S),np.float32); thin=0
  r,_=dilate(rgb,m,1); d=oidn(r)[::-1].copy()
  for n,lo,hi in rects:
    x0,y0=np.maximum(np.floor(lo).astype(int)-1,0); x1,y1=np.minimum(np.ceil(hi).astype(int)+2,S); h,w=y1-y0,x1-x0; sel=(id[y0:y1,x0:x1]==n)&m[y0:y1,x0:x1]
    if not sel.any(): continue
    mn=min(h,w)-3; src=rgb[y0:y1,x0:x1]
    if mn>=26:
      v=d[y0:y1,x0:x1]
      # borda do OIDN pega preto do vazio: refaz os 2 px da borda com o interior
      inn=cv2.erode(sel.astype(np.uint8),np.ones((5,5),np.uint8),borderType=cv2.BORDER_CONSTANT,borderValue=0)>0
      if inn.any(): v2,mm=dilate(v*inn[...,None],inn,4); v=np.where((mm>0)[...,None],v2,v)
    else:
      thin+=1; k=sel.astype(np.float32); sg=2.6; kw=dict(borderType=cv2.BORDER_CONSTANT); f=lambda q:cv2.GaussianBlur(q,(0,0),sg,**kw); 
      # corta vagalumes
      L=src.max(-1); md=np.median(L[sel]); q=np.quantile(L[sel],.95) if sel.sum()>20 else L.max(); src=src*np.minimum(1,(q+1e-4)/np.maximum(L,1e-4))[...,None]
      v=f(src*k[...,None]); v=(v if v.ndim==3 else v[...,None])/np.maximum(f(k),1e-4)[...,None]
    if g in(1,2) and mn<14 and v[sel].mean()<.03: v=np.full_like(v,.26)*np.array([1.05,1,.93],np.float32)  # batente escondido pela porta
    # texel enterrado em outra peca (preto) junto da area iluminada: estende a luz
    L=v.max(-1)*sel; 
    if g<3 or mn>=26:
      mx=cv2.dilate(L.astype(np.float32),np.ones((9,9),np.uint8)); dk=sel&(L<.16*mx)&(mx>.03); good=sel&~dk
      if dk.any() and good.any():
        # borda meio escura tambem sai
        good2=good&~(cv2.dilate(dk.astype(np.uint8),np.ones((3,3),np.uint8))>0)
        if good2.any(): v3,m3=dilate(v*good2[...,None],good2,4); v=np.where(((m3>0)&~good2)[...,None],v3,v)
    o=out[y0:y1,x0:x1]; o[sel]=v[sel]; W[y0:y1,x0:x1][sel]=1
  o2,_=dilate(out,W>0,2); np.save(f'lm{g}.npy',o2.astype(np.float16)); cv2.imwrite(f'lm{g}.png',(np.clip(o2[::-1,:,::-1]/2,0,1)**(1/2.2)*255).astype(np.uint8)); print('pagina',g,len(rects),'finas',thin,'cobertura',(W>0).mean(),m.mean())
