const en=document.documentElement.lang==='en',T=(zh,english)=>en?english:zh
const fallback={rate:6.6737,date:'2026-12-12'},fxURL='https://api.frankfurter.dev/v2/rate/USD/CNY'
const storage={get(k){try{return localStorage.getItem('shguide.'+k)}catch{}},set(k,v){try{localStorage.setItem('shguide.'+k,v)}catch{}}}
let fx=fallback,unit=storage.get('currency')==='USD'?'USD':'CNY'
const params=new URLSearchParams(location.search)
if(['CNY','USD'].includes(params.get('currency')))unit=params.get('currency')
function valid(x){return x&&Number.isFinite(x.rate)&&x.rate>0&&/^\d{4}-\d{2}-\d{2}$/.test(x.date)&&x.date>=fx.date&&x.date<=new Date().toISOString().slice(0,10)}
try{const old=JSON.parse(storage.get('fx'));if(valid(old))fx=old}catch{}
function money(value){
 const usd=unit==='USD'
 return (usd?'US$':'¥')+String(value).replaceAll(',','').split('–').map(v=>(+v/(usd?fx.rate:1)).toLocaleString('en-US',{minimumFractionDigits:usd?2:0,maximumFractionDigits:usd?2:0})).join('–')
}
function inlinePrices(s){
 return s.replace(/(\d+(?:–\d+)?)元/g,(_,v)=>'¥'+v).replace(/¥([\d,]+(?:–\d+)?)/g,(_,v)=>money(v))
}
const curr=document.querySelector('#currency'),langLink=document.querySelector('#language')
function labels(){
 curr.value=unit
 const el=document.querySelector('#fx')
 el.hidden=unit!=='USD'
 el.textContent=T('估算 · ','Est. · ')+'US$1 = ¥'+fx.rate+' · '+fx.date+' ↗'
 document.querySelectorAll('[data-cny]').forEach(e=>e.textContent=money(e.dataset.cny))
 document.querySelectorAll('[data-price-text]').forEach(e=>e.textContent=inlinePrices(e.dataset.priceText))
 document.querySelectorAll('a[data-pref]').forEach(a=>{
 const u=new URL(a.href);u.searchParams.set('currency',unit);a.href=u.href
 })
}
function initMoney(render){
 labels()
 curr.onchange=()=>{unit=curr.value;storage.set('currency',unit);labels();render()
 try{const u=new URL(location.href);u.searchParams.set('currency',unit);history.replaceState(null,'',u)}catch{}
 updateRate()}
 async function updateRate(){
 if(unit!=='USD'||!canFetch()||network.value==='cn'||Date.now()-(fx.checked||0)<21600000)return
 try{
 const res=await fetch(fxURL,{referrerPolicy:'no-referrer',signal:AbortSignal.timeout(3200)})
 if(!res.ok)return
 const value=await res.json()
 if(value.base==='USD'&&value.quote==='CNY'&&valid(value)){
 fx={date:value.date,rate:value.rate,checked:Date.now()};storage.set('fx',JSON.stringify(fx))
 labels();if(unit==='USD')render()
 }
 }catch{}
 }
 window.addEventListener('netchoice',updateRate)
}
