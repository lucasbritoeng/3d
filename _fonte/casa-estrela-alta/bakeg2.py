# refaz a luz do piso dos banhos 2 e 3 (lavatorio mudou de altura)
from bakescene import *
sc,obs=load(); C=pickle.load(open('/tmp/jf/charts.pkl','rb')); V=[];F=[];U=[];k=0
for p in C:
    if not p['name'].startswith('Piso:FORA DO BOX:6955301'): continue
    t=p['v'][p['f']]; z=t[:,:,2]; s=(p['page']==2)&(np.abs(z-3.16).max(1)<.003)
    if not s.any(): continue
    v=p['v'].copy(); v[:,2]+=.0008; V.append(v); F.append(p['f'][s]+k); k+=len(v); U.append(p['luv'][s]); print(p['name'],s.sum(),t[s].reshape(-1,3).min(0),t[s].reshape(-1,3).max(0))
V=np.concatenate(V);F=np.concatenate(F);U=np.concatenate(U)
me=bpy.data.meshes.new('fg'); me.from_pydata(V.tolist(),[],F.tolist()); me.materials.append(material('ceil').copy()); lm=me.uv_layers.new(name='lm'); lm.data.foreach_set('uv',U.ravel().astype(np.float32)); ob=bpy.data.objects.new('fg',me); sc.collection.objects.link(ob)
sc.cycles.samples=96; sc.cycles.use_adaptive_sampling=False; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=4
b=sc.render.bake; b.use_pass_color=False; b.use_clear=True
im=bpy.data.images.new('b',2048,2048,float_buffer=True,alpha=True); m=me.materials[0]; n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='IMAGE_TEXTURES',margin=0)
a=np.empty(2048*2048*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(2048,2048,4); k=a[...,3]>.5; B=np.load('/tmp/jf/bk2.npy'); o=B[k][:,:3].astype(np.float32).mean(1); q=a[k][:,:3].mean(1); print('px',k.sum(),'antes p5,50,95',np.percentile(o,[5,50,95]),'depois',np.percentile(q,[5,50,95])); np.save('/tmp/jf/bk2_old.npy',B); B[k]=a[k].astype(np.float16); np.save('/tmp/jf/bk2.npy',B)
