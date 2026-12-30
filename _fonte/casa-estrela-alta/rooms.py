# ambientes: contorno (IfcSpace), area da prancha, portas e janelas
import pickle,json,numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
o=pickle.load(open('loc.pkl','rb'))
NM={'1':'Sala de estar','2':'Cozinha','3':'Cozinha gourmet','4':'Elevador','5':'Escada','6':'Depósito da piscina','7':'Suíte 1','8':'Banho da suíte 1','9':'Lavabo','10':'Lavanderia','11':'Banho da piscina','12':'Casa de máquinas','13':'Garagem','14':'Suíte 2','15':'Suíte 3','16':'Suíte 4','17':'Banho da suíte 2','18':'Banho da suíte 3','19':'Banho da suíte 4','20':'Closet da suíte 2','21':'Closet da suíte 3','22':'Closet da suíte 4','23':'Sala íntima'}
R=[]
for e in o:
  if e['cls']!='IfcSpace': continue
  v=e['v']; ps=[]
  for t in v[e['f']]:
    q=Polygon(t[:,:2])
    if q.area>1e-6: ps.append(q.buffer(.0005))
  g=unary_union(ps).buffer(-.0005).simplify(.006); g=max(g.geoms,key=lambda a:a.area) if hasattr(g,'geoms') else g; k=e['name'] if e['name'] in NM else e['name'].split()[-1]
  c=g.representative_point() if not g.contains(g.centroid) else g.centroid
  R.append(dict(id=k,n=NM[k],f=1 if v[:,2].min()>2 else 0,a=round(e['ps'].get('Área',g.area),2),p=[[round(x,3),round(y,3)] for x,y in g.exterior.coords[:-1]],c=[round(c.x,2),round(c.y,2)]))
R.sort(key=lambda r:int(r['id']))
for r in R: print(r['id'],r['n'],r['a'],round(Polygon(r['p']).area,2),r['p'])
D=[]
import re
W={'basculante':{'80x190':('J1',.40),'100x50':('J2',1.8),'120x50':('J3',1.8),'150x50':('J4',1.8),'220x50':('J5',1.8)},'2 Folhas':{'160x60':('J6',1.1),'160x130':('J7',1.0)},'4 Folhas':{'500x170':('J8',1.0)},'múltiplas':{'500x190 - 3 Folhas':('J9',.4)}}
P=[('Lisa de Madeira','80x210','P1',80,210),('Lisa de Madeira','70x210','P2',70,210),('lisa especial','','P3',80,210),('pivotante','','P4',120,270),('metalico vazado','','P5',100,210),('retrátil','220x','P6',220,210),('retrátil','250x','P7',250,230),('retrátil','300x','P8',300,230),('retrátil','340x','P9',340,230),('retrátil','650x','P10',650,270),('galvanizado','80x210','P11',80,210),('galvanizado','100x210','P12',100,210),('externo, com','','P13',80,150),('elevador','','P14',90,210)]
for e in o:
  if e['cls'] not in('IfcDoor','IfcWindow'): continue
  a,b=e['v'].min(0),e['v'].max(0); fam,ty=e['name'].split(':')[:2]; f=2 if a[2]>6 else 1 if a[2]>2.9 else 0
  if e['cls']=='IfcWindow':
    for q,d in W.items():
      if q in fam and ty in d:
        w,h=map(int,re.match(r'(\d+)x(\d+)',ty).groups()); D.append(dict(k=d[ty][0],w=w,h=h,s=int(d[ty][1]*100),f=f,a=a.round(2).tolist(),b=b.round(2).tolist()))
  else:
    for q,t,k,w,h in P:
      if q in fam and ty.startswith(t): D.append(dict(k=k,w=w,h=h,s=0,f=f,a=a.round(2).tolist(),b=b.round(2).tolist())); break
    else: print('??',fam,ty)
D.append(dict(k='JN',w=140,h=455,s=165,f=0,a=[2.53,4.15,1.65],b=[3.93,4.3,6.2]))
from collections import Counter; print(sorted(Counter(d['k'] for d in D).items()))
json.dump(dict(rooms=R,doors=D),open('rooms.json','w'),ensure_ascii=False)
