const network=document.querySelector('#network')
const selectedNet=params.get('net')||storage.get('net')
if(['auto','cn','global','lite'].includes(selectedNet))network.value=selectedNet
function canFetch(){return navigator.onLine&&network.value!=='lite'}
function allowPicture(src){
 if(!src||!canFetch())return false
 return network.value!=='cn'||/(^|\.)(amap\.com|c-ctrip\.com|itc\.cn|sohucs\.com|shine\.cn|shmedia\.tech|mydesignplus\.cn)$/.test(new URL(src).hostname)
}
function mediaMode(){
 const offline=!navigator.onLine
 document.documentElement.dataset.network=offline?'lite':network.value
 network.title=offline?T('当前离线，使用本地内容','Offline, using local content'):T('网络偏好','Network preference')
 document.querySelectorAll('img[data-original]').forEach(img=>{
  const src=img.dataset.original
  if(allowPicture(src)){
   if(img.getAttribute('src')!==src)img.src=src
  }else{
   img.removeAttribute('src');img.style.opacity=0;img.nextElementSibling.textContent=T('AI 示意','AI illustration')
  }
 })
 document.querySelectorAll('a[data-pref]').forEach(a=>{
  const u=new URL(a.href);u.searchParams.set('net',network.value);a.href=u.href
 })
 window.dispatchEvent(new Event('netchoice'))
}
function setupNetwork(){
 network.onchange=()=>{
  storage.set('net',network.value)
  try{const u=new URL(location.href);u.searchParams.set('net',network.value);history.replaceState(null,'',u)}catch{}
  mediaMode()
 }
 window.addEventListener('offline',mediaMode)
 window.addEventListener('online',mediaMode)
 mediaMode()
}
async function copyAddress(button,text){
 const label=button.textContent
 try{
  if(!navigator.clipboard)throw Error()
  await navigator.clipboard.writeText(text)
  button.textContent=T('地址已复制','Copied')
  setTimeout(()=>button.textContent=label,1600)
 }catch{
  const field=document.createElement('textarea')
  field.readOnly=true;field.value=text;field.setAttribute('aria-label',T('长按复制地址','Select and copy'))
  field.style.cssText='width:100%;font:14px system-ui';button.after(field);field.focus();field.select()
  field.onblur=()=>field.remove()
 }
}
const swURL=document.querySelector('meta[name="offline-worker"]')?.content
if(swURL&&'serviceWorker' in navigator&&location.protocol!=='file:'){
 navigator.serviceWorker.register(swURL).then(()=>navigator.serviceWorker.ready).then(()=>{
  const badge=document.querySelector('#offlineReady')
  if(badge)badge.textContent=T('已缓存','Cached')
 }).catch(()=>{})
}
