import numpy as np, cv2
from scipy.spatial import cKDTree
N=1024; rng=np.random.default_rng(7)
fy=np.fft.fftfreq(N)[:,None]*N; fx=np.fft.fftfreq(N)[None]*N
def noise(beta=1.6,lo=1,hi=400,ax=1,ay=1,seed=None):
    r=np.random.default_rng(seed if seed is not None else rng.integers(1e9))
    f=np.sqrt((fx*ax)**2+(fy*ay)**2); a=np.where((f>=lo)&(f<=hi),np.maximum(f,1e-6)**-beta,0)
    n=np.fft.ifft2(a*np.exp(2j*np.pi*r.random((N,N)))).real; n-=n.mean(); return n/n.std()
def save(n,rgb): cv2.imwrite(f'tex/{n}.png',(np.clip(rgb[...,::-1],0,1)*255+.5).astype(np.uint8))
def col(c,h): return np.array(c)[None,None]*(1+h[...,None])
yy,xx=np.mgrid[0:N,0:N]/N
def grid(nx,ny,w,off=False):
    v=yy*ny; u=xx*nx+(np.floor(v)%2*.5 if off else 0); du=np.minimum(u%1,1-u%1)/nx; dv=np.minimum(v%1,1-v%1)/ny
    m=np.minimum(du,dv)<w; return m,(np.floor(u)%nx).astype(int),(np.floor(v)%ny).astype(int)
def tilevar(i,j,n,s,seed): return (np.random.default_rng(seed).normal(0,s,(n,n)))[j,i]
# porcelanato 2.4 m, placas 1.2
m,i,j=grid(2,2,.0008); v=np.abs(noise(1.9,2,200,seed=1)); vein=np.exp(-(v*9)**2)*np.clip(noise(1.5,1,8,seed=2)*.5+.4,0,1)
c=col((.80,.775,.74),noise(1.8,2,200,seed=3)*.012+tilevar(i,j,2,.008,1)); c-=vein[...,None]*np.array([.07,.075,.085]); c[m]=(.62,.60,.57); save('porcelain',c)
# piso banheiro 1.2 m, placas 60
m,i,j=grid(2,2,.0012); c=col((.77,.765,.75),noise(1.5,3,300,seed=4)*.018+tilevar(i,j,2,.01,2)); c[m]=(.58,.57,.56); save('bath',c)
# box: 1.2m pastilha 10x10
m,i,j=grid(12,12,.0018); c=col((.62,.64,.64),noise(1.4,3,300,seed=5)*.02+tilevar(i,j,12,.035,3)); c[m]=(.80,.80,.79); save('boxtile',c)
# madeira clara, 1.2 m veio em v
g=noise(1.2,2,500,ax=.9,ay=14,seed=6); g2=noise(1.8,1,40,ax=1,ay=9,seed=7); r=np.sin((xx*14+g2*.55)*2*np.pi)
def wood(b,k): 
    h=g*.055*k+r*.045*k+g2*.05*k; return col(b,h)*np.array([1,1-0,1])-np.clip(-r,0,1)[...,None]*np.array([.01,.018,.022])*k
