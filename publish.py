from pathlib import Path
import hashlib
import json, os, re, shutil, posixpath, zipfile
from html import escape as esc
from urllib.parse import quote, urlsplit
from food_locale import translate,localize
def read(p):return Path(p).read_text()
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def write(path,content):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(content)
base=os.environ.get('SITE_URL','').rstrip('/')
if base:
 u=urlsplit(base)
 if u.scheme!='https' or not u.netloc or u.query or u.fragment or re.search(r'[<>"\s]',base):raise ValueError('Set SITE_URL to the HTTPS site root with its optional project path')
out=Path('site')
out.mkdir(exist_ok=True)
art=out/'assets'
art.mkdir(exist_ok=True)
for i in range(6):shutil.copyfile(f'art/{i}.jpg',art/f'{i}.jpg')
for name in ['leaflet.css','leaflet.js','currency.js','guide.css','LICENSE-Leaflet.txt','network.js','basemap.json']:
 shutil.copyfile(name,art/name)
write(out/'.nojekyll','')
maplib='const streetData='+read('basemap.json')+';\n'+read('basemap.js')
write(art/'streets.js',maplib)
app=read('app.html')
css=app.split('<style>')[1].split('</style>')[0]
shell=app.split('</style>')[1].split('<script src="leaflet.js">')[0]
code=app.split('<script src="data.js"></script><script>')[1].split('</script>')[0]
write(art/'map.css',css)
paths=['','guide/','places/','en/','en/guide/','en/places/']
names=['上海环球食单｜上海各国料理与家庭探店地图','世纪大道出发的十二餐｜上海家庭美食路线','上海餐厅目录｜83 家各国料理、地方菜与咖啡店','Shanghai Eats | International Restaurants & Family Food Map','12 Family Meals in Shanghai from Century Avenue','Shanghai Restaurant Directory | 83 Restaurants, Cafés & Bakeries']
descriptions=['从上海世纪大道出发，按菜系和三人预算筛选餐厅，查看点菜建议、门店图片、驾车和地铁路线，支持人民币和美元换算。','为三人家庭精选十二顿上海美食，包含尼泊尔、巴基斯坦、巴尔干和希腊风味，每餐附地铁方案、打车参考、预算和备选店。','按地址查上海各国料理、中国地方菜和甜品咖啡。83 条记录含两家闭店存档，附点菜建议、价格来源和地图链接。','Find international food in Shanghai by cuisine and budget for three. Compare driving and metro routes from Century Avenue and view prices in CNY or USD.','Plan 12 family meals in Shanghai with suggested dishes, costs for three, nearby stops and taxi or metro directions from Century Avenue.','Browse 83 Shanghai food listings including two archived closures. Find menus to try, Chinese addresses, price sources and links to the interactive map.']
portable=['上海环球食单.html','三个人的十二餐.html','上海餐厅目录.html']
def path(ix,iy):
 return posixpath.relpath(paths[iy] or '.',paths[ix] or '.')+'/'
def root(ix):return '../'*paths[ix].count('/')
def meta(ix,items,portable_mode=False):
 lang='en' if ix>=3 else 'zh-CN'
 title=names[ix];desc=descriptions[ix];alt=ix%3
 head=f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="theme-color" content="#143f36"><meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:locale" content="{"en_US" if lang=="en" else "zh_CN"}">'
 if portable_mode:return head
 here=base+'/'+paths[ix] if base else './'
 if base:head+=f'<link rel="canonical" href="{here}"><meta property="og:url" content="{here}"><meta property="og:image" content="{base}/assets/0.jpg"><meta property="og:image:alt" content="{"Illustrated dishes" if lang=="en" else "各国料理插画"}">'
 for key,i in [('zh-CN',alt),('en',alt+3),('x-default',alt)]:
  href=base+'/'+paths[i] if base else path(ix,i)
  head+=f'<link rel="alternate" hreflang="{key}" href="{href}">'
 schema={'@context':'https://schema.org','@type':'CollectionPage','name':title,'description':desc,'inLanguage':lang}
 if base:schema['url']=here
 if items:
  schema['mainEntity']={'@type':'ItemList','numberOfItems':len(items),'itemListElement':[{'@type':'ListItem','position':j,'name':a['n'],**({'url':here+'#r'+str(a['id'])} if base else {})} for j,a in enumerate(items,1)]}
 return head+'<script type="application/ld+json">'+js(schema)+'</script>'
