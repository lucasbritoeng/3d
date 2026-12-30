import pickle,numpy as np,cv2,json
C=pickle.load(open('charts.pkl','rb')); X0,Y0,S=-2.,-5.,.1; W,H=160,305
def grid(z0,z1,floor):
  K=8; im=np.zeros((H*K//2,W*K//2),np.uint8); k=K/2/S
  for p in C:
    if p['cat'] in('Portas',) or 'Grama' in p['name'] or 'Ripado' in p['name']: continue
    v=p['v']; 
    if v[:,2].max()<z0 or v[:,2].min()>z1: continue
    t=v[p['f']]; 
    for a in t:
      if a[:,2].max()<z0 or a[:,2].min()>z1: continue
      # recorta pela faixa
      P=[a[i] for i in range(3)]
      for sgn,z in((1,z0),(-1,z1)):
        Q=[]
        for i in range(len(P)):
          c,d=P[i],P[(i+1)%len(P)]; ci=sgn*(c[2]-z)>=0; di=sgn*(d[2]-z)>=0
          if ci: Q.append(c)
          if ci!=di: Q.append(c+(d-c)*((z-c[2])/(d[2]-c[2])))
        P=Q
        if not P: break
      if not P: continue
      q=np.round((np.array(P)[:,:2]-[X0,Y0])*k).astype(np.int32); cv2.polylines(im,[q],True,255,1); cv2.fillPoly(im,[q],255)
  r=int(.21*k); im=cv2.dilate(im,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))); g=cv2.resize(im,(W,H),interpolation=cv2.INTER_NEAREST)>0
  return g
def poly(P):
  m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round((np.array(P)-[X0,Y0])/S-.5).astype(np.int32)],1); return m>0
g0=grid(.25,1.65,0); lot=poly([(-.25,3),(-.1,-4.8),(12,-4.8),(11.9,3),(13.1,24.9),(-1.5,24.9)]); pool=poly([(-.95,19.95),(1.3,19.95),(1.3,21.1),(6.3,21.1),(6.3,24.4),(.45,24.4),(.45,23.2),(-.95,23.2)]); st=poly([(1.45,4.2),(4.0,4.2),(4.0,8.2),(1.45,8.2)])
el=poly([(5.6,10.4),(7.3,10.4),(7.3,12.0),(5.6,12.0)])
w0=lot&~g0&~pool&~st&~el
g1=grid(3.15+.25,3.15+1.65,1); s1=poly([(.8,13.45),(.8,20.5),(4.98,20.5),(4.98,21.2),(12.7,21.2),(12.5,16.6),(10.8,16.6),(10.8,13.45),(10.45,13.45),(10.45,8.3),(11.8,8.2),(11.6,2.4),(3.9,2.4),(3.9,8.2),(1.8,8.2),(1.8,13.45)])
w1=s1&~g1&~el&~st
def comp(w,seed):
  n,l=cv2.connectedComponents(w.astype(np.uint8),connectivity=4); i=l[int((seed[1]-Y0)/S),int((seed[0]-X0)/S)]; assert i>0,seed; return l==i
w0=comp(w0,(4.6,12.85)); w1=comp(w1,(3.7,9.35))
V=json.load(open('views.json'))
for k,v in V.items():
  x,y,z=v['p']; w=w1 if z>3 else w0; j,i=int((y-Y0)/S),int((x-X0)/S)
  if not w[j,i]:
    q=np.argwhere(w); d=np.hypot(q[:,0]-j,q[:,1]-i); print('fora',k,round(d.min()*S,2),q[d.argmin()][::-1]*S+[X0,Y0])
import base64
json.dump(dict(x=X0,y=Y0,s=S,w=W,h=H,g=[base64.b64encode(np.packbits(w.ravel()).tobytes()).decode() for w in(w0,w1)]),open('nav.json','w'))
cv2.imwrite('nav.png',np.hstack([cv2.resize((w[::-1]*255).astype(np.uint8),None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST) for w in(w0,w1)]))
