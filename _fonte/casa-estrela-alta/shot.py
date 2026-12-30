import sys,asyncio,json
from playwright.async_api import async_playwright
# uso: shot.py saida larg alt hash [js] [espera]
async def main():
  jobs=json.loads(sys.argv[1])
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
    for j in jobs:
      c=await b.new_context(viewport=dict(width=j.get('w',390),height=j.get('h',844)),device_scale_factor=j.get('d',1),has_touch=j.get('t',True),is_mobile=j.get('t',True)); pg=await c.new_page(); pg.on('console',lambda m: print('LOG',m.type,m.text[:300]) if m.type in('error','warning') and 'GPU stall' not in m.text else None); pg.on('pageerror',lambda e: print('ERR',str(e)[:500]))
      await pg.goto('http://localhost:8123/casa-estrela-alta/#'+j['u']); 
      try:
        if j['u'].split('/')[0] in('passeio','3d','medidas'): await pg.wait_for_function('window.__t&&__t.S.ready',timeout=120000)
      except Exception as e: print('timeout',j['u'])
      await pg.add_style_tag(content='nav,#tools{opacity:.996}'); await pg.wait_for_timeout(j.get('ms',2500))
      for k,s in enumerate(j.get('s',[None])):
        if s and s.get('js'): 
          r=await pg.evaluate(s['js']); 
          if r is not None: print('->',json.dumps(r,ensure_ascii=False)[:1500])
        if s and s.get('ms'): await pg.wait_for_timeout(s['ms'])
        if not s or s.get('o') : await pg.screenshot(path='/tmp/jf/s_'+(s['o'] if s else j['o'])+'.png')
      await c.close()
    await b.close()
asyncio.run(main())
