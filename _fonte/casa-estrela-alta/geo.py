import pickle,numpy as np
from shapely.geometry import Polygon,Point,box
o=pickle.load(open('loc.pkl','rb'))
# nome: textura, tamanho m, cor(srgb), rugosidade, metal, tipo
M={
'paint':('plaster',2,(.93,.915,.885),.75,0,''),'ceil':('plaster',2,(.96,.955,.94),.85,0,''),'dark':('plaster',2,(.215,.22,.23),.6,0,''),
'muro':('plaster',2,(.60,.585,.565),.85,0,''),'porcelain':('porcelain',2.4,(1,1,1),.16,0,''),'bath':('bath',1.2,(1,1,1),.25,0,''),'boxtile':('boxtile',1.2,(1,1,1),.25,0,''),
'deck':('deck',1.2,(1,1,1),.55,0,''),'granite':('granite',.8,(1,1,1),.18,0,''),'granite_b':('granite',.8,(1,1,1),.5,0,''),'grass':('grass',2,(1,1,1),.95,0,''),'concrete':('concrete',3,(1,1,1),.6,0,''),
'hex':('hex',1,(1,1,1),.8,0,''),'asphalt':('asphalt',3,(1,1,1),.85,0,''),'sidewalk':('sidewalk',2,(1,1,1),.85,0,''),'pooltile':('pooltile',1.2,(1,1,1),.2,0,''),
'stone':('stone',2.4,(1,1,1),.85,0,''),'wood':('wood',1.2,(.95,.96,.98),.42,0,''),'slat':('wood',1.2,(.93,.86,.80),.5,0,''),'wood_dark':('wood_dark',1.2,(1,1,1),.38,0,''),'wood_cab':('wood_cab',1.2,(1,1,1),.4,0,''),
'white':(None,1,(.93,.93,.915),.32,0,''),'greyl':(None,1,(.36,.365,.37),.35,0,''),'black':(None,1,(.045,.045,.05),.35,0,''),'frame':(None,1,(.13,.135,.14),.4,.3,''),
'chrome':(None,1,(.88,.88,.9),.08,1,''),'steel':(None,1,(.70,.70,.71),.28,1,''),'ceramic':(None,1,(.95,.95,.94),.08,0,''),'blue':(None,1,(.12,.33,.62),.45,0,''),
'fabric':('fabric',.5,(.80,.765,.715),.95,0,''),'linen':('fabric',.5,(.97,.965,.95),.95,0,''),'fabricd':('fabric',.5,(.34,.345,.355),.95,0,''),'beige':('fabric',.5,(.72,.66,.575),.95,0,''),
'rug':('rug',1,(.83,.80,.75),1,0,''),'leather':(None,1,(.90,.89,.865),.45,0,''),'cloth1':('fabric',.5,(.45,.27,.16),.95,0,''),'cloth2':('fabric',.5,(.25,.255,.26),.95,0,''),'cloth3':('fabric',.5,(.62,.62,.62),.95,0,''),'cloth4':('fabric',.5,(.72,.70,.53),.95,0,''),'cloth5':('fabric',.5,(.16,.36,.60),.95,0,''),'cloth6':('fabric',.5,(.06,.06,.065),.95,0,''),
'tv':(None,1,(.015,.015,.018),.07,0,''),'pvc':(None,1,(.12,.36,.66),.4,0,''),
'glass':(None,1,(.86,.93,.93),0,0,'glass'),'glassg':(None,1,(.80,.92,.90),0,0,'glass'),'glassb':(None,1,(.72,.60,.45),0,0,'glass'),'frost':(None,1,(.90,.93,.93),.35,0,'glass'),
'leaf':(None,1,(.17,.29,.09),.6,0,''),'leaf2':(None,1,(.24,.38,.13),.55,0,''),'trunk':(None,1,(.36,.27,.19),.9,0,''),'copper':(None,1,(.72,.45,.33),.2,1,''),
'led':(None,1,(1,.86,.66),1,0,'emit'),'lamp':(None,1,(1,.90,.76),1,0,'emit'),'gate':(None,1,(.14,.145,.15),.45,.2,''),'roof':(None,1,(.55,.56,.57),.4,.6,''),
}
S2M={'Pavimento 01':'sidewalk','1 PINTURA MUROS EXTERNOS':'muro','Asfalto 09':'asphalt','Suvinil - açucar cristal':'paint','Pintura Cinza Escuro':'frame','Madeira 14':'wood','.POLIURETANO':'steel','.Água growarq':'boxtile','.Água growarq(1)':'boxtile','L2V - Argamassa':'deck','L2V - Granito Branco Siena':'granite','Grama 04':'grass','.Concreto':'concrete','.Piso concreto':'porcelain','.Piso concreto dep':'concrete','Banheiro_Ellos':'bath','Janela Granito':'frame','Vidro janela':'glass','.Vidro transparente':'glass','GRANITO BRANCO SIENA':'granite_b','Porta - Puxador':'steel','Ellos - light source pouco luminoso':'led','.vidro verde_growarq':'glassg','PVC Branco':'pvc','Esquadrias - Vidro':'glass','Aço 04, Escovado':'frame','Esquadrias - Vidro champagne':'glass','Linen - Beige':'beige','Tecido Bege':'beige','Tecido Branco':'linen','Laca Cinza Escura':'greyl','Cherry':'steel','Laca Azul Claro':'white','Cor 02':'wood_cab','Glass, Clear Glazing':'glass','.Árvores':'leaf','TV Frame material':'black','TV Body material':'black','TV Screen material':'tv','MDF - Branco padrão':'white','MDF - Madeirado 2':'wood_cab','.Pintura preta':'black','TECIDO SOFÁ':'fabric','.Madeira':'wood_dark','.Pintura branca':'ceil','Vidro fosco 07':'frost','SI_RPC Azul':'leaf2','SI_RPC Raiz':'trunk','Madeira 34, Feixes':'wood_dark','Tecido - Tapete':'rug','Steelcase - 2409 Clear Maple':'wood_dark','Spruce':'wood_dark','COURO BRANCO':'leather','NOGUEIRA COM VERNIZ FOSCO':'wood_dark','.madeira_growarq':'wood','.madeira ripada_growarq':'slat','Wood':'wood','Material pré-definido de parede':'frame','.metal aço inox_growarq':'steel','.pintura bege brilho_growarq':'leather','Azulejos 15':'pooltile','.Projeção':'granite_b','SEXTAVADO':'hex','Telhas 03, solares':'roof','.vidro_growarq':'glassg','Porcelain':'ceramic','Blks - Glass - Reflecta Bronze':'glassb','Blks - Metal - Copper - Polished':'copper','.Granito':'ceramic','COR DO PORTÃO':'gate','Aço':'steel','Latão':'copper','.plástico preto_growarq':'black','.plástico azul_growarq':'blue','pintura preto':'black','detalhe cromado':'chrome','Metal preto':'black','Plastico preto':'black','Pintura em metal branco briho':'white','Vidro Escurecido':'tv','.metal alumínio cor cinza escuro acetinado_growarq':'greyl','FES_STEEL AISI-316':'steel'}
def smat(n,name):
  if n in S2M: return S2M[n]
  if 'BMCD2AR3' in n:
    return {'Brown, dark':'cloth1','Gray, dark':'cloth2','Gray, light':'cloth3','Tan, medium':'cloth4','Cerulean':'cloth5','Black':'cloth6','Gray, medium':'steel'}[n.split('\\')[-1]]
  if 'Deca GE17' in n: return 'ceramic'
  if any(k in n for k in('Cromo','Chrome','Cromado','Inox','Stainless, Pol')): return 'chrome'
  if 'Stainless' in n or 'Aluminium' in n: return 'steel'
  if 'Wood - Painted - White' in n or 'ABS Branco' in n or 'Metal Branco' in n: return 'white'
  if 'Black' in n or 'Mirror' in n: return 'black'
  if 'IfcDoor' in n or n=='IfcDoor': return 'gate'
  if n=='DefaultMaterial': return 'leaf' if 'Palmeira' in name else 'chrome' if 'Torneira' in name else 'steel'
  return 'steel' if 'Metal' in n or 'Grid' in n else 'white'