def route(r,m):
 return 'https://api.map.baidu.com/direction?origin='+quote('上海世纪大道地铁站')+'&destination='+quote('上海市'+r['dest'])+'&region=上海&mode='+m+'&output=html&src=webapp.shanghaitable.food'
def money(v):return f'<span data-cny="{v}">¥{v}</span>'
def link(u,t):return f'<a href="{esc(u)}" target="_blank" rel="noopener">{esc(t)}</a>'
def gallery(r,en):
 h='<div class="gallery">'
 for j,slot in enumerate([80+r['room'],r['food']]):
  info=r['photos'][j]
  x={12:6,13:50,15:94,60:6,62:75}.get(slot,slot%4*100/3)
  alt=esc(r['n']+' '+(['Venue','Food'][j] if en else ['环境','菜品'][j]))
  tag='a' if info else 'div'
  h+=f'<{tag} class="tile" style="background-image:var(--sheet{slot//16});background-position:{x}% {slot%16//4*100/3}%"'
  if info:h+=f' href="{esc(info[1])}" target="_blank" rel="noopener"><img alt="{alt}" loading="lazy" referrerpolicy="no-referrer" onload="this.style.opacity=1;this.nextElementSibling.innerText=&quot;{"Photo" if en else "实拍"} ↗&quot;" data-original="{esc(info[0])}">'
  else:h+=' role="img" aria-label="'+alt+'">'
  h+='<span>'+('AI illustration' if en else 'AI 示意')+f'</span></{tag}>'
 return h+'</div>'
