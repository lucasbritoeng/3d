import json,glob,multiprocessing,pickle
import ifcopenshell, ifcopenshell.geom, ifcopenshell.util.element as ue, numpy as np
f=ifcopenshell.open(glob.glob('/mnt/user-data/uploads/Projeto_Juiz*.ifc')[0])
s=ifcopenshell.geom.settings(); s.set("use-world-coords",True); s.set("weld-vertices",True)
it=ifcopenshell.geom.iterator(s,f,multiprocessing.cpu_count(),exclude=("IfcOpeningElement","IfcAnnotation"))
out=[]
it.initialize()
while True:
  sh=it.get(); e=f.by_id(sh.id); g=sh.geometry
  v=np.array(g.verts).reshape(-1,3); fa=np.array(g.faces,dtype=np.int32).reshape(-1,3); mi=np.array(g.material_ids)
  st=ue.get_container(e)
  ps=ue.get_psets(e); q={}
  for p in ps.values():
    for k,x in p.items():
      if isinstance(x,(int,float,str)) and k!='id' and len(str(x))<80: q[k]=x
  out.append(dict(id=e.GlobalId,cls=e.is_a(),name=e.Name or '',lname=getattr(e,'LongName','') or '',st=st.Name if st else '',v=v,f=fa,m=mi,mats=[(m.name,tuple(round(c,3) for c in m.diffuse.components) if hasattr(m.diffuse,'components') else (m.diffuse.r(),m.diffuse.g(),m.diffuse.b()),float(m.transparency or 0) if m.transparency==m.transparency else 0) for m in g.materials],ps=q))
  if not it.next(): break
pickle.dump(out,open('raw.pkl','wb')); print(len(out))
