import sys,json,os,cv2,numpy as np; sys.path.insert(0,'/tmp/jf'); from tone import *
O='/home/claude/3d/casa-estrela-alta/pano/'; V=json.load(open('views.json'))
import re
LOOK={m[0]:[float(q) for q in m[1].split(',')] for m in re.findall(r"pt\('(\w+)', '[^']*', [^,]+, [^,]+, \[([^\]]+)\]",open('work/src/data.js').read())}
def persp(img,yaw,pit,fov,w,h):
  f=w/2/np.tan(np.radians(fov/2)); x,y=np.meshgrid(np.arange(w)-w/2+.5,h/2-.5-np.arange(h)); d=np.stack([x,np.full_like(x,f),y],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); c,s=np.cos(pit),np.sin(pit); d=np.stack([d[...,0],d[...,1]*c-d[...,2]*s,d[...,1]*s+d[...,2]*c],-1); c,s=np.cos(yaw),np.sin(yaw); d=np.stack([d[...,0]*c+d[...,1]*s,-d[...,0]*s+d[...,1]*c,d[...,2]],-1); H,W=img.shape[:2]; u=(np.arctan2(d[...,0],d[...,1])/2/np.pi+.5)*W-.5; v=(.5-np.arcsin(np.clip(d[...,2],-1,1))/np.pi)*H-.5; return cv2.remap(img,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
for i in (sys.argv[1].split(',') if len(sys.argv)>1 else V):
  f=f'pano_{i}.exr'
  if not os.path.exists(f): print('falta',i); continue
  ext=i in('frente','piscina','varanda','varandaf','garagem'); e=tone(f,'_p.png',key=.23 if ext else .42,comp=.45 if ext else .30); p=cv2.imread('_p.png'); 
  b=cv2.GaussianBlur(p,(0,0),1.1); p=cv2.addWeighted(p,1.35,b,-.35,0)
  print(i,round(e,2),p.shape); q=p if p.shape[1]==4096 else cv2.resize(p,(4096,2048),interpolation=cv2.INTER_LANCZOS4)
  cv2.imwrite(O+i+'.webp',q,[cv2.IMWRITE_WEBP_QUALITY,82]); cv2.imwrite(O+i+'_s.webp',cv2.resize(p,(1024,512),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,74]); L=LOOK[i]; P=V[i]['p']; d=np.array(L)-P; t=persp(p,np.arctan2(d[0],d[1]),np.arctan2(d[2],np.hypot(d[0],d[1]))*.7,82,464,280); cv2.imwrite(O+i+'_t.webp',cv2.resize(t,(232,140),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,80])