def page(ix,portable_mode,rows,plans):
 en=ix>=3;kind=ix%3;lang='en' if en else 'zh-CN'
 def t(z,e):return e if en else z
 data,trips=translate(rows,plans,en)
 def href(j):
  if portable_mode:return portable[j]+('?lang=en' if en else '?lang=zh')
  return path(ix,j+3*int(en))
 def nav(j,text,query=''):
  return '<a data-pref href="'+href(j)+(('&amp;' if portable_mode else '?')+query if query else '')+'">'+esc(text)+'</a>'
 other=('?lang=zh' if en else '?lang=en') if portable_mode else path(ix,(ix+3)%6)
 controls=f'<a id="language" data-pref href="{other}" lang="{t("en","zh-CN")}">{t("English","中文")}</a><select id="currency" aria-label="{t("货币","Currency")}"><option value="CNY">¥ CNY</option><option value="USD">$ USD</option></select>'
 rate='<a id="fx" href="https://frankfurter.dev/" target="_blank" rel="noopener" hidden></a>'
 links=[t('美食地图','Map'),t('十二餐','12 trips'),t('餐厅目录','Directory')]
 shortcuts=''.join(nav(j,z) for j,z in enumerate(links) if j!=kind)
 items=data if kind==2 else [data[p['id']-1] for p in trips]
 if not portable_mode:
  for trip in trips:
   trip['m']=trip['m'].replace('11岁','小朋友').replace('an 11-year-old pays','children pay')
 net='<select id="network" aria-label="'+t('网络模式','Network mode')+'">'+''.join('<option value="'+k+'">'+t(z,e)+'</option>' for k,z,e in [('auto','自动','Auto'),('cn','大陆','Mainland'),('global','海外','Global'),('lite','省流','Lite')])+'</select><span id="offlineReady"></span>'
 if not kind:
  h,script=localize(shell,code) if en else (shell,code)
  h=h.replace('@@CONTROLS@@',controls).replace('@@LINKS@@',net+shortcuts+rate)
  h=h.replace('<main></main>','<main>'+''.join(f'<article><h2>{esc(r["n"])}</h2><p>{esc(r["c"])} · {esc(r["a"])}</p><p>{esc(r["d"])}</p></article>' for r in items)+'</main>')
  note=t('自动模式先用内置简图，联网后尝试街道图。大陆模式使用本地简图、缓存汇率和部分国内图源。海外模式优先显示 Google 路线。省流模式只加载本站内容，点外部链接仍需联网。','Auto shows the built-in map first, then tries online streets. Mainland uses local streets, saved rates and selected domestic photos. Global puts Google routes first. Lite loads only local content. External links need internet.')
  h=h.replace('</h2>', '</h2>',1).replace('<p>'+t('浅色圆圈','Start with'),'<p>'+note+'</p><p>'+t('浅色圆圈','Start with'))
  script='const rows='+js(data)+',plans='+js(trips)+';\n'+script
 else:
  h='<div class="tools">'+controls+net+shortcuts+rate+'</div><h1>'+esc(names[ix].split('｜')[0].split(' | ')[0])+'</h1>'
  h+='<p>'+esc(descriptions[ix])+'</p>'
  if kind==1:
   h+='<p>'+t('想先试三家，可以选尼泊尔厨房、巴尔干烤肉和巴基斯坦自助。三人三餐合计约 ','Try Nepali Kitchen, Yugo Grill and HAMEEM first. Three meals for three cost about ')+money(sum(int(data[i-1]['f']) for i in (1,3,36)))+t('。全部十二餐合计约 ','. All 12 meals cost about ')+money(sum(int(a['f']) for a in items))+t('。不含交通和备选。','. Transport and alternatives are extra.')+'</p>'
   h+='<nav>'+''.join(f'<a href="#r{r["id"]}">{j} {esc(r["c"])}</a>' for j,r in enumerate(items,1))+'</nav>'
   h+='<p>'+t('驾车另计候车和步行。图片含同品牌实拍和 AI 示意。','Allow time for taxi pickup and walking. Images include AI illustrations and photos that may show other branches.')+'</p>'
  h+='<p>'+t('菜单供参考，三人按三份人均计算。原帖地址和价格可能变化，出发前请核实。','Dishes are suggestions. Three-person estimates use three full prices. Confirm addresses, opening hours and prices before leaving.')+'</p>'
  for j,r in enumerate(items):
   i=r['id'];closed=r['typ']=='历史'
   h+=f'<article id="r{i}"><small>'+str(j+1).zfill(2)+'　'+esc(trips[j]['h'] if kind==1 else r['c'])+'</small><h2>'+esc(r['n'])+'</h2><div class="address">'+esc(r['a'])+'</div>'
   if en:h+='<div class="address" lang="zh-CN">'+esc(r['orig']+' · '+r['addr'])+'</div>'
   if closed:h+='<b>'+t('已报道闭店 · 仅存档','Reported closed · archive only')+'</b>'
   elif r['v']:h+='<p>'+t('人均 ','Per person ')+money(r['v'])+t(' · 三人 ',' · Three ')+money(r['f'])+' · '+link(r['u'],r['label'])+'</p>'
   else:h+='<p>'+t('价格待核','Price unavailable')+'</p>'
   if kind==1:
    p=trips[j];b=data[p['b']-1]
    h+=gallery(r,en)+'<p>'+esc(r['advice'])+'</p>'
    for label,key in [(t('地铁','Metro'),'t'),(t('点菜','Order'),'m'),(t('顺路','Nearby'),'w')]:h+='<p><b>'+label+'</b>　'+esc(p[key])+'</p>'
    h+='<p>'+t('备选　','Alternative　')+nav(0,b['n'],'place='+str(b['id']))+' · '+esc(b['a'])+'</p>'
   else:h+='<p data-price-text="'+esc(r['d'])+'">'+esc(r['d'])+'</p>'
   if not closed:
    google='https://www.google.com/maps/dir/?api=1&origin='+quote('Century Avenue Station, Shanghai')+'&destination='+quote('上海市'+r['dest'])+'&travelmode='
    h+='<p class="navlinks"><span class="domestic">'+link(route(r,'driving'),t('百度驾车','Baidu car'))+' · '+link(route(r,'transit'),t('公交','Transit'))+'</span><span class="abroad">'+link(google+'driving',t('Google 驾车','Google car'))+' · '+link(google+'transit',t('公交','Transit'))+'</span><button data-copy="'+esc('上海市'+r['addr']+' · '+r['orig'])+'" onclick="copyAddress(this,this.dataset.copy)">'+t('复制中文地址','Copy Chinese address')+'</button></p>'
   h+='<footer>'+nav(0,t('在地图查看','Show on map'),'place='+str(i))+'　'+link(r['k'],t('小红书','Rednote'))+'　<a href="#">'+t('顶部','Top')+'</a></footer></article>'
  script="initMoney(()=>{});setupNetwork();langLink.onclick=()=>{const u=new URL(langLink.href);u.hash=location.hash;langLink.href=u.href}"
 return h,script,items
