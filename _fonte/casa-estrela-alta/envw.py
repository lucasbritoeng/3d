import sys; sys.path.insert(0,'/tmp/jf'); from rs import *
# panorama externo sem a casa, visto da altura do 1o andar
sc=reset(); 
for k in('leaf','leaf2','trunk'): material(k)
context(False); slabm=mkmesh("chao",np.array([(-1,-2,-.3),(13,-2,-.3),(13,26,-.3),(-1,26,-.3)],np.float32),np.array([[0,1,2],[0,2,3]]),np.array(["terra"]*2,dtype=object)); world(105,38,.12,3.2); camera((6,12,4.5),pano=True); render('/tmp/jf/envw.exr',4096,2048,14)
