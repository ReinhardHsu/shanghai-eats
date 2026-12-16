// Only cache this site's public assets. No map tiles or third-party photos.
const root=self.registration.scope, prefix='sh-eats-'+root+'-',cacheID=prefix+'@@VERSION@@'
const urls=new Set(@@FILES@@.map(path=>new URL(path,root).href))
self.addEventListener('install',e=>e.waitUntil((async()=>{
 const c=await caches.open(cacheID)
 await c.addAll([...urls].map(u=>new Request(u,{cache:'reload'})))
 await self.skipWaiting()
})()))
self.addEventListener('activate',e=>e.waitUntil((async()=>{
 for(const key of await caches.keys())if(key.startsWith(prefix)&&key!==cacheID)await caches.delete(key)
 await self.clients.claim()
})()))
self.addEventListener('fetch',e=>{
 if(e.request.method!=='GET')return
 const u=new URL(e.request.url)
 if(!u.href.startsWith(root))return
 u.search='';u.hash='';u.pathname=u.pathname.replace(/\/index\.html$/,'/')
 if(!urls.has(u.href))return
 e.respondWith(caches.open(cacheID).then(c=>c.match(u.href)).then(hit=>hit||fetch(e.request)))
})