def render(rows,plans,sheets):
 for ix,p in enumerate(paths):
  kind=ix%3
  h,script,items=page(ix,False,rows,plans)
  a=root(ix)+'assets/'
  html=meta(ix,items)
  if not kind:
   html+=f'<link rel="stylesheet" href="{a}leaflet.css"><link rel="stylesheet" href="{a}map.css">'
  else:html+=f'<link rel="stylesheet" href="{a}guide.css">'
  if kind==1:html+='<style>:root{'+''.join(f'--sheet{i}:url({a}{i}.jpg);' for i in range(6))+'}</style>'
  html+=f'<meta name="offline-worker" content="{root(ix)}sw.js"></head><body>'+h+f'<script src="{a}currency.js"></script><script src="{a}network.js"></script>'
  if not kind:html+=f'<script src="{a}leaflet.js"></script><script src="{a}streets.js"></script><script>const sheets='+js([a+str(i)+'.jpg' for i in range(6)])+'</script>'
  html+='<script>'+script+'</script></body></html>'
  write(out/p/'index.html',html)
 cachefiles=paths+['assets/'+f for f in ['map.css','guide.css','currency.js','network.js','streets.js','leaflet.js','leaflet.css']+[str(i)+'.jpg' for i in range(6)]]
 digest=hashlib.sha256()
 for f in cachefiles:
  digest.update((out/f/('index.html' if f in paths else '')).read_bytes())
 worker=read('offline-worker.js')
 digest.update(worker.encode())
 write(out/'sw.js',worker.replace('@@FILES@@',js(cachefiles)).replace('@@VERSION@@',digest.hexdigest()[:16]))
 for k,file in enumerate(portable):
  z,sc,items=page(k,True,rows,plans)
  e,ec,_=page(k+3,True,rows,plans)
  doc=meta(k,items,True)+'<style>'+(read('guide.css') if k else read('leaflet.css')+css)+'</style></head><body><div id="content" style="display:contents">'+z+'</div>'
  doc+="""<script>if(new URLSearchParams(location.search).get('lang')==='en'){document.documentElement.lang='en';document.title="""+js(names[k+3])+";document.querySelector('#content').innerHTML="+js(e)+"}</script>"
  if not k:doc+='<script>'+read('leaflet.js')+'\n'+maplib+'\n</script>'
  doc+='<script>'+read('currency.js')+'\n'+read('network.js')+'\n'
  if k!=2:doc+='const sheets='+js(sheets)+';\n'
  if k==1:doc+="sheets.forEach((s,i)=>document.documentElement.style.setProperty('--sheet'+i,'url('+s+')'));\n"
  doc+='if(en){\n'+ec+'\n}else{\n'+sc+'\n}</script></body></html>'
  write(file,doc)
 write(out/'robots.txt','User-agent: *\nAllow: /\n'+('Sitemap: '+base+'/sitemap.xml\n' if base else ''))
 if base:
  write(out/'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+esc(base+'/'+p)+'</loc></url>' for p in paths)+'</urlset>')
 elif (out/'sitemap.xml').exists():(out/'sitemap.xml').unlink()
 write('index.html',read(portable[0]))
 with zipfile.ZipFile('上海家庭探店包.zip','w',zipfile.ZIP_DEFLATED) as z:
  for file in portable+['上海环球食单.csv']:z.write(file)
