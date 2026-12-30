import pickle,numpy as np
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union
o=pickle.load(open('loc0.pkl','rb'))
O=np.array([11.97,45.126,0.40])
for e in o: e['v']=e['v']-O
pickle.dump(o,open('loc.pkl','wb'))
def proj(e,zlo=None):
  v=e['v'];ps=[]
  for t in v[e['f']]:
    p=Polygon(t[:,:2]); 
    if p.area>1e-6: ps.append(p.buffer(0))
  return unary_union(ps) if ps else Polygon()
def show(n,g):
  g=g.buffer(.001).buffer(-.001).simplify(.004)
  gs=g.geoms if hasattr(g,'geoms') else [g]
  print('##',n,round(g.area,3))
  for q in gs:
    if q.area>.05: print('   ',round(q.area,3),[(round(x,2),round(y,2)) for x,y in q.exterior.coords[:-1]],'furos',[[(round(x,2),round(y,2)) for x,y in r.coords[:-1]] for r in q.interiors])
S={}
for e in o:
  if e['name'].startswith('Piso:') and any(k in e['name'] for k in('Laje','GRANITO','Granito','Grama H','GRAMA','Água')):
    g=proj(e); S[e['name']]=g; show(e['name']+' z %.2f..%.2f'%(e['v'][:,2].min(),e['v'][:,2].max()),g)
w1=unary_union([proj(e) for e in o if 'Wall' in e['cls'] and 'EXTERNO - EXTERNO' in e['name'] and e['st']=='1 - Térreo'])
w2=unary_union([proj(e) for e in o if 'Wall' in e['cls'] and 'EXTERNO - EXTERNO' in e['name'] and e['st']=='1º Andar'])
w3=unary_union([proj(e) for e in o if 'Wall' in e['cls'] and 'EXTERNO - EXTERNO' in e['name'] and e['st']=='3 - Respaldo'])
def fill(g):
  gs=g.geoms if hasattr(g,'geoms') else [g]; return unary_union([Polygon(q.exterior) for q in gs])
show('paredes terreo fill',fill(w1)); show('paredes 1and fill',fill(w2)); show('respaldo fill',fill(w3))
sp=[(e['name'],e['lname'],e['v'].min(0).round(2).tolist(),e['v'].max(0).round(2).tolist()) for e in o if e['cls']=='IfcSpace']
for s in sp: print(s)