CAT={'IfcWallStandardCase':'Paredes','IfcWall':'Paredes','IfcSlab':'Pisos e lajes','IfcDoor':'Portas','IfcWindow':'Janelas','IfcCovering':'Forros','IfcRoof':'Cobertura','IfcFurnishingElement':'Móveis','IfcFlowTerminal':'Louças e metais','IfcMember':'Esquadrias','IfcPlate':'Esquadrias','IfcRailing':'Guarda-corpos','IfcStairFlight':'Escada','IfcBuildingElementProxy':'Eletros e plantas'}
parts=[]
rooms=[]
for i,e in enumerate(o):
  v,f=e['v'],e['f']; nm=e['name']; p0,p1=v.min(0),v.max(0)
  if e['cls']=='IfcSpace': continue
  if e['cls']=='IfcSite' and 'Terreno' in nm: continue
  if e['cls']=='IfcSite' and not len(e['mats']): continue
  if 'Árvore_GrowArq' in nm or 'Palmeira' in nm: 
    parts.append(dict(plant='palm' if 'Palm' in nm else 'bush',c=((p0+p1)/2).tolist(),z=float(p0[2]),h=float(p1[2]-p0[2]))); continue
  if 'Agapanto' in nm: parts.append(dict(plant='vase',c=((p0+p1)/2).tolist(),z=float(p0[2]),h=float(p1[2]-p0[2]))); continue
  mk=np.array([smat(e['mn'][m],nm) if m>=0 and len(e['mn']) else 'white' for m in e['m']],dtype=object)
  t=v[f]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); c=t.mean(1)
  up=n[:,2]>.7; dn=n[:,2]<-.7
  if 'Laje Humanizada' in nm:
    mk[:]='porcelain'; mk[dn]='ceil'; mk[~up&~dn]='paint'
    if e['st'].startswith('3'): mk[up]='concrete'
    if e['st'].startswith('1º') and p0[2]<2.6: mk[:]='concrete'; mk[dn]='ceil'
    if p0[2]>2.9 and p1[2]<3.3: # laje do 1o andar: varandas em granito
      pass
  if 'Laje Hum Dep' in nm and p1[2]<0: mk[:]='deck' if p1[0]>5 and p0[1]<3 else 'concrete'
  if 'API - Granito' in nm: mk[:]='deck'
  if 'Água da piscina' in nm: mk[:]='pooltile'
  if e['cls'] in('IfcWallStandardCase','IfcWall') and 'EXTERNO - EXTERNO' in nm:
    x,y,z=c.T
    if e['st'].startswith('3') and p1[2]<7.2: mk[:]='dark'; mk[(n[:,1]>.5)&(y>2.25)&(y<2.35)]='paint'
    if p1[1]<4.2 and p1[0]<2: mk[:]='dark'                        # moldura esquerda
    if p0[0]>11.1 and p1[1]<3.7: mk[:]='dark'                      # moldura direita
    if p1[1]<4 and p1[2]<3.4 and p0[2]>2.6: mk[:]='dark'           # faixa da varanda
    if p1[1]<4.2 and p0[2]>.75 and p1[2]<1.05: mk[:]='dark'        # floreira
    if p1[1]<4.2 and p1[2]<.85 and p0[0]>1.7 and p1[0]<3.5: mk[:]='stone'
    if abs(p0[1]-4.15)<.02 and p1[1]<4.35 : mk[(n[:,1]<-.7)]='slat'
    if abs(p0[1]-3.6)<.02 and p1[1]<3.8 and p0[0]>7.9 : mk[(n[:,1]<-.7)]='slat'
  if 'MUROS' in nm:
    if p0[0]>11.6 and p1[1]<8.5: mk[(n[:,0]<-.7)]='stone' if p1[2]<3.3 else 'paint'
    if p0[2]>2.6: mk[:]='paint'
  if 'PROJE' in nm: mk[:]='granite_b'
  if e['cls']=='IfcDoor' and 'ACM' in nm: mk[:]='dark'
  parts.append(dict(id=i,guid=e['id'],name=nm,cat=CAT.get(e['cls'],'Terreno'),cls=e['cls'],st=e['st'],v=v.astype(np.float32),f=f,mk=mk,mn=list(e['mn'])))
