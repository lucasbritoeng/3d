cd /tmp/jf/work && npx esbuild src/main.js --bundle --minify --format=iife --target=es2021 --outfile=/home/claude/3d/casa-estrela-alta/app.js 2>&1 | grep -iE "error|warn"; python3 - <<'P'
import json,os,hashlib
O='/home/claude/3d/casa-estrela-alta/'; h=open('index.src.html',encoding='utf8').read(); G=json.load(open('gal.json')) if os.path.exists('gal.json') else []; E=open('exp.json').read() if os.path.exists('exp.json') else '[1.5,1.9,1.7]'
v=hashlib.md5(open(O+'app.js','rb').read()).hexdigest()[:8]; open(O+'index.html','w',encoding='utf8').write(h.replace('__GAL__',json.dumps(G,ensure_ascii=False)).replace('__EXP__',E).replace('__V__',v))
P
