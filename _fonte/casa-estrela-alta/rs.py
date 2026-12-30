import bpy,pickle,numpy as np,time,sys,os,math
from mathutils import Vector,Matrix
G=pickle.load(open('/tmp/jf/geo.pkl','rb')); M=G['M']; RNG=np.random.default_rng(5)
def lin(c): c=np.array(c,float); return tuple(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))
def reset():
  bpy.ops.wm.read_factory_settings(use_empty=True)
  sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.diffuse_bounces=5; c.glossy_bounces=4; c.transmission_bounces=6; c.transparent_max_bounces=16; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6; c.sample_clamp_direct=0; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_light_tree=True
  sc.render.threads_mode='AUTO'; sc.render.use_persistent_data=True; sc.view_settings.view_transform='Standard'
  return sc
_m={}
def schlick(nt,r0,nrm=None):
  N=nt.nodes; lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; p=N.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=5; m=N.new('ShaderNodeMath'); m.operation='MULTIPLY_ADD'; m.inputs[1].default_value=1-r0; m.inputs[2].default_value=r0; nt.links.new(lw.outputs['Facing'],p.inputs[0]); nt.links.new(p.outputs[0],m.inputs[0])
  if nrm: nt.links.new(nrm,lw.inputs['Normal'])
  return m.outputs[0]
def material(k):
  if k in _m: return _m[k]
  tex,size,colr,ro,me,ty=M[k]; m=bpy.data.materials.new(k); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; b=N['Principled BSDF']; out=N['Material Output']
  colr=lin(colr)
  if ty=='glass':
    N.remove(b); t=N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*[x**.5 for x in colr],1) if k!='glassb' else (.62,.5,.36,1); g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=ro*.6+.0; g.inputs[0].default_value=(1,1,1,1); x=N.new('ShaderNodeMixShader'); nt.links.new(schlick(nt,.07),x.inputs[0])
    if k=='frost':
      d=N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.85,.9,.9,1); y=N.new('ShaderNodeMixShader'); y.inputs[0].default_value=.4; nt.links.new(t.outputs[0],y.inputs[1]); nt.links.new(d.outputs[0],y.inputs[2]); nt.links.new(y.outputs[0],x.inputs[1])
    else: nt.links.new(t.outputs[0],x.inputs[1])
    nt.links.new(g.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],out.inputs[0]); _m[k]=m; return m
  if ty=='emit':
    N.remove(b); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*colr,1); e.inputs[1].default_value=EMIT[k]; nt.links.new(e.outputs[0],out.inputs[0]); _m[k]=m; return m
  b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=me
  if tex:
    im=bpy.data.images.get(tex) or bpy.data.images.load(f'/tmp/jf/tex/{tex}.png'); im.name=tex; ti=N.new('ShaderNodeTexImage'); ti.image=im
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(*colr,1); nt.links.new(ti.outputs[0],mx.inputs[6]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    bs={'deck':.15,'stone':1,'fabric':.12,'rug':.5,'concrete':.1,'hex':.4,'asphalt':.4,'sidewalk':.2,'plaster':.05,'grass':.5}.get(tex,0)
    if bs:
      bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=min(bs,1); bp.inputs['Distance'].default_value=.02 if tex=='stone' else .004
      src=ti
      if tex=='stone': src=N.new('ShaderNodeTexImage'); src.image=bpy.data.images.load('/tmp/jf/tex/stone_h.png'); src.image.colorspace_settings.name='Non-Color'
      nt.links.new(src.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
  else: b.inputs['Base Color'].default_value=(*colr,1)
  if k in('leaf','leaf2'): b.inputs['Subsurface Weight'].default_value=.0; b.inputs['Transmission Weight'].default_value=0
  _m[k]=m; return m
def boxuv(v,f,size):
  t=v[f].astype(float); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.abs(n).argmax(1); uv=np.zeros((len(f),3,2))
  for ax,(p,q) in {0:(1,2),1:(0,2),2:(0,1)}.items():
    s=a==ax; uv[s]=t[s][:,:,[p,q]]
  return uv/np.asarray(size)[:,None,None]
def mkmesh(name,v,f,mk):
  me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); ks=list(dict.fromkeys(mk)); 
  for k in ks: me.materials.append(material(k))
  ix={k:i for i,k in enumerate(ks)}; me.polygons.foreach_set('material_index',[ix[k] for k in mk])
  uv=me.uv_layers.new(name='uv'); uv.data.foreach_set('uv',boxuv(v,f,[M[k][1] for k in mk]).ravel().astype(np.float32))
  if len(f)>400:
    me.polygons.foreach_set('use_smooth',[True]*len(f)); 
    me.set_sharp_from_angle(angle=math.radians(35))
  ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); return ob