def quadbox(a,b):
  a=np.array(a,float);b=np.array(b,float); v=np.array([[ (a if (k>>j)&1==0 else b)[j] for j in range(3)] for k in range(8)])
  f=[[0,2,3],[0,3,1],[4,5,7],[4,7,6],[0,1,5],[0,5,4],[2,6,7],[2,7,3],[0,4,6],[0,6,2],[1,3,7],[1,7,5]]; return v,np.array(f)
def addbox(name,bs,mat,cat='Fachada',st='1 - Térreo'):
  V=[];F=[];k=0
  for a,b in bs: v,f=quadbox(a,b); V.append(v);F.append(f+k);k+=8
  F=np.concatenate(F); parts.append(dict(id=-1,guid='',name=name,cat=cat,cls='extra',st=st,v=np.concatenate(V).astype(np.float32),f=F,mk=np.array([mat]*len(F),dtype=object),mn=[]))
# ripado de madeira das fachadas
bs=[((x,4.115,0.0),(x+.035,4.15,6.2)) for x in np.arange(1.95,2.52,.055)]+[((x,4.115,0),(x+.035,4.15,1.62)) for x in np.arange(2.56,3.9,.055)]
addbox('Ripado da fachada',bs,'slat')
bs=[]
for x in np.arange(7.99,11.15,.055):
  if x+.035>8.52 and x<10.8: bs+=[((x,3.565,3.16),(x+.035,3.6,4.9)),((x,3.565,5.48),(x+.035,3.6,6.19))]
  else: bs.append(((x,3.565,3.16),(x+.035,3.6,6.19)))
