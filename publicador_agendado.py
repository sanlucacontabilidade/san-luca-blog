#!/usr/bin/env python3
"""Publicador local 3/dia. Dry-run por padrão; --execute move até 3 rascunhos aprovados e regenera index/sitemap/interlinks."""
import argparse,json,re,shutil
from pathlib import Path
from datetime import date
ROOT=Path(__file__).parent; QUEUE=ROOT/'rascunhos_aprovados'; BASE='https://blog.sanlucacontabilidade.com'
def published():
 out=[]
 for p in sorted(ROOT.glob('*/index.html')):
  t=p.read_text(errors='ignore'); m=re.search(r'<h1>(.*?)</h1>',t,re.S); c=re.search(r'<div class="kicker">(.*?)</div>',t,re.S)
  out.append({'slug':p.parent.name,'title':re.sub('<.*?>','',m.group(1)) if m else p.parent.name,'cluster':c.group(1) if c else ''})
 return out
def regen():
 posts=published(); cards=''.join(f'<div class="card"><div class="kicker">{p["cluster"]}</div><h2><a href="/{p["slug"]}/">{p["title"]}</a></h2></div>' for p in posts)
 index=(ROOT/'index.html').read_text() if (ROOT/'index.html').exists() else ''
 # rebuild deterministic index preserving identity/footer
 index=f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Blog Técnico San Luca — Reforma Tributária e Gestão Contábil</title><meta name="description" content="Orientações práticas sobre IBS/CBS, NF-e, NFC-e, Simples Nacional e Lucro Presumido."><link rel="canonical" href="{BASE}/"><link rel="stylesheet" href="/style.css"><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',wait_for_update:500}});</script><script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s);j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','GTM-MTWDR5Z5');</script></head><body><header><a href="/"><img class="logo" src="/prumo.png" alt="O Prumo de San Luca"> San Luca Contabilidade</a></header><main><div class="kicker">Conteúdo Técnico</div><h1>Blog Técnico San Luca</h1><p>Reforma Tributária e gestão contábil.</p>{cards}</main><footer>San Luca Contabilidade Ltda · CNPJ 69.507.533/0001-60<br>Responsável técnico: Renato Scariot Junior · CRC/SC 038740/O-9 · CRC Org. SC-013524/O<br>contato@sanlucacontabilidade.com · (49) 98819-7188</footer></body></html>'''
 (ROOT/'index.html').write_text(index)
 urls=[BASE+'/']+[f'{BASE}/{p["slug"]}/' for p in posts]
 (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc></url>' for u in urls)+'</urlset>\n')
 return posts
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--execute',action='store_true'); ap.add_argument('--date',default=str(date.today())); ap.add_argument('--limit',type=int,default=3); a=ap.parse_args()
 manifest=json.loads((QUEUE/'manifest.json').read_text()); queue=[x for x in manifest if x['status']=='rascunho_aprovado'][:min(a.limit,3)]
 print(json.dumps({'data':a.date,'dry_run':not a.execute,'proximos_3':queue},ensure_ascii=False,indent=2))
 if not a.execute: return
 for x in queue:
  src=QUEUE/f"{x['slug']}.html"; dst=ROOT/x['slug']; dst.mkdir(exist_ok=True); shutil.move(src,dst/'index.html'); x['status']='publicado_local'; x['data_publicacao']=a.date
 (QUEUE/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)); print('publicados',len(regen()))
if __name__=='__main__': main()
