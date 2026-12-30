import sys,os,json,cv2,numpy as np,shutil,time,glob,subprocess
sys.path.insert(0,'/tmp/jf'); from tone import rd
OUT='/home/claude/3d/casa-estrela-alta'
for d in('m','img','pano'): os.makedirs(f'{OUT}/{d}',exist_ok=True)
x=rd('envw.exr'); x=cv2.resize(x,(4096,2048),interpolation=cv2.INTER_AREA if x.shape[1]>4096 else cv2.INTER_CUBIC); y=np.clip(x/1.55,0,1); s=np.where(y<=.0031308,y*12.92,1.055*np.maximum(y,1e-9)**(1/2.4)-.055); s=s*255+np.random.default_rng(0).random(s.shape)*.9; cv2.imwrite(f'{OUT}/m/env.webp',np.clip(s[...,::-1],0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])
shutil.copy('work/node_modules/@fontsource-variable/archivo/files/archivo-latin-wdth-normal.woff2',f'{OUT}/m/archivo.woff2')
