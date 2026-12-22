import json,glob,subprocess,time,os,re
I={}
for f in glob.glob('s_c*.json'):
    for p in json.load(open(f))['query']['pages'].values():
        if 'imageinfo' in p: I[p['title'][5:]]=p['imageinfo'][0]
UA='TempleTrailReels/1.0 (https://github.com/bhawraninayan/temple-trail)'
for l in open('pick3.txt'):
    k,t=l.strip().split('|',1); o=f'img/{k}.jpg'
    if os.path.exists(o): continue
    i=I[t]; w=next(x for x in (1920,1280,960) if x<i['width']); m=re.search(r'/commons/(?:thumb/)?(./../)([^/?]+)',i['url'])
    u=f"https://thumb.wikimedia.org/wikipedia/commons/thumb/{m[1]}{m[2]}/{w}px-{m[2]}"
    c=subprocess.run(['curl','-sL','-A',UA,'-o',o,'-w','%{http_code}',u],capture_output=True,text=True).stdout
    print(k,w,c,flush=True)
    if c!='200': os.path.exists(o) and os.remove(o)
    time.sleep(30)
print('ALLDONE')