addbox('Ripado da varanda',bs,'slat',st='1º Andar')
def flat(name,pol,z,mat,cat,st,down=False):
  import shapely; from shapely.ops import triangulate
  T=[t for t in triangulate(pol) if pol.contains(t.representative_point())]; v=[];f=[]
  for t in T:
    q=list(t.exterior.coords)[:3]; a=(q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[1][1]-q[0][1])*(q[2][0]-q[0][0])
    if (a<0)!=down: q=q[::-1]
    f.append([len(v)+k for k in range(3)]); v+=[(x,y,z) for x,y in q]
  parts.append(dict(id=-1,guid='',name=name,cat=cat,cls='extra',st=st,v=np.array(v,np.float32),f=np.array(f),mk=np.array([mat]*len(f),dtype=object),mn=[]))
flat('Forro da garagem',Polygon([(4.23,2.3),(4.23,8.15),(11.97,8.15),(11.6,2.3)]),2.70,'ceil','Forros','1 - Térreo',True)
pool=Polygon([(-.83,20.05),(1.17,20.05),(1.17,21.25),(6.17,21.25),(6.17,24.25),(.57,24.25),(.57,23.05),(-.83,23.05)])
parts.append(dict(water=[list(p) for p in pool.exterior.coords[:-1]],z=-.10))
# luminarias: nome, retangulos internos (x0,y0,x1,y1), z do forro, grade
L=[('sala',(1.28,8.3,5.53,13.45),2.7,(2,3)),('gourmet',(.92,13.6,6.8,18.8),2.7,(3,3)),('cozinha',(7.67,13.6,10.67,16.6),2.7,(2,2)),('suite1',(7.33,10.0,10.33,12.8),2.7,(2,2)),('bans1',(7.33,8.3,10.33,9.8),2.7,(3,1)),('lavabo',(5.68,8.3,7.18,10.3),2.7,(1,2)),('lavanderia',(7.67,16.75,12.5,18.8),2.7,(3,1)),('lavanderia2',(10.52,18.8,12.5,20.45),2.7,(1,1)),('banp',(7.67,18.95,10.37,20.45),2.7,(2,1)),
('varandaT',(1,18.95,7.4,20.5),2.7,(4,1)),('varandaT2',(7.7,20.6,12.6,21.2),2.7,(3,1)),
('intima',(1.88,8.3,5.53,13.45),5.85,(2,3)),('escada',(1.53,4.3,3.93,8.15),5.85,(2,2)),('suite2',(4.08,3.95,7.98,8.15),5.85,(2,2)),('closet2',(8.13,4.35,11.1,5.8),5.85,(3,1)),('bans2',(8.13,6.55,11.68,8.15),5.85,(3,1)),('suite3',(5.68,13.3,10.67,16.6),5.85,(3,2)),('closet3',(7.93,10.45,10.33,12.15),5.85,(2,1)),('bans3',(6.68,8.3,10.33,10.3),5.85,(3,1)),('suite4',(.92,14.2,5.53,18.8),5.85,(2,3)),('closet4',(5.68,17.45,9.18,19.75),5.85,(3,2)),('bans4',(9.33,16.75,12.38,20.45),5.85,(2,3)),('garagem',(4.3,2.4,11.6,8.1),2.7,(2,1))]
lamps=[]
for n,(x0,y0,x1,y1),z,(a,b) in L:
  for i in range(a):
    for j in range(b): lamps.append((n,x0+(x1-x0)*(i+.5)/a,y0+(y1-y0)*(j+.5)/b,z))
pickle.dump(dict(M=M,parts=parts,lamps=lamps),open('geo.pkl','wb'))
from collections import Counter
print(len(parts),len(lamps)); c=Counter()
for p in parts:
  if 'mk' in p: 
    for k in p['mk']: c[k]+=1
print(c)