def leafmesh(name,n,rad,L,W,mat,flat=False,seed=1):
  r=np.random.default_rng(seed); d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; p=d*np.array(rad)*(.72+.3*r.random((n,1))**.5)
  u=r.normal(size=(n,3)); u=u-d*(u*d).sum(1)[:,None]*.6; u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(d,u); w/=np.maximum(np.linalg.norm(w,axis=1)[:,None],1e-6); l=L*(.6+.7*r.random((n,1)))
  v=np.stack([p,p+u*l*.5+w*W,p+u*l,p+u*l*.5-w*W],1).reshape(-1,3); f=np.arange(n)[:,None]*4+np.array([[0,1,2,3]]); me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); 
  for k in mat: me.materials.append(material(k))
  me.polygons.foreach_set('material_index',r.integers(0,len(mat),n)); return me
def inst(me,p,s=1,rz=0,col=None):
  ob=bpy.data.objects.new(me.name,me); ob.location=p; ob.scale=(s,s,s) if np.isscalar(s) else s; ob.rotation_euler=(0,0,rz); (col or bpy.context.scene.collection).objects.link(ob); return ob
def blade_plant(name,n,h,spread,w,mat,seed=2,seg=6):
  r=np.random.default_rng(seed); V=[];F=[]
  for i in range(n):
    a=r.random()*2*np.pi; hh=h*(.6+.5*r.random()); sp=spread*(.4+.8*r.random()); s=np.linspace(0,1,seg+1); x=sp*s**1.6; z=hh*(s*1.25-.45*s**2.6); ww=w*np.sin(np.pi*np.clip(s*.9+.08,0,1)); c,sn=np.cos(a),np.sin(a); b=len(V)
    for q in range(seg+1): V+= [(x[q]*c-ww[q]*sn,x[q]*sn+ww[q]*c,z[q]),(x[q]*c+ww[q]*sn,x[q]*sn-ww[q]*c,z[q])]
    F+=[(b+2*q,b+2*q+1,b+2*q+3,b+2*q+2) for q in range(seg)]
  me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); 
  for k in mat: me.materials.append(material(k))
  me.polygons.foreach_set('material_index',r.integers(0,len(mat),len(F)//seg).repeat(seg)); return me
def cyl(name,r0,r1,h,mat,n=16):
  a=np.linspace(0,2*np.pi,n,endpoint=False); V=[(r0*np.cos(t),r0*np.sin(t),0) for t in a]+[(r1*np.cos(t),r1*np.sin(t),h) for t in a]; F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))]; me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(material(mat)); return me
EMIT={'led':14,'lamp':40}
def build(lights=True,lampW=16,ext=True,veg=True,skip=lambda p:False,night=0.):
  obs=[]
  for p in G['parts']:
    if 'plant' in p or 'water' in p or skip(p): continue
    ob=mkmesh(p['name'][:50],p['v'],p['f'],p['mk']); ob['pid']=p['id']; obs.append((ob,p))
  # agua
  for p in G['parts']:
    if 'water' in p:
      me=bpy.data.meshes.new('agua'); me.from_pydata([(x,y,p['z']) for x,y in p['water']],[],[tuple(range(len(p['water'])))]); m=bpy.data.materials.new('agua'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; N.remove(N['Principled BSDF']); t=N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.55,.86,.92,1); g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.01; x=N.new('ShaderNodeMixShader'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=5; no.inputs['Detail'].default_value=2; tc=N.new('ShaderNodeTexCoord'); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.03
      L=nt.links.new; L(tc.outputs['Object'],no.inputs['Vector']); L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],g.inputs['Normal']); L(schlick(nt,.025,bp.outputs[0]),x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(g.outputs[0],x.inputs[2]); L(x.outputs[0],N['Material Output'].inputs[0]); me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new('agua',me))
  if lights:
    ring=cyl('spotring',.055,.055,.006,'white'); disc=cyl('spotled',.042,.042,.004,'lamp')
    for i,(n,x,y,z) in enumerate(G['lamps']):
      inst(ring,(x,y,z-.006)); inst(disc,(x,y,z-.009)); l=bpy.data.lights.new('l','SPOT'); l.energy=lampW*(1.6 if n in('garagem','escada') else 1); l.spot_size=math.radians(150); l.spot_blend=1; l.shadow_soft_size=.05; l.color=(1,.90,.78); lo=bpy.data.objects.new('l',l); lo.location=(x,y,z-.03); bpy.context.scene.collection.objects.link(lo)
  if veg: vegetation(ext)
  if ext: context()
  return obs
