from pathlib import Path
def lines(name):return [s.split('|') for s in Path(name).read_text().strip().splitlines()]
english=lines('english.txt')
assert len(english)==83 and all(len(t)==4 for t in english)
trips={int(i):dict(h=h,t=t,m=m,w=w,advice=adv) for i,h,t,m,w,adv in lines('trips-en.txt')}
sources=dict(zip('大众点评 携程 城市惠 城市吧 其他探店 搜狐文章 凤凰网 播客参考 什么值得买 木华回复'.split(),['Dianping','Trip.com','Cityhui','City8','Food review','Sohu','iFeng','Podcast','SMZDM','Creator comment']))
def translate(rows,plans,en):
 data=[]
 for r in rows:
  n,c,a,d=english[r['id']-1]
  v=dict(r,orig=r['n'],addr=r['a'],search=' '.join([n,c,a,d,r['n'],r['c'],r['a'],r['d']]))
  if en:v.update(n=n,c=c,a=a,d=d,advice=trips.get(r['id'],{}).get('advice',''),label=sources.get(r['label'],r['label']))
  data.append(v)
 return data,[dict(p,**trips[p['id']]) if en else p for p in plans]
helptext="""<dialog><button id="close">Close</button><h2>Using the food map</h2>
<p>Start with 12 outings for three from Century Avenue. Select a numbered pin or expand a group of restaurants. Open All places to search in English or Chinese. Local Shanghainese dishes are hidden by default.</p>
<p><b>Budget</b> We multiply the per-person estimate by three, before discounts, transport or extra dishes. Filters use the high end of a range. Select USD to see the conversion date and rate. Prices are indicative. Click the source to check.</p>
<p><b>Menus</b> These are ideas based on posts, reviews and regional cooking, not confirmed menus. Check children’s admission, buffet pricing and minimum spend before you go.</p>
<p><b>Photos</b> Tap to enlarge. Some pictures show another branch or an earlier menu. AI illustrations are labelled and also appear when a photo cannot load.</p>
<p><b>Getting there</b> Pins are approximate. Lines show direction only. Verify the address in Amap. Baidu links show driving or transit options from Century Avenue, not taxi bookings. Allow for pickup and walking.</p>
<p>Based on <a href="https://xhslink.com/o/Ah32markbZT" target="_blank">Muhua’s Rednote posts</a>, reviewed on 13 December 2026. The 83 entries include two reported closures in the archive. Other opening hours and business status may change. Saved places and visits stay in this browser. Rednote may require login.</p><button onclick="this.parentNode.close();window.print()">Print current list</button></dialog>"""
def localize(shell,js):
 shell=shell[:shell.index('<dialog>')]+helptext+shell[shell.index('<dialog id="viewer"'):]
 for zh,en in [('上海环球食单','Shanghai Eats'),('SHANGHAI  /  TABLE FOR THREE','FOOD MAP  /  TABLE FOR THREE'),('家庭路线','Family trips'),('全部探店','All places'),('想去','Saved'),('去过','Visited'),('使用说明','Help'),('搜国家、店名、菜品','Search places, dishes'),('搜索','Search'),('类别','Category'),('全部类别','All types'),('各国料理','International'),('中国菜','Chinese'),('甜品咖啡','Cafés & sweets'),('历史','Archive'),('三人预算','Budget for 3'),('价格待核','Unpriced'),('重置','Reset'),('隐藏上海菜','Hide Shanghainese food'),('世纪大道出发 · 查驾车与公交','Car or metro'),('世纪大道出发 · 三人家庭','Century Avenue · Family of three'),('街区估位 · 点浅色圆圈展开 · 到店请用高德核址','Approximate pins · Tap a cluster to zoom in'),('全览','Fit map'),('关闭','Close')]:
  if zh in ('各国料理','中国菜','甜品咖啡','历史'):shell=shell.replace('>'+zh+'<','>'+en+'<')
  elif zh=='类别':shell=shell.replace('"类别"','"Category"')
  else:shell=shell.replace(zh,en)
 for zh,en in [
 ('本次可打卡，浏览器无法持久保存','Changes will only last for this session'),
 ('底图加载中，请联网使用','Connect to the internet to load the map'),
 ('世纪大道站 · 2 / 4 / 6 / 9 号线','Century Avenue · Lines 2, 4, 6 and 9'),
 ("tag=j?'菜品':'环境'","tag=j?'Food':'Venue'"),(' · AI 示意',' · AI illustration'),("tag+'实拍'","tag+' photo'"),("tag+'放大'","tag+' zoom'"),
 ('示意图为 AI 插画，并非现场照片。实拍请以来源页面为准。','AI illustrations do not show the actual venue. Check the linked source for photos.'),
 ('查看实拍出处','Photo source'),('小红书原帖','Original post'),('人均待核','Price unavailable'),
 ("points.length+'家'","points.length+'×'"),('有闭店报道','Reported closed'),('闭店报道','Closure report'),
 ('历史记录，请勿前往','Archived · reported closed'),('点店名旁的 ☆ 收藏。','Tap ☆ on a place to save it.'),('吃过后点「标记去过」。','Mark a place as visited after eating there.'),
 ('没有匹配项，可检查「隐藏上海菜」或重置筛选。','No matches. Check the cuisine toggle or reset filters.'),('在全部探店中查看','Browse all places'),
 ('收藏 ','Save '),('点单','Order'),('<b>交通','<b>Getting there'),('<b>地铁','<b>Metro'),('三人吃','For three'),('顺路备选','Nearby option'),('顺路','Nearby'),('小红书','Rednote'),('高德查店','Amap'),('点评搜索','Dianping'),('补充资料','More info'),('去过了','Visited'),('标记去过','Mark visited'),('世纪大道出发','Century Ave'),('打车参考','Drive'),('地铁公交','Transit')]:
  js=js.replace(zh,en)
 return shell,js
