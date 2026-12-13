import json, sys, urllib.request, urllib.parse, re, time
UA={'User-Agent':'TempleTrailReels/1.0 (https://instagram.com/the.temple.trail) python-urllib'}
def get(url, tries=5):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(15*(k+1)); continue
            raise
    raise SystemExit('rate limited')
query,out,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
p=dict(action='query',generator='search',gsrsearch=query+' filetype:bitmap',gsrnamespace=6,gsrlimit=40,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=1280,format='json')
d=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p)))
pages=sorted(d.get('query',{}).get('pages',{}).values(), key=lambda x:x.get('index',0))
meta=[]
for pg in pages:
    ii=pg['imageinfo'][0]; em=ii.get('extmetadata',{})
    if not pg['title'].lower().endswith(('.jpg','.jpeg')) or ii['width']<1000: continue
    meta.append(dict(title=pg['title'],url=ii['thumburl'],lic=em.get('LicenseShortName',{}).get('value',''),
        artist=re.sub('<[^>]+>','',em.get('Artist',{}).get('value','')).strip()[:60],w=ii['width'],h=ii['height']))
    if len(meta)>=n: break
for i,m in enumerate(meta):
    m['file']=f'{out}/{i:02d}.jpg'; open(m['file'],'wb').write(get(m['url'])); time.sleep(1.5)
json.dump(meta,open(f'{out}/meta.json','w'),ensure_ascii=False,indent=1); print(len(meta))
