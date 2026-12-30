import pickle,numpy as np
o=pickle.load(open('raw.pkl','rb')); nm=pickle.load(open('stylenames.pkl','rb'))
a=np.radians(27); R=np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]])
for e in o:
  e['v']=e['v']@R.T
  e['mn']=[nm.get(int(m[0].split('-')[-1]),m[0]) if '-' in m[0] else m[0] for m in e['mats']]
mur=[e for e in o if 'MUROS' in e['name']]
gr=[e for e in o if 'Asfalto' in e['name'] or 'Calçada Ext' in e['name'] or 'Grama Hum' in e['name']]
for e in mur+gr:
  v=e['v']; z0=v[:,2].min(); b=np.unique(v[np.abs(v[:,2]-z0)<.02][:,:2].round(3),axis=0); print(e['name'],z0.round(2),v[:,2].max().round(2)); print(b.tolist())
pickle.dump(o,open('loc0.pkl','wb'))