def vegetation(ext=True):
  bush=leafmesh('bush',2600,(.36,.36,.42),.075,.018,['leaf','leaf2'],seed=3); cone=leafmesh('cone',1500,(.20,.20,.42),.06,.014,['leaf'],seed=4); vase=blade_plant('vase',46,.52,.30,.022,['leaf','leaf2']); pot=cyl('pot',.10,.13,.16,'white'); soil=cyl('soil',.12,.12,.01,'trunk')
  palm=blade_plant('palm',1,1,1,1,['leaf'])
  for p in G['parts']:
    if p.get('plant')=='bush': 
      x,y,_=p['c']; 
      if 1.4<x<4 and 4.3<y<8.3: inst(vase,(x,y,p['z']+.15),1.35,x*7); inst(pot,(x,y,p['z']),1.2); continue
      inst(bush,(x,y,p['z']+.52),1,x*9+y); inst(cyl('tr',.025,.02,.3,'trunk'),(x,y,p['z']))
    elif p.get('plant')=='vase': x,y,_=p['c']; inst(pot,(x,y,p['z']),.8); inst(vase,(x,y,p['z']+.1),.8,x*5)
    elif p.get('plant')=='palm':
      x,y,_=p['c']; x=2.6; y=3.75; z=.70; inst(cyl('ptr',.05,.035,.9,'trunk'),(x,y,z)); r=np.random.default_rng(8); V=[];F=[]
      for i in range(15): # folhas pinadas
        a=i*2.399; up=.55+.5*r.random(); Ln=.95
        for s in np.linspace(.12,1,26):
          cx=Ln*s; cz=.9+up*s-1.05*s**2.2*.75; w=.26*np.sin(np.pi*min(s*.85+.12,1)); 
          for sg in(-1,1):
            b=len(V); q=[(cx,0,cz),(cx+.02,0,cz),(cx+.10,sg*w,cz-.10*s-.03)]; V+=[(u*np.cos(a)-t*np.sin(a),u*np.sin(a)+t*np.cos(a),h) for u,t,h in q]; F.append((b,b+1,b+2))
      me=bpy.data.meshes.new('palmf'); me.from_pydata(V,[],F); me.materials.append(material('leaf2')); inst(me,(x,y,z))
  for y in np.arange(5.9+.6,24.2,1.05):
    if 19.0<y<19.9: continue
    x=-1.615*y/25+.52; 
    if 19.8<y<23.3: continue
    inst(cone,(x,y,.32),(1,1,1),y)
  for x in np.arange(4.4,11.7,.62): inst(cone,(x,24.66,.30),(.8,.8,.95),x)
  # grama
  tuft=blade_plant('tuft',9,.045,.028,.0022,['leaf','leaf2'],seed=11,seg=2); col=bpy.data.collections.new('gr'); bpy.context.scene.collection.children.link(col)
  from shapely.geometry import Polygon,Point; from shapely import prepare,contains_xy
  A=[Polygon([(-1.13,18.95),(.77,18.95),(.77,13.45),(1.13,13.45),(1.13,8.15),(1.38,8.15),(1.38,3.0),(3.93,3),(3.93,2.15),(11.7,2.15),(11.6,0),(0,0),(-.1,2)]).difference(Polygon([(3.93,1.5),(3.93,1.9),(11.6,1.9),(11.6,1.5)])).difference(Polygon([(3.93,.85),(3.93,1.3),(11.6,1.3),(11.6,.85)])).difference(Polygon([(3.93,.25),(3.93,.65),(11.6,.65),(11.6,.25)])),
     Polygon([(10.48,13.45),(10.82,13.45),(10.82,16.6),(12.52,16.6),(12.25,12.45),(11.5,12.45),(11.5,9.1),(12.04,9.1),(11.99,8.3),(10.48,8.3)]),Polygon([(4.07,24.85),(11.87,24.85),(11.87,24.45),(4.07,24.45)]),Polygon([(-1.45,24.85),(3.27,24.85),(3.27,24.45),(.37,24.45),(.37,23.25),(-1.03,23.25),(-1.03,19.85),(-1.13,19.85)])]
  g=[p for p in G['parts'] if 'Grama Hum' in p.get('name','')][0]; T=g['v'][g['f']]; nz=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,2]; T=T[nz>0]
  def zat(x,y): return np.interp(y,[0,.9,1.8,2.9,3.2],[-.27,-.2,-.12,-.06,-.05])
  # usa pontos + geometry nodes para instanciar
  P=[]
  for a in A:
    x0,y0,x1,y1=a.bounds; n=int((x1-x0)*(y1-y0)*1500); q=RNG.random((n,2))*[x1-x0,y1-y0]+[x0,y0]; q=q[contains_xy(a,q[:,0],q[:,1])]; P.append(q)
  P=np.concatenate(P); scatter('grama',np.c_[P,zat(P[:,0],P[:,1])],tuft)
