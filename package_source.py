from pathlib import Path
import zipfile
files=['network.js','basemap.js','basemap.json','make_basemap.py','offline-worker.js','README.md','.github/workflows/pages.yml','build.py','food_locale.py','publish.py','verify.py','package_source.py','app.html','currency.js','guide.css','leaflet.css','leaflet.js','LICENSE-Leaflet.txt','restaurants.json','english.txt','trips.json','trips-en.txt','价格.json','照片.json']+[f'art/{i}.jpg' for i in range(6)]
with zipfile.ZipFile('Shanghai-Eats-GitHub-Pages.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in files:z.write(f)
with zipfile.ZipFile('Shanghai-Eats-Static.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(Path('site').rglob('*')):
  if f.is_file() and f.name!='.DS_Store':z.write(f,f.relative_to('site'))
