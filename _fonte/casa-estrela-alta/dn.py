# dilata margens e filtra o ruido com OIDN via compositor
import sys,bpy,numpy as np,cv2
def dilate(a,m,it=6):
  a=a.copy(); m=m.copy().astype(np.float32)
  for _ in range(it):
    k=np.ones((3,3),np.float32); s=cv2.filter2D(a*m[...,None],-1,k,borderType=cv2.BORDER_CONSTANT); w=cv2.filter2D(m,-1,k,borderType=cv2.BORDER_CONSTANT); n=(m==0)&(w>0); a[n]=s[n]/w[n][:,None]; m[n]=1
  return a,m
def oidn(rgb):
  h,w=rgb.shape[:2]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; im=bpy.data.images.new('i',w,h,float_buffer=True,alpha=False); im.colorspace_settings.name='Linear Rec.709'; b=np.ones((h,w,4),np.float32); b[...,:3]=rgb; im.pixels.foreach_set(b.ravel()); im.update()
  im.filepath_raw='/tmp/jf/_n.exr'; im.file_format='OPEN_EXR'; im.save()
  im=bpy.data.images.load('/tmp/jf/_n.exr')
  sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.engine='CYCLES'; sc.cycles.samples=1
  cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
  ng=bpy.data.node_groups.new('cmp','CompositorNodeTree'); ng.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); sc.compositing_node_group=ng; N=ng.nodes; i=N.new('CompositorNodeImage'); i.image=im; d=N.new('CompositorNodeDenoise'); o=N.new('NodeGroupOutput'); ng.links.new(i.outputs[0],d.inputs[0]); ng.links.new(d.outputs[0],o.inputs[0])
  for s in d.inputs:
    if s.name=='HDR': s.default_value=True
  sc.render.use_compositing=True; s=sc.render.image_settings; s.file_format='OPEN_EXR'; s.color_depth='16'; s.color_mode='RGB'; sc.render.filepath='/tmp/jf/_d.exr'; bpy.ops.render.render(write_still=True)
  from tone import rd
  return rd('/tmp/jf/_d.exr')
if __name__=='__main__':
  sys.path.insert(0,'/tmp/jf')
  for g in sys.argv[1:]:
    a=np.load(f'/tmp/jf/bk{g}.npy').astype(np.float32); m=(a[...,3]>.5)&np.isfinite(a[...,:3]).all(-1); rgb=np.clip(np.nan_to_num(a[...,:3]),0,40); r,_=dilate(rgb,m,5); d=oidn(r)[::-1]
    print(g,m.mean(),np.percentile(rgb[m],[5,50,95,99.5]),'dn err',np.abs(d-r)[m].mean()); d2,_=dilate(d*m[...,None],m,4); np.save(f'/tmp/jf/lm{g}.npy',d2.astype(np.float16))
    cv2.imwrite(f'/tmp/jf/lm{g}.png',(np.clip(d2[::-1,:,::-1]/2,0,1)**(1/2.2)*255).astype(np.uint8)); cv2.imwrite(f'/tmp/jf/lm{g}n.png',(np.clip(r[::-1,:,::-1]/2,0,1)**(1/2.2)*255).astype(np.uint8))