def _sv(n,t,a,b):
  for i in n.inputs:
    if i.type==t and i.name=='Min': i.default_value=a
    if i.type==t and i.name=='Max': i.default_value=b
def _so(n,t): return [o for o in n.outputs if o.type==t][0]
def scatter(name,P,me,smin=.7,smax=1.3):
  pm=bpy.data.meshes.new(name); pm.from_pydata(P.tolist(),[],[]); ob=bpy.data.objects.new(name,pm); bpy.context.scene.collection.objects.link(ob); src=bpy.data.objects.new(name+'_src',me); bpy.context.scene.collection.objects.link(src); src.location=(0,0,-60)
  ng=bpy.data.node_groups.new(name,'GeometryNodeTree'); ng.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=ng.nodes; i=N.new('NodeGroupInput'); o=N.new('NodeGroupOutput'); ip=N.new('GeometryNodeInstanceOnPoints'); oi=N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value=src; r=N.new('FunctionNodeRandomValue'); r.data_type='FLOAT_VECTOR'; _sv(r,'VECTOR',(-.15,-.15,0),(.15,.15,6.28)); s=N.new('FunctionNodeRandomValue'); s.data_type='FLOAT'; _sv(s,'VALUE',smin,smax); L=ng.links.new
  mp=N.new('GeometryNodeMeshToPoints'); L(i.outputs[0],mp.inputs[0]); L(mp.outputs[0],ip.inputs['Points']); L(oi.outputs['Geometry'],ip.inputs['Instance']); L(_so(r,'VECTOR'),ip.inputs['Rotation']); L(_so(s,'VALUE'),ip.inputs['Scale']); L(ip.outputs[0],o.inputs[0]); md=ob.modifiers.new('g','NODES'); md.node_group=ng
def treemesh():
  r=np.random.default_rng(21); V=[];F=[]
  for b in range(9):
    a=r.random()*6.28; q=r.random()**.5*1.7; c=np.array([q*np.cos(a),q*np.sin(a),r.uniform(-.6,1.9)]); R=r.uniform(.8,1.5); n=900
    d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; p=c+d*R*np.array([1,1,.8])*(.75+.3*r.random((n,1))); u=r.normal(size=(n,3)); u-=d*(u*d).sum(1)[:,None]*.5; u/=np.linalg.norm(u,axis=1)[:,None]; w=np.cross(d,u); l=.34*(.6+.8*r.random((n,1))); k=sum(len(x) for x in V)
    V.append(np.stack([p,p+u*l*.5+w*.09,p+u*l,p+u*l*.5-w*.09],1).reshape(-1,3)); F.append(np.arange(n)[:,None]*4+np.array([[0,1,2,3]])+k)
  V=np.concatenate(V);F=np.concatenate(F); me=bpy.data.meshes.new('arv'); me.from_pydata(V.tolist(),[],F.tolist()); me.materials.append(material('leaf')); me.materials.append(material('leaf2')); me.polygons.foreach_set('material_index',r.integers(0,2,len(F))); return me
