import glob,ifcopenshell,pickle,numpy as np
f=ifcopenshell.open(glob.glob('/mnt/user-data/uploads/Projeto_Juiz*.ifc')[0])
nm={}
for s in f.by_type('IfcSurfaceStyle'):
  for r in s.Styles: nm[r.id()]=s.Name
pickle.dump(nm,open('stylenames.pkl','wb')); print({k:v for k,v in nm.items()})
o=pickle.load(open('raw.pkl','rb'))
# angulo dominante pelas paredes
w=[e for e in o if 'Wall' in e['cls'] and 'EXTERNO - EXTERNO' in e['name']]
from collections import Counter
c=Counter()
for e in w:
  p=e['v'][e['f']]; n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); a=np.linalg.norm(n,axis=1)
  h=np.abs(n[:,2])<1e-6*a+1e-9
  for ni,ai in zip(n[h],a[h]): c[round(np.degrees(np.arctan2(ni[1],ni[0]))%90,2)]+=ai/2
print(c.most_common(6))
for e in o:
  if e['cls'] in('IfcSite',) or 'MUROS' in e['name'] or 'agua' in e['name'].lower() or 'PROJ' in e['name'] or 'Calçada' in e['name']or 'GRAMA' in e['name'] or 'Grama' in e['name'] or 'Granito' in e['name'] or 'GRANITO' in e['name'] or 'Led' in e['name'] or 'Laje' in e['name']: print(e['name'],e['st'],e['v'].min(0).round(2),e['v'].max(0).round(2),{k:v for k,v in e['ps'].items() if k in('Área','Volume','Comprimento','Altura desconectada','Perímetro','Area','Length','Perimeter','NetArea','GrossArea','NetVolume')})
print(o[0]['ps'])
