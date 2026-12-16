"""Validate the static build offline, including project subpath hosting."""
from html.parser import HTMLParser
from pathlib import Path
import json,os,re
from urllib.parse import urljoin,urlparse
from xml.etree import ElementTree
class Scan(HTMLParser):
 def __init__(self):
  super().__init__();self.tags=[]
 def handle_starttag(self,t,attrs):self.tags.append((t,dict(attrs)))
 def select(self,name,**attrs):return [v for t,v in self.tags if t==name and all(v.get(a)==b for a,b in attrs.items())]
base=os.getenv('SITE_URL','').rstrip('/')
root=(base or 'https://example.org/test-project')+'/'
paths=['','guide/','places/','en/','en/guide/','en/places/']
titles=set()
for i,path in enumerate(paths):
 here=root+path
 s=Path('site',path,'index.html').read_text()
 scan=Scan();scan.feed(s)
 assert len(scan.select('h1'))==1
 assert scan.select('html')[0]['lang']==('en' if i>=3 else 'zh-CN')
 assert any(a.get('name')=='description' and a.get('content') for a in scan.select('meta'))
 titles.add(re.search(r'<title>(.*?)</title>',s)[1])
 variants={a['hreflang']:urljoin(here,a['href']) for a in scan.select('link',rel='alternate')}
 assert variants=={'zh-CN':root+paths[i%3],'en':root+paths[i%3+3],'x-default':root+paths[i%3]},variants
 if base:assert scan.select('link',rel='canonical')[0]['href']==here
 n=83 if i%3==2 else 12
 assert len(scan.select('article'))==n
 schema=json.loads(re.search('<script type="application/ld\\+json">(.*?)</script>',s)[1])
 assert len(schema['mainEntity']['itemListElement'])==n
 assert '@@' not in s and '127.0.0.1' not in s and '/Users/' not in s
 for t,v in scan.tags:
  u=v.get('href') or v.get('src') or ''
  if not u or u.startswith(('https:','http:','#')):continue
  target=urljoin(here,u).split('?')[0].split('#')[0]
  assert target.startswith(root),target
  rel=target[len(root):]
  assert Path('site',rel,'index.html' if target.endswith('/') else '').is_file(),target
assert len(titles)==6
if base:
 assert root+'sitemap.xml' in Path('site/robots.txt').read_text()
 assert {e.text for e in ElementTree.parse('site/sitemap.xml').iter() if e.tag.endswith('}loc')}=={root+p for p in paths}
print('OK: six localized pages, alternate links, structured lists, local assets and navigation'+(', canonical URLs and sitemap' if base else ''))
worker=Path('site/sw.js').read_text()
cached=json.loads(re.search(r'const urls=new Set\((\[.*?\])\.map',worker)[1])
assert set(paths)<=set(cached)
for item in cached:
 assert urljoin(root,item).startswith(root)
 assert Path('site',item,'' if item.startswith('assets/') else 'index.html').is_file(),item
for path in paths:
 page=Path('site',path,'index.html').read_text()
 assert 'id="network"' in page and 'offline-worker' in page
print('OK: network controls and',len(cached),'offline resources')