def context(near=True):
  sc=bpy.context.scene
  def slab(n,a,b,mat):
    v=np.array([(a[0],a[1],a[2]),(b[0],a[1],a[2]),(b[0],b[1],a[2]),(a[0],b[1],a[2])],np.float32); mkmesh(n,v,np.array([[0,1,2],[0,2,3]]),np.array([mat]*2,dtype=object))
  slab('rua',(-120,-9.5,-.405),(130,-1.5,0),'asphalt'); slab('calc e',(-120,-1.5,-.26),(-.5,0,0),'sidewalk'); slab('calc d',(12.1,-1.5,-.26),(130,0,0),'sidewalk'); slab('calc f',(-120,-11,-.26),(130,-9.5,0),'sidewalk')
  for i,(x0,x1) in enumerate(((-120,-.5),(12.1,130))):
    v=np.array([(x0,-1.5,-.41),(x1,-1.5,-.41),(x1,-1.5,-.26),(x0,-1.5,-.26)],np.float32); mkmesh('guia',v,np.array([[0,1,2],[0,2,3]]),np.array(['sidewalk']*2,dtype=object))
  M['terra']=(None,1,(.27,.36,.16),.95,0,''); slab('viz e',(-120,0,-.28),(-.02,60,0),'terra'); slab('viz d',(11.62,0,-.281),(130,60,0),'terra'); slab('fundo',(-120,25,-.282),(130,90,0),'terra'); slab('frente',(-120,-70,-.282),(130,-11,0),'terra')
  # colinas
  n=140; a=np.linspace(0,2*np.pi,n,endpoint=False); rr=np.array([80,120,170,240,330,420]); H=np.array([-1,5,15,30,44,30]); r=np.random.default_rng(4); ph=r.random(8)*6.28; prof=sum(np.sin(a*(k+2)+ph[k])/(k+1.5) for k in range(8))*.5+1; V=[];F=[]
  for q,(R,h) in enumerate(zip(rr,H)):
    for t,pf in zip(a,prof): V.append((6+R*np.cos(t),12+R*np.sin(t),-.5+h*pf+ (r.normal()*1.2 if q else 0)))
  for q in range(len(rr)-1):
    for i in range(n): j=(i+1)%n; F+=[(q*n+i,(q+1)*n+i,(q+1)*n+j),(q*n+i,(q+1)*n+j,q*n+j)]
  M['colina']=(None,1,(.30,.40,.24),1,0,''); V=np.array(V,np.float32); F=np.array(F); h=mkmesh('colinas',V,F,np.array(['colina']*len(F),dtype=object)); 
  tree=treemesh(); P=[]
  for k in range(3600):
    t=r.random()*6.283; R=85+r.random()**.8*300; i=int(t/6.283*n)%n; z=np.interp(R,rr,H)*prof[i]-.5; P.append((6+R*np.cos(t),12+R*np.sin(t),z+2.2))
  for k in range(60 if near else 0):
    x=r.uniform(-75,85); y=r.choice([r.uniform(34,75),r.uniform(-60,-17)]); P.append((x,y,2.5))
  scatter('arvores',np.array(P),tree,.7,1.7)
def world(sun_az,sun_el,strength=1.,sun=True,az_is_plan=False):
  """azimute real; norte = 27 graus horario a partir de +y"""
  w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; s=nt.nodes.new('ShaderNodeTexSky')
  a=math.radians(sun_az+27)
  try: s.sky_type='MULTIPLE_SCATTERING'
  except Exception: pass
  s.sun_elevation=math.radians(sun_el); s.sun_rotation=a; s.sun_disc=False; s.altitude=700
  nt.links.new(s.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=strength
  if sun:
    l=bpy.data.lights.new('sol','SUN'); l.energy=sun if sun is not True else 4; l.angle=math.radians(.8); e=max(sun_el,0); l.color=(1,.95,.87) if e>25 else (1,.80,.58); o=bpy.data.objects.new('sol',l); d=Vector((math.sin(a)*math.cos(math.radians(e)),math.cos(a)*math.cos(math.radians(e)),math.sin(math.radians(e)))); o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
def camera(p,t=None,lens=24,pano=False):
  sc=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; o.location=p; c.clip_start=.02; c.clip_end=2000
  if pano: c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; o.rotation_euler=(math.pi/2,0,0)
  else: c.lens=lens; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
  return o
def render(path,w,h,spp):
  sc=bpy.context.scene; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100; sc.cycles.samples=spp; s=sc.render.image_settings; s.file_format='OPEN_EXR'; s.color_depth='16'; s.color_mode='RGB'; sc.render.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); print('OK',path,round(time.time()-t,1),flush=True)

def worldpano(path,strength,rot=0):
  w=bpy.data.worlds.new('wp'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(path); mp=nt.nodes.new('ShaderNodeMapping'); tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); mp.inputs['Rotation'].default_value=(0,0,rot); nt.links.new(mp.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=strength
def sun(az,el,energy,col=(1,.95,.87)):
  a=math.radians(az+27); e=math.radians(el); l=bpy.data.lights.new('sol','SUN'); l.energy=energy; l.angle=math.radians(.8); l.color=col; o=bpy.data.objects.new('sol',l); d=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))); o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
