import sys; sys.path.insert(0,'/tmp/jf'); from rs import *
import rs
# uso: hero.py nome larg alt spp
CAM={'capa':((-1.2,-11.2,1.5),(6.6,6,3.0),21.5),'capa-v':((0.4,-13.6,1.5),(5.85,6,2.0),25.5),'fundos':((-.75,24.35,1.75),(6.6,15.2,2.35),17)}
sc=reset(); EMIT['led']=22; EMIT['lamp']=60; 
for k in('leaf','leaf2','trunk'): material(k)
build(lights=True,lampW=34,skip=lambda p:'Asfalto' in p['name']); world(262,1.0,.17,sun=False)
c=sc.cycles; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=14; c.adaptive_threshold=.02
# luz de contorno suave do ceu poente na fachada
a=bpy.data.lights.new('fill','AREA'); a.energy=130; a.size=22; a.color=(.62,.74,1); o=bpy.data.objects.new('fill',a); o.location=(-6,-26,15); o.rotation_euler=(Vector((6,5,3))-Vector((-6,-26,15))).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=False; sc.collection.objects.link(o)
# embutidos de jardim e luz da piscina
for x,y,z,e in ((1.65,2.75,-.02,9),(2.7,2.6,-.02,10),(3.8,21.6,-1.2,0),(12.0,2.6,.0,0)):
  if e: l=bpy.data.lights.new('g','SPOT'); l.energy=e*4; l.spot_size=1.5; l.spot_blend=1; l.shadow_soft_size=.05; l.color=(1,.78,.5); g=bpy.data.objects.new('g',l); g.location=(x,y,z+.05); g.rotation_euler=(math.pi-.12,0,0); sc.collection.objects.link(g)
for x,y,z in ((3.6,24.1,-.7),(3.6,21.4,-.7),(.2,20.3,-.3)):
  l=bpy.data.lights.new('p','POINT'); l.energy=26; l.color=(.55,.85,1); l.shadow_soft_size=.12; g=bpy.data.objects.new('p',l); g.location=(x,y,z); sc.collection.objects.link(g)
n=sys.argv[1]; p,t,L=CAM[n]; co=camera(p,t,L)
if n=='capa': co.data.shift_x=-.125; co.data.shift_y=.035
render(f'/tmp/jf/hero_{n}.exr',int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))
