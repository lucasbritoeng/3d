from bakescene import *
import rs, json
VIEWS=json.load(open('/tmp/jf/views.json'))
def bakedmat(k,g):
  n=f'{k}@{g}'
  if n in bpy.data.materials: return bpy.data.materials[n]
  tex,size,colr,ro,me,ty=M[k]
  if ty or (k=='asphalt' and EXT): return material(k)
  m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new; N.remove(N['Principled BSDF']); out=N['Material Output']; colr=lin(colr)
  gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=max(ro**1.1,.03) if k!='porcelain' else .06
  if me>.9: gl.inputs[0].default_value=(*colr,1); L(gl.outputs[0],out.inputs[0]); return m
  if g>=0:
    uv=N.new('ShaderNodeUVMap'); uv.uv_map='lm'; ti=N.new('ShaderNodeTexImage'); ti.image=LMI[g]; ti.interpolation='Linear'; ti.extension='EXTEND'; L(uv.outputs[0],ti.inputs[0]); lmo=ti.outputs[0]
  else: at=N.new('ShaderNodeAttribute'); at.attribute_name='bk'; lmo=at.outputs['Color']
  mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.clamp_result=False; mx.inputs[7].default_value=(*colr,1); L(lmo,mx.inputs[6]); src=mx.outputs[2]
  if tex:
    uv=N.new('ShaderNodeUVMap'); uv.uv_map='uv'; ti=N.new('ShaderNodeTexImage'); ti.image=bpy.data.images.get(tex) or bpy.data.images.load(f'/tmp/jf/tex/{tex}.png'); ti.image.name=tex; L(uv.outputs[0],ti.inputs[0]); m2=N.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.blend_type='MULTIPLY'; m2.inputs[0].default_value=1; m2.clamp_result=False; L(src,m2.inputs[6]); L(ti.outputs[0],m2.inputs[7]); src=m2.outputs[2]
  em=N.new('ShaderNodeEmission'); L(src,em.inputs[0]); 
  if ro>.7: L(em.outputs[0],out.inputs[0]); return m
  x=N.new('ShaderNodeMixShader'); L(schlick(nt,.055),x.inputs[0]); 
  # rugosos refletem menos no rasante
  if ro>.3:
    mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=max(0,1-ro)**.8; L(x.inputs[0].links[0].from_socket,mm.inputs[0]); L(mm.outputs[0],x.inputs[0])
  L(em.outputs[0],x.inputs[1]); L(gl.outputs[0],x.inputs[2]); L(x.outputs[0],out.inputs[0]); return m
LMI={}
EXT=len(sys.argv)>4
from wb import wb
def setup(ext=False):
  sc,obs=load(); worldpano('/tmp/jf/env.exr',1.,-math.pi/2)
  if ext: context()
  import numpy as np
  for g in range(4):
    a=np.ones((2048,2048,4),np.float32); a[...,:3]=wb(np.load(f'/tmp/jf/lm{g}.npy').astype(np.float32)); im=bpy.data.images.new(f'LM{g}',2048,2048,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'; im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); LMI[g]=im
  ob=obs[-1]; ca=ob.data.color_attributes.new(name='bk',type='FLOAT_COLOR',domain='CORNER'); b=wb(np.load('/tmp/jf/bkv.npy').reshape(-1,3)); ca.data.foreach_set('color',np.c_[b,np.ones(len(b))].astype(np.float32).ravel())
  for g,ob in obs.items():
    for i,m in enumerate(ob.data.materials): 
      if g!=-2: ob.data.materials[i]=bakedmat(m.name,g)
  for k in('leaf','leaf2','trunk','white'):
    m=bpy.data.materials.get(k)
    if m and 'Principled BSDF' in m.node_tree.nodes: b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=b.inputs['Base Color'].default_value; b.inputs['Emission Strength'].default_value=.0 if ext else .32
  sc.render.use_persistent_data=False; c=sc.cycles; c.max_bounces=5; c.diffuse_bounces=1; c.glossy_bounces=3; c.transparent_max_bounces=14; c.use_adaptive_sampling=True; c.adaptive_threshold=.04; c.adaptive_min_samples=6; c.sample_clamp_indirect=3
  for o in bpy.data.objects:
    if o.type=='LIGHT' and o.data.type=='SPOT': o.hide_render=True
  return sc,obs
if __name__=='__main__':
  W=int(sys.argv[1]); spp=int(sys.argv[2]); ids=sys.argv[3].split(','); ext=len(sys.argv)>4
  PERSP={'g_sala':((5.0,13.3,1.5),(2.2,9.6,1.05),19),'g_gourmet':((6.1,13.9,1.55),(2.6,18.2,1.15),18),'g_jantar':((1.35,18.3,1.5),(5.2,14.6,1.1),18),'g_suite4':((5.2,14.5,4.6),(1.6,17.6,3.85),18),'g_intima':((4.9,8.6,4.7),(2.7,13.2,4.1),18),'g_banho4':((9.6,17.0,4.7),(12.1,19.9,4.1),18)}
  setup(ext)
  for i in ids:
    if i.startswith('g_'): p,t,L=PERSP[i]; camera(p,t,L); render(f'/tmp/jf/{i}.exr',W,W*5//8,spp); continue
    v=VIEWS[i]; camera(v['p'],pano=True); render(f'/tmp/jf/pano_{i}.exr',W,W//2,spp)

