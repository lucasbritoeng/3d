import sys; sys.path.insert(0,'/tmp/jf')
import bpy,pickle,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
G=pickle.load(open('geo.pkl','rb')); M=G['M']
def decim(v,f,mk,target):
  bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('d'); me.from_pydata(v.tolist(),[],f.tolist()); ks=list(dict.fromkeys(mk)); 
  for k in ks: me.materials.append(bpy.data.materials.new(k))
  me.polygons.foreach_set('material_index',[ks.index(k) for k in mk]); ob=bpy.data.objects.new('d',me); bpy.context.scene.collection.objects.link(ob)
  w=ob.modifiers.new('w','WELD'); w.merge_threshold=.0002; d=ob.modifiers.new('d','DECIMATE'); d.ratio=min(1,target/len(f)); t=ob.modifiers.new('t','TRIANGULATE'); dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg).to_mesh()
  V=np.empty(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',V); F=np.empty(len(e.polygons)*3,np.int32); e.polygons.foreach_get('vertices',F); mi=np.empty(len(e.polygons),np.int32); e.polygons.foreach_get('material_index',mi); return V.reshape(-1,3),F.reshape(-1,3),np.array(ks,dtype=object)[mi]
cache={}; out=[]; tot=0
for pi,p in enumerate(G['parts']):
  if 'mk' not in p: continue
  v,f,mk=p['v'],p['f'],p['mk']
  n=p['name']
  if len(f)>1100 and not any(k in n for k in('Guarda_r','Geladeira','TV_','Torre')):
    tg=1100 if 'Porta Lisa' in n else 1600 if 'cooktop' in n else 5000 if 'Sofa' in n else 2400 if 'Cama' in n else max(700,int(len(f)*.22))
    if tg<len(f): v,f,mk=decim(v,f,mk,tg)
  tot+=len(f); q=dict(p); q.update(v=v,f=f,mk=mk,pi=pi); out.append(q)
print('tris',tot)
# cartas coplanares
charts=[]; 
for oi,p in enumerate(out):
  v,f=p['v'].astype(float),p['f']; t=v[f]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); A=np.linalg.norm(n,axis=1)/2; n=n/np.maximum(2*A,1e-12)[:,None]; d=(n*t.mean(1)).sum(1)
  key=np.unique(np.c_[n.round(2),d.round(3)],axis=0,return_inverse=True)[1].ravel()
  _,w=np.unique(v.round(4),axis=0,return_inverse=True); w=w.ravel(); fw=w[f]; E=np.sort(np.concatenate([fw[:,[0,1]],fw[:,[1,2]],fw[:,[2,0]]]),1); fi=np.tile(np.arange(len(f)),3); 
  # liga por vertice comum + mesmo plano
  K=np.concatenate([np.c_[key,fw[:,k]] for k in range(3)]); fi=np.tile(np.arange(len(f)),3); _,g=np.unique(K,axis=0,return_inverse=True); g=g.ravel(); nf=len(f); cm=coo_matrix((np.ones(len(fi)),(fi,nf+g)),shape=(nf+g.max()+1,)*2); lab=connected_components(cm,directed=False)[1][:nf]
  p['page']=np.full(nf,-1); p['luv']=np.zeros((nf,3,2)); em=np.array([M[k][5]!='' for k in p['mk']]); p['page'][em]=-2
  for L in np.unique(lab):
    s=np.where(lab==L)[0]; a=A[s].sum()
    if em[s].any() or a<.025: continue
    nn=(n[s]*A[s][:,None]).sum(0); nn/=np.linalg.norm(nn); u=np.array([1.,0,0]) if abs(nn[2])>.9 else np.cross([0,0,1.],nn); u/=np.linalg.norm(u); w2=np.cross(nn,u); q=t[s]; U=np.stack([q@u,q@w2],-1); lo=U.reshape(-1,2).min(0); sz=U.reshape(-1,2).max(0)-lo; c=q.reshape(-1,3).mean(0)
    st=p['st']; z=c[2]; dens=1.
    if min(sz)<.012: continue
    out_=False
    if nn[2]<-.7 and z<0: dens=.04
    elif nn[2]>.7 and z>6.1: dens=.3
    elif 'MUROS' in p['name'] and (nn[1]>.8 or (nn[0]<-.8 and c[0]<0) or (nn[0]>.8 and c[0]>11.6)): dens=.08
    elif 'Asfalto' in p['name']: dens=.25
    elif z>7.1: dens=.4
    if p['cat'] in('Móveis','Eletros e plantas','Louças e metais','Portas','Esquadrias','Janelas'): pg=3
    elif 3.0<z<6.05 and 4.3<c[1]<20.6: pg=2
    elif -.12<z<3.0 and 4.15<c[1]<20.61 and .77<c[0]<12.6: pg=1
    else: pg=0
    charts.append([oi,s,U-lo,sz,dens,pg])
print(len(charts),[round(sum(c[3][0]*c[3][1]*c[4]**2 for c in charts if c[5]==g)) for g in range(4)])
S=2048; PAD=3
def pack(cs,k):
  R=[(max(3,int(np.ceil(c[3][0]*k*c[4]))+1),max(3,int(np.ceil(c[3][1]*k*c[4]))+1)) for c in cs]; o=[]; 
  R2=[(w,h,False) if h<=w else (h,w,True) for w,h in R]; od=sorted(range(len(cs)),key=lambda i:(-R2[i][1],-R2[i][0])); shelves=[]; y=0; pos=[None]*len(cs)
  for i in od:
    w,h,r=R2[i]; w+=PAD; h+=PAD
    if w>S: return None
    for sh in shelves:
      if sh[1]>=h and sh[2]+w<=S: pos[i]=(sh[2],sh[0],r); sh[2]+=w; break
    else:
      if y+h>S: return None
      shelves.append([y,h,w]); pos[i]=(0,y,r); y+=h
  return pos
for g in range(4):
  cs=[c for c in charts if c[5]==g]; lo,hi=5,250; best=None
  for _ in range(12):
    k=(lo+hi)/2; q=pack(cs,k)
    if q: best=(k,q); lo=k
    else: hi=k
  k,q=best; print('pagina',g,len(cs),'texels/m',round(k,1))
  for c,(x,y,r) in zip(cs,q):
    U=c[2]*k*c[4]+.5+0; U=U[...,::-1] if r else U; p=out[c[0]]; p['luv'][c[1]]=(U+[x+1,y+1])/S; p['page'][c[1]]=g
print('faces por pagina',{g:sum((p['page']==g).sum() for p in out) for g in range(-2,4)})
pickle.dump(out,open('charts.pkl','wb'))