save('wood',wood((.66,.50,.36),1)); save('wood_dark',wood((.36,.235,.155),1.2)); save('wood_cab',wood((.52,.42,.33),.9))
# granito branco siena .8 m
sp=noise(.2,60,500,seed=8); s2=noise(.6,20,300,seed=9); c=col((.83,.81,.775),noise(1.4,2,60,seed=10)*.02); c[sp>1.7]*=.62; c[s2>1.75]=(.60,.55,.50); c[s2<-2.1]=(.45,.36,.33); c=cv2.GaussianBlur(c,(0,0),.7); save('granite',c)
# deck: granito flameado 1.2 m placas 60
m,i,j=grid(2,2,.0016); c=col((.60,.575,.54),noise(.3,40,500,seed=11)*.05+noise(1.5,2,40,seed=12)*.03+tilevar(i,j,2,.02,4)); c[m]=(.42,.40,.38); save('deck',c)
# concreto 3 m
c=col((.60,.59,.57),noise(1.7,1,400,seed=13)*.045+noise(.3,100,500,seed=14)*.015); save('concrete',c)
# calcada 2 m placas 1 m
m,i,j=grid(2,2,.0025); c=col((.60,.59,.565),noise(1.3,2,400,seed=15)*.045+tilevar(i,j,2,.02,5)); c[m]*=.6; save('sidewalk',c)
# asfalto 3 m
c=col((.17,.17,.175),noise(.25,100,512,seed=16)*.16+noise(1.6,1,20,seed=17)*.08); save('asphalt',c)
# grama 2 m
c=col((.20,.30,.085),noise(.5,20,512,seed=18)*.17+noise(1.6,1,20,seed=19)*.10); c[...,0]*=1+.12*noise(1.4,2,60,seed=20); save('grass',c)
# reboco pintura 2 m (quase liso)
c=col((1,1,1),noise(1.2,4,400,seed=21)*.006)*.985; save('plaster',c)
# azulejo piscina 1.2 m, 10x10
m,i,j=grid(12,12,.0016); c=col((.20,.47,.60),noise(1.2,3,200,seed=22)*.03+tilevar(i,j,12,.10,6)); c[m]=(.72,.80,.82); save('pooltile',c)
# tecido .5m
w=(np.sin(xx*2*np.pi*128)*np.sin(yy*2*np.pi*128)); c=col((1,1,1),w*.05+noise(.6,20,400,seed=23)*.05)*.93; save('fabric',c)
# tapete 1 m
c=col((1,1,1),noise(.3,60,500,seed=24)*.10+noise(1.4,2,30,seed=25)*.04)*.9; save('rug',c)
# pedra irregular 2.4 m
def vor(P):
    n=len(P); Q=np.concatenate([P+[a,b] for a in(-1,0,1) for b in(-1,0,1)]); d,ix=cKDTree(Q).query(np.stack([xx.ravel(),yy.ravel()],1),k=2); return (d[:,1]-d[:,0]).reshape(N,N),(ix[:,0]%n).reshape(N,N)
P=rng.random((900,2)); 
for _ in range(6):
    e,ix=vor(P); cx=np.bincount(ix.ravel(),np.cos(2*np.pi*xx).ravel(),900); sx=np.bincount(ix.ravel(),np.sin(2*np.pi*xx).ravel(),900); cy=np.bincount(ix.ravel(),np.cos(2*np.pi*yy).ravel(),900); sy=np.bincount(ix.ravel(),np.sin(2*np.pi*yy).ravel(),900); P=np.stack([np.arctan2(sx,cx),np.arctan2(sy,cy)],1)/2/np.pi%1
P=P[:130]
for _ in range(3):
    e,ix=vor(P); k=len(P); cx=np.bincount(ix.ravel(),np.cos(2*np.pi*xx).ravel(),k); sx=np.bincount(ix.ravel(),np.sin(2*np.pi*xx).ravel(),k); cy=np.bincount(ix.ravel(),np.cos(2*np.pi*yy).ravel(),k); sy=np.bincount(ix.ravel(),np.sin(2*np.pi*yy).ravel(),k); P=np.stack([np.arctan2(sx,cx),np.arctan2(sy,cy)],1)/2/np.pi%1
e,ix=vor(P); t=np.random.default_rng(3); base=np.array([.70,.60,.46])[None]*(1+t.normal(0,.09,(len(P),1)))*(1+t.normal(0,.012,(len(P),3))); c=base[ix]*(1+noise(1.1,4,400,seed=26)[...,None]*.07); mor=np.clip(1-e/.010,0,1)[...,None]; c=c*(1-mor)+np.array([.50,.45,.38])*mor; save('stone',c)
cv2.imwrite('tex/stone_h.png',(np.clip(np.minimum(e/.03,1)*.8+.1+noise(1.2,4,300,seed=27)*.03,0,1)*255).astype(np.uint8))
# sextavado 1 m x .866*? hex periodico
nx,ny=4,4; pts=np.array([[(a+.5*(b%2))/nx,(b)/ny] for a in range(nx) for b in range(ny)]); e,ix=vor(pts); c=col((.62,.61,.59),noise(1.0,4,400,seed=28)*.05+np.random.default_rng(9).normal(0,.035,16)[ix]); c[e<.012]=(.36,.35,.32); save('hex',c)
import glob; T=[cv2.resize(cv2.imread(f),(256,256)) for f in sorted(glob.glob('tex/*.png'))]; 
while len(T)%7: T.append(np.zeros((256,256,3),np.uint8))
cv2.imwrite('texsheet.png',np.vstack([np.hstack(T[k:k+7]) for k in range(0,len(T),7)])); print(sorted(glob.glob('tex/*.png')))
