from bakescene import *
import time
pages=[int(a) for a in sys.argv[2].split(',')]; spp=int(sys.argv[1])
sc,obs=load(); sc.cycles.samples=spp; sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=4; sc.cycles.glossy_bounces=1; sc.cycles.sample_clamp_indirect=4; sc.render.use_persistent_data=True
b=sc.render.bake; b.use_pass_color=False; b.use_pass_direct=True; b.use_pass_indirect=True; b.margin=0; b.use_clear=True
for g in pages:
  t=time.time(); ob=obs[g]; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
  if g>=0:
    im=bpy.data.images.new(f'bk{g}',2048,2048,float_buffer=True,alpha=True)
    for m in ob.data.materials:
      n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n; n.select=True
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='IMAGE_TEXTURES',margin=0)
    a=np.empty(2048*2048*4,np.float32); im.pixels.foreach_get(a); np.save(f'/tmp/jf/bk{g}.npy',a.reshape(2048,2048,4).astype(np.float16))
  else:
    ca=ob.data.color_attributes.new(name='bk',type='FLOAT_COLOR',domain='CORNER'); ob.data.color_attributes.active_color=ca
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS')
    a=np.empty(len(ca.data)*4,np.float32); ca.data.foreach_get('color',a); np.save('/tmp/jf/bkv.npy',a.reshape(-1,3,4)[...,:3])
  print('BAKED',g,round(time.time()-t),flush=True)
