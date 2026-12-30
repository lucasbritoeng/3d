import sys,cv2,numpy as np,os,json; sys.path.insert(0,'/tmp/jf'); from tone import tone
O='/home/claude/3d/casa-estrela-alta/'; q=lambda n:[cv2.IMWRITE_WEBP_QUALITY,n]
def sharp(p): b=cv2.GaussianBlur(p,(0,0),1); return cv2.addWeighted(p,1.3,b,-.3,0)
def grain(p): return np.clip(p+np.random.default_rng(2).normal(0,1.1,p.shape),0,255).astype(np.uint8)
for n in('capa','capa-v'): tone(f'hero_{n}.exr',f'h_{n}.png',key=.15,comp=.3,con=.35)
a=grain(sharp(cv2.imread('h_capa.png'))); cv2.imwrite(O+'img/capa.webp',a,q(84)); cv2.imwrite(O+'thumb.jpg',cv2.resize(a[150:900,480:1440],(640,500),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,86])
v=sharp(cv2.imread('h_capa-v.png')); L=cv2.INTER_CUBIC; v=np.vstack([cv2.resize(v[:320],(1080,450),interpolation=L),v[320:1250],cv2.resize(v[1250:1470],(1080,520),interpolation=L),v[1470:]]); cv2.imwrite(O+'img/capa-v.webp',grain(v),q(84)); print(v.shape)
G=[['img/capa.webp','Fachada ao entardecer']]
for n,t,k in(('hero_fundos','Piscina e área gourmet à noite',.17),('g_sala','Sala de estar',.42),('g_jantar','Jantar e cozinha gourmet',.42),('g_gourmet','Cozinha gourmet e piscina',.42),('g_intima','Sala íntima',.42),('g_suite4','Suíte 4',.42),('g_banho4','Banho da suíte 4',.42)):
  if os.path.exists(n+'.exr') and os.path.getsize(n+'.exr')>1.5e6: tone(n+'.exr','_g.png',key=k,comp=.28); cv2.imwrite(O+f'img/{n}.webp',grain(sharp(cv2.imread('_g.png'))),q(84)); G.append([f'img/{n}.webp',t])
json.dump(G,open('work/gal.json','w'),ensure_ascii=False); print(len(G))
