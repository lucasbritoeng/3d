# refaz a luz das paredes atras dos lavatorios dos banhos 2 e 3
from bakescene import *
sc,obs=load(); C=pickle.load(open('/tmp/jf/charts.pkl','rb')); R=[((6.683,8.30),(7.883,8.90)),((8.133,7.55),(9.333,8.15))]; cen=[(9.5,7.05),(8.2,9.6)]
# centro de cada banho p/ escolher a face voltada para dentro
cen=[(8.2,9.3),(9.3,7.3)]
for g in (0,1,2,3):
  V=[];F=[];U=[];k=0
  for p in C:
    if not (p['page']==g).any(): continue
    t=p['v'][p['f']].astype(float); nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12; S=np.zeros(len(t),bool)
    for (lo,hi),c in zip(R,cen):
      e=.03; s=(t[:,:,0].max(1)>lo[0]-e)&(t[:,:,0].min(1)<hi[0]+e)&(t[:,:,1].max(1)>lo[1]-e)&(t[:,:,1].min(1)<hi[1]+e)&(t[:,:,2].min(1)<3.4)&(t[:,:,2].max(1)>3.3)&(abs(nn[:,2])<.1)
      flat=(np.ptp(t[:,:,0],1)<.01)|(np.ptp(t[:,:,1],1)<.01)
      # plano da parede encostado no lavatorio
      d=np.minimum.reduce([abs(t[:,0,0]-lo[0])+9*(np.ptp(t[:,:,0],1)>.01),abs(t[:,0,0]-hi[0])+9*(np.ptp(t[:,:,0],1)>.01),abs(t[:,0,1]-lo[1])+9*(np.ptp(t[:,:,1],1)>.01),abs(t[:,0,1]-hi[1])+9*(np.ptp(t[:,:,1],1)>.01)])
      S|=s&flat&(d<.04)&(p['page']==g)
    if not S.any(): continue
    v=t[S].reshape(-1,3)+np.repeat(nn[S],3,0)*.0008; m=len(v); V.append(v); F.append(np.arange(m).reshape(-1,3)+k); k+=m; U.append(p['luv'][S]); print(g,p['name'],S.sum(),np.round(nn[S],1).tolist()[:3],t[S].reshape(-1,3).min(0),t[S].reshape(-1,3).max(0))
  if not V: continue
  V=np.concatenate(V);F=np.concatenate(F);U=np.concatenate(U)
  me=bpy.data.meshes.new('fg'); me.from_pydata(V.tolist(),[],F.tolist()); me.materials.append(material('ceil').copy()); lm=me.uv_layers.new(name='lm'); lm.data.foreach_set('uv',U.ravel().astype(np.float32)); ob=bpy.data.objects.new('fg',me); sc.collection.objects.link(ob)
  sc.cycles.samples=96; sc.cycles.use_adaptive_sampling=False; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=4
  b=sc.render.bake; b.use_pass_color=False; b.use_clear=True
  im=bpy.data.images.new('b',2048,2048,float_buffer=True,alpha=True); m=me.materials[0]; n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n
  bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='IMAGE_TEXTURES',margin=0)
  a=np.empty(2048*2048*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(2048,2048,4); k=a[...,3]>.5; B=np.load(f'/tmp/jf/bk{g}.npy'); o=B[k][:,:3].astype(np.float32).mean(1); q=a[k][:,:3].mean(1); print('PAG',g,'px',k.sum(),'antes',np.percentile(o,[2,10,50,95]),'depois',np.percentile(q,[2,10,50,95])); np.save(f'/tmp/jf/bk{g}_o3.npy',B); B[k]=a[k].astype(np.float16); np.save(f'/tmp/jf/bk{g}.npy',B); bpy.data.objects.remove(ob)
