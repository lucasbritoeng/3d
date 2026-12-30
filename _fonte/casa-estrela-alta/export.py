import pickle,numpy as np,json,gzip,cv2,os,sys
sys.path.insert(0,'/tmp/jf')
from wb import wb
OUT='/home/claude/3d/casa-estrela-alta'; os.makedirs(OUT+'/m',exist_ok=True)
C=pickle.load(open('charts.pkl','rb')); G=pickle.load(open('geo.pkl','rb')); M=G['M']
# limites de cada pagina do mapa de luz
R=[]; LM=[]
for g in range(4):
  a=wb(np.load(f'lm{g}.npy').astype(np.float32)); r={0:3.2,1:2.2,2:2.2,3:2.2}[g]; R.append(r); pass
  y=np.clip(a/r,0,1); s=np.where(y<=.0031308,y*12.92,1.055*np.maximum(y,1e-9)**(1/2.4)-.055); s=s[::-1,:,::-1]*255+np.random.default_rng(1).random(s.shape)*.99-.0; cv2.imwrite(f'{OUT}/m/lm{g}.webp',np.clip(s,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
bv=wb(np.load('bkv.npy')); 
RV=2.2
# ordem dos vertices VC = ordem do bake (paginas -1)
k=0
for p in C:
  s=p['page']==-1; n=s.sum(); p['vc']=np.zeros((len(p['f']),3,3),np.float32); p['vc'][s]=bv[k:k+n]; k+=n
print('vc',k,len(bv))
from rs_uv import boxuv
groups={}; parts=[]
for p in C:
  if 'Asfalto' in p['name']: continue
  v=p['v'].astype(float); f=p['f']; t=v[f]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); L=np.linalg.norm(n,axis=1); ok=L>1e-9; n/=np.maximum(L,1e-12)[:,None]
  # normal suavizada
  _,w=np.unique(v.round(4),axis=0,return_inverse=True); w=w.ravel()[f]; NS=np.repeat(n[:,None],3,1)
  if len(f)>100:
    acc=np.zeros((w.max()+1,3)); np.add.at(acc,w.ravel(),np.repeat(n*L[:,None],3,0)); acc/=np.maximum(np.linalg.norm(acc,axis=1),1e-12)[:,None]; S=acc[w]; NS=np.where((S*NS).sum(-1,keepdims=True)>.75,S,NS)
  uv=boxuv(v,f,[M[q][1] for q in p['mk']])
  # descarta faces escondidas (sem luz) das paginas de arquitetura
  keep=ok.copy()
  pid=len(parts); a,b=v.min(0),v.max(0)
  parts.append(dict(n=p['name'].rsplit(':',1)[0] if p['name'].count(':')>1 else p['name'],c=p['cat'],s=p['st'],a=a.round(3).tolist(),b=b.round(3).tolist(),m=sorted(set(p['mk'].tolist())),x=1 if p['cls']=='extra' else 0))
  for pg in np.unique(p['page']):
    for mk in np.unique(p['mk'][p['page']==pg].astype(str)):
      s=keep&(p['page']==pg)&(p['mk']==mk)
      if not s.any(): continue
      groups.setdefault((mk,int(pg)),[]).append((t[s],NS[s],uv[s],p['luv'][s],p['vc'][s],np.full(s.sum(),pid)))
buf=[]; off=0; meta=[]
def add(a):
  global off
  b=a.tobytes(); pad=(-len(b))%4; buf.append(b+b'\0'*pad); o=off; off+=len(b)+pad; return o
O=np.array([-13,-13,-2]); SC=.0008
for (mk,pg),L in groups.items():
  T,N,U,W,V,P=[np.concatenate([l[i] for l in L]) for i in range(6)]; n=len(T)*3
  U=U-np.floor(U.min(1,keepdims=True))  # aproxima de zero por face
  pos=np.round((T.reshape(-1,3)-O)/SC).astype(np.int64); nr=np.round(N.reshape(-1,3)*127).astype(int); u=np.round(U.reshape(-1,2)*600).astype(np.int64); u=np.clip(u,-32767,32767); w=np.round(W.reshape(-1,2)*65535).astype(int); c=np.round(np.sqrt(np.clip(V.reshape(-1,3)/RV,0,1))*255).astype(int); pi=np.repeat(P,3)
  K=np.c_[pos,nr,u,w,c,pi]; uq,inv=np.unique(K,axis=0,return_inverse=True); inv=inv.ravel(); q=len(uq); d=dict(k=mk,pg=pg,nv=q,ni=n)
  a=np.zeros((q,4),np.uint16); a[:,:3]=uq[:,:3]; a[:,3]=uq[:,13]; d['p']=add(a)
  a=np.zeros((q,4),np.int8); a[:,:3]=uq[:,3:6]; d['n']=add(a); d['u']=add(uq[:,6:8].astype(np.int16))
  if pg>=0: d['w']=add(uq[:,8:10].astype(np.uint16))
  if pg==-1: a=np.zeros((q,4),np.uint8); a[:,:3]=uq[:,10:13]; d['c']=add(a)
  o=np.argsort(np.repeat(P,3).reshape(-1,3)[:,0],kind='stable'); I=inv.reshape(-1,3)[o]; d['i']=add(I.astype(np.uint32).ravel() if q>65535 else I.astype(np.uint16).ravel()); d['i32']=int(q>65535); meta.append(d)
b=b''.join(buf); open(OUT+'/m/casa.bin.gz','wb').write(gzip.compress(b,9)); print(len(b),os.path.getsize(OUT+'/m/casa.bin.gz'),len(meta),'grupos',sum(d['nv'] for d in meta),'verts',sum(d['ni'] for d in meta)//3)
mats={k:dict(t=M[k][0],c=M[k][2],r=M[k][3],m=M[k][4],y=M[k][5]) for k in set(d['k'] for d in meta)}
pl=[dict(k=p['plant'],x=round(p['c'][0],2),y=round(p['c'][1],2),z=round(p['z'],2)) for p in G['parts'] if 'plant' in p]
json.dump(dict(o=O.tolist(),sc=SC,R=R,RV=RV,g=meta,mats=mats,parts=parts,plants=pl,lamps=[[round(x,2),round(y,2),z] for n,x,y,z in G['lamps']]),open(OUT+'/m/casa.json','w'),ensure_ascii=False,separators=(',',':'))
for t in set(m['t'] for m in mats.values() if m['t']):
  im=cv2.imread(f'tex/{t}.png'); im=cv2.resize(im,(512,512),interpolation=cv2.INTER_AREA) if t in('plaster','fabric','rug','concrete','asphalt') else im; cv2.imwrite(f'{OUT}/m/{t}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,82])
