from bakescene import *
sc,obs=load(); C=pickle.load(open('/tmp/jf/charts.pkl','rb'))
p=[q for q in C if q['name'].startswith('Forro composto') and abs(q['v'][:,1].min()-2.3)<.01 and q['v'][:,2].max()<3][0]; s=p['page']==1; f=p['f'][s]
me=bpy.data.meshes.new('fg'); v=p['v'].copy(); v[:,2]-=.0008; me.from_pydata(v.tolist(),[],f.tolist()); me.materials.append(material('ceil').copy()); lm=me.uv_layers.new(name='lm'); lm.data.foreach_set('uv',p['luv'][s].ravel().astype(np.float32)); ob=bpy.data.objects.new('fg',me); sc.collection.objects.link(ob)
sc.cycles.samples=48; sc.cycles.use_adaptive_sampling=False; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=4
b=sc.render.bake; b.use_pass_color=False; b.use_clear=True
im=bpy.data.images.new('b',2048,2048,float_buffer=True,alpha=True); m=me.materials[0]; n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='IMAGE_TEXTURES',margin=0)
a=np.empty(2048*2048*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(2048,2048,4); k=a[...,3]>.5; B=np.load('/tmp/jf/bk1.npy'); print('antes',B[k][:,:3].mean(0),'depois',a[k][:,:3].mean(0),k.sum()); B[k]=a[k].astype(np.float16); np.save('/tmp/jf/bk1.npy',B)
