import json,glob,time,subprocess,os,re
I={}
for f in glob.glob('s_*.json'):
    for p in json.load(open(f)).get('query',{}).get('pages',{}).values():
        if 'imageinfo' in p: I[p['title'][5:]]=p['imageinfo'][0]
cr={}
for l in open('pick.txt'):
    k,t=l.strip().split('|',1); i=I[t]; m=i['extmetadata']; g=lambda x:re.sub(r'\s+',' ',re.sub('<[^>]+>','',m.get(x,{}).get('value',''))).strip()
    cr[k]=dict(title=t,by=g('Artist'),lic=g('LicenseShortName')); u=(i.get('thumburl') or i['url']).split('?')[0]; o=f'img/{k}.jpg'
    if os.path.exists(o): continue
    for n in range(6):
        c=subprocess.run(['curl','-sL','-A','TempleTrailReels/1.0 (https://github.com/bhawraninayan/temple-trail)','-o',o,'-w','%{http_code}',u],capture_output=True,text=True).stdout
        if c=='200' and os.path.getsize(o)>20000: print(k,'ok',flush=True);break
        print(k,c,flush=True); os.path.exists(o) and os.remove(o); time.sleep(40)
    time.sleep(20)
    json.dump(cr,open('credits.json','w'),ensure_ascii=False,indent=1)
json.dump(cr,open('credits.json','w'),ensure_ascii=False,indent=1); print('ALLDONE')
