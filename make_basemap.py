import json,sys,math
from pathlib import Path
raw=Path(sys.argv[1]).read_text()
stations={}
def point(p):return [round((p['lon']-121)*100000),round((p['lat']-31)*100000)]
for q in raw.split('"elements": [')[1].split('},\n{'):
 if '"type": "way"' in q:break
 try:v=json.loads('{'+q.strip().lstrip('{').rstrip('} ')+'}}')
 except ValueError:continue
 t=v['tags'];name=t.get('name')
 if name and name not in stations:stations[name]=point(v)+[name,t.get('name:en',name)]
data=json.loads(Path(sys.argv[2]).read_text())
ways=[];names={};locs=[]
def reduce(path):
 if len(path)<3:return path
 x,y=path[0];dx=path[-1][0]-x;dy=path[-1][1]-y
 length=math.hypot(dx,dy)
 err,i=max((abs(dx*(b-y)-dy*(a-x))/length if length else math.hypot(a-x,b-y),j) for j,(a,b) in enumerate(path))
 if err<=4:return [path[0],path[-1]]
 return reduce(path[:i+1])[:-1]+reduce(path[i:])
for v in data['elements']:
 t=v.get('tags',{});name=t.get('name','')
 if 'geometry' not in v:continue
 kind={'motorway':2,'trunk':1,'primary':0}.get(t.get('highway'),4 if name=='黄浦江' else 3)
 p=reduce([point(g) for g in v['geometry']])
 if name and (kind<3 or name in ('黄浦江','苏州河')):
  dist=sum(math.dist(a,b) for a,b in zip(p,p[1:]))
  if dist>names.get(name,0):
   names[name]=dist
   locs.append([*p[len(p)//2],name,t.get('name:en',name),dist])
 ways.append([kind,*[n for pt in p for n in pt]])
lbl=[l[:4] for l in sorted(locs,key=lambda l:-l[4]) if l[4]==names[l[2]] and l[4]>100]
print(len(stations),len(ways),len(lbl))
assert len(stations)>100 and len(ways)>500 and not data.get('remark')
Path('basemap.json').write_text(json.dumps(dict(attribution='© OpenStreetMap contributors, ODbL 1.0',date=data['osm3s']['timestamp_osm_base'][:10],stations=list(stations.values()),roads=ways,labels=lbl),ensure_ascii=False,separators=(',',':')))
