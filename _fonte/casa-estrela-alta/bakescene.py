import sys; sys.path.insert(0,'/tmp/jf'); from rs import *
import rs
LAMPW=40
def load():
  C=pickle.load(open('/tmp/jf/charts.pkl','rb')); sc=reset(); obs={}
  EMIT['led']=10; EMIT['lamp']=30
  for g in (0,1,2,3,-1,-2):
    V=[];F=[];K=[];L=[];U=[];k=0
    for p in C:
      s=p['page']==g
      if not s.any(): continue
      f=p['f'][s]; u,inv=np.unique(f,return_inverse=True); V.append(p['v'][u]); F.append(inv.reshape(-1,3)+k); k+=len(u); K.append(p['mk'][s]); L.append(p['luv'][s])
    V=np.concatenate(V);F=np.concatenate(F);K=np.concatenate(K);L=np.concatenate(L)
    me=bpy.data.meshes.new(f'pg{g}'); me.from_pydata(V.tolist(),[],F.tolist()); ks=list(dict.fromkeys(K)); 
    for q in ks: me.materials.append(material(q))
    me.polygons.foreach_set('material_index',[ks.index(q) for q in K]); uv=me.uv_layers.new(name='uv'); uv.data.foreach_set('uv',boxuv(V,F,[M[q][1] for q in K]).ravel().astype(np.float32)); lm=me.uv_layers.new(name='lm'); lm.data.foreach_set('uv',L.ravel().astype(np.float32)); me.uv_layers['uv'].active_render=True; me.uv_layers.active=me.uv_layers['lm']
    if g==-1: me.polygons.foreach_set('use_smooth',[True]*len(F)); me.set_sharp_from_angle(angle=math.radians(40))
    ob=bpy.data.objects.new(f'pg{g}',me); sc.collection.objects.link(ob); obs[g]=ob
  rs.G=dict(rs.G); P=rs.G['parts']; rs.G['parts']=[p for p in P if 'mk' not in p or 'Grama Hum' in p.get('name','')]
  build(lights=True,lampW=LAMPW,ext=False,veg=True,skip=lambda p:True); worldpano('/tmp/jf/env.exr',1.); sun(105,38,3.2)
  return sc,obs
