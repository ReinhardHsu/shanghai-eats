// Local vector overview, projected into the same Web Mercator plane as Leaflet.
function localStreets(map) {
 const {roads,stations,labels}=streetData
 const canvas=L.DomUtil.create('canvas','leaflet-zoom-hide',map.getPanes().tilePane)
 canvas.style.pointerEvents='none'
 const ctx=canvas.getContext('2d')
 const coords=(x,y)=>map.project([31+y/100000,121+x/100000],16)
 const ways=roads.map(([k,...a])=>{
  const path=new Path2D(),bounds=L.bounds([])
  for(let j=0;j<a.length;j+=2){
   const p=coords(a[j],a[j+1]); bounds.extend(p)
   if(j)path.lineTo(p.x,p.y);else path.moveTo(p.x,p.y)
  }
  return {k,path,bounds}
 })
 const priority=['世纪大道','人民广场','陆家嘴','静安寺','徐家汇','虹桥火车站','五角场','中山公园','南京西路','上海马戏城','新天地','上海科技馆','豫园','龙阳路','上海南站','上海火车站','东方体育中心','大世界','虹桥路']
 const names=[...stations,...labels].map(([x,y,z,e],j)=>({p:coords(x,y),name:T(z,e),station:j<stations.length,rank:priority.includes(z)?priority.indexOf(z):99})).sort((a,b)=>a.rank-b.rank)
 function redraw(){
  const size=map.getSize(),w=size.x,h=size.y
  if(!w||!h)return
  const d=Math.min(2,window.devicePixelRatio||1),zoom=map.getZoom(),scale=map.getZoomScale(zoom,16)
  const tl=map.project(map.getBounds().getNorthWest(),16)
  const box=L.bounds(tl,tl.add([w/scale,h/scale]))
  L.DomUtil.setPosition(canvas,map.containerPointToLayerPoint([0,0]))
  canvas.width=w*d;canvas.height=h*d
  canvas.style.width=w+'px';canvas.style.height=h+'px'
  ctx.scale(d,d);ctx.fillStyle='#f5f1e6';ctx.fillRect(0,0,w,h)
  ctx.save();ctx.scale(scale,scale);ctx.translate(-tl.x,-tl.y)
  ctx.lineCap='round';ctx.lineJoin='round'
  const paths=Array.from({length:5},()=>new Path2D())
  for(const v of ways)if(v.bounds.intersects(box))paths[v.k].addPath(v.path)
  function stroke(k,width,c){ctx.strokeStyle=c;ctx.lineWidth=width/scale;ctx.stroke(paths[k])}
  stroke(4,Math.max(6,scale*205),'#a9d4db');stroke(3,Math.max(1.6,scale*20),'#b6dbe1')
  for(let k=0;k<3;k++){
   const width=Math.min(12,Math.max(1,scale*10)+k*.55)
   stroke(k,width+1,'#e2dcd0');stroke(k,width,k===0?'#fffefb':'#fce4b6')
  }
  ctx.restore()
  const used=[]
  for(const {p,name,station,rank} of names){
   if(rank===0||zoom<12&&rank===99||!station&&zoom<14)continue
   const {x,y}=p.subtract(tl).multiplyBy(scale)
   if(x<0||y<0||x>w||y>h)continue
   ctx.font=(rank<99?'600 13':'11')+'px system-ui'
   const width=ctx.measureText(name).width+14
   const left=x+width>w?x-width:x
   if(used.some(([a,b,c])=>Math.abs(b-y)<18&&a<left+width&&a+c>left))continue
   used.push([left,y,width])
   if(station){ctx.fillStyle='#718f90';ctx.beginPath();ctx.arc(x,y,3,0,Math.PI*2);ctx.fill()}
   ctx.strokeStyle='#fffcf4';ctx.lineWidth=3;ctx.strokeText(name,left+6,y+4)
   ctx.fillStyle=station?'#526b67':'#8f806d';ctx.fillText(name,left+6,y+4)
  }
 }
 let id
 function schedule(){cancelAnimationFrame(id);id=requestAnimationFrame(redraw)}
 map.on('move resize zoomend viewreset',schedule)
 map.setMaxBounds([[31.04,121.25],[31.39,121.69]])
 map.setMinZoom(9);map.setMaxZoom(18)
 map.attributionControl.addAttribution('© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> · ODbL')
 const btn=document.querySelector('#baseMode'),status=document.querySelector('#baseStatus')
 let layer,timer,failed=0
 function stop(reason){
  clearTimeout(timer)
  if(layer){layer.off();layer.remove();layer=null}
  btn.textContent=T('在线街道图','Street map')
  status.textContent=reason||T('内置简图','Local map')
  schedule()
 }
 function start(){
  stop()
  if(!navigator.onLine||network.value==='lite')return
  btn.textContent=T('切回简图','Local map')
  status.textContent=T('加载中','Loading')
  const fail=()=>stop(T('已切回内置简图','Using local map'))
  const arm=()=>{clearTimeout(timer);timer=setTimeout(fail,6500)}
  failed=0
  layer=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,opacity:0})
  layer.on('loading',arm).on('tileerror',()=>{failed++}).on('load',()=>{
   clearTimeout(timer)
   if(failed){setTimeout(()=>{if(failed&&layer)fail()},0);return}
   if(layer){layer.setOpacity(1);status.textContent=T('在线街道图','Online map')}
  }).addTo(map)
 }
 btn.onclick=()=>layer?stop():start()
 const refresh=()=>{
  btn.hidden=network.value==='lite'||!navigator.onLine
  if(['global','auto'].includes(network.value)&&navigator.onLine&&location.protocol!=='file:')start();else stop()
 }
 window.addEventListener('netchoice',refresh)
 return refresh
}
