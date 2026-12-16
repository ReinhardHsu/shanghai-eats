from pathlib import Path
import json,re,csv
read=lambda p: Path(p).read_text()
price=json.loads(read('价格.json'))
D=json.loads(read('restaurants.json'))
P=json.loads(read('trips.json'))
advice={p['id']:p['advice'] for p in P}
assert len(D)==83 and len(P)==12
photos=json.loads(read('照片.json'))
import base64
sheets=['data:image/jpeg;base64,'+base64.b64encode(Path(f'art/{i}.jpg').read_bytes()).decode() for i in range(6)]
def room(i):
 if i==81:return 3
 if i in [82,83]:return 1
 for j,ids in [(4,[1,36]),(5,[2,5]),(6,[3,7,37,46]),(7,[4]),(8,[6,14,15,16,17,18,19,25,26,31,38,39,45,81,82]),(9,[27,29,32,34,35,40,74,75,76,77,78,79]),(10,[13,33,48,70,71,72]),(11,[11,20,21,23,30,41,49]),(12,[12,51,53,55,65,67,73]),(13,[28,43,50,56,57,58,59,60,61,62,63,64,66,80]),(14,[22,42,47,54,68,69,83]),(15,[8,9,10,24,44,52])]:
  if i in ids:return j
 return 8
food={5:1,6:4,7:5,8:6,9:7,10:8,11:9,12:10,13:11,14:12,15:13,16:15,21:46,22:20,23:21,24:22,25:23,26:24,27:25,28:26,29:27,30:28,31:29,32:30,48:32,57:55,58:56,59:57,60:58,61:58,62:59,63:60,64:62}
food.update({81:35,82:20,69:67,**{i:i-2 for i in range(70,81)}})
rows=[]
for i,(n,a,c,x,y,d,k) in enumerate(D,1):
 assert len(k)==24,(i,k)
 v,u=price.get(str(i),['',''])
 url='https://www.xiaohongshu.com/explore/'+k
 typ='历史' if i in [19,52] else '甜品咖啡' if i in [28,42,43,50,54,*range(56,65),66,68,69,80,83] else '中国菜' if i in [12,23,27,29,30,32,34,35,40,51,53,65,74,75,76,77,78,79] else '各国料理'
 label=next((a for b,a in [('dianping.com','大众点评'),('trip.com','携程'),('cityhui','城市惠'),('city8','城市吧'),('bilibili','其他探店'),('xootour','XOOTOUR'),('chinalike','China Like a Local'),('xiaomishu','订餐小秘书'),('unight','Unight'),('sohu','搜狐文章'),('ifeng','凤凰网'),('xiaoyuzhou','播客参考'),('smzdm','什么值得买')] if b in u),'木华回复' if v else '')
 family='–'.join(str(3*int(t)) for t in str(v).split('–')) if v else ''
 dest=re.split('（| |创智汇|神州|上海航空|虹桥|号楼内|静安寺街道',a)[0]
 if i==66:dest='静安嘉里中心南区'
 if '号' in dest:dest=dest.split('号')[0]+'号'
 if i==83:dest+='甲'
 rows.append(dict(food=food.get(i,i-1),local=i in [32,40,74,75,76],dest=dest,photos=photos.get(str(i),[None,None]),room=room(i),advice=advice.get(i,''),id=i,n=n,a=a,c=c,d=d,x=float(x)-.0046,y=float(y)+.0019,k=url,v=str(v),f=family,u=u or url,label=label,typ=typ,extra=price.get('s'+str(i),'')))
with open('上海环球食单.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['序号','分类','店名','风味','笔记地址（需复核）','点单建议（非确认在售）','参考人均元','三人按全价元','价格来源','价格链接','原帖','补充来源'])
 for r in rows:w.writerow([r[k] for k in 'id typ n c a d v f label'.split()]+[r['u'] if r['v'] else '',r['k'],r['extra']])
print(len(rows),sum(bool(r['v']) for r in rows),sum(int(rows[p['id']-1]['f']) for p in P))
from publish import render
render(rows,P,sheets)
