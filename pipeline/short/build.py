import json,sys,os,re,difflib,subprocess,numpy as np,librosa,soundfile as sf
sys.path.insert(0,'/home/claude/temple-trail/pipeline'); import engine
engine.GAP=0; SR=24000; FPS=30
S=json.load(open('tts/scripts.json')); A=json.load(open('tts/asr.json'))
TAKE={'014-tirupati':'0011','015-karni-mata':'0010','016-rameswaram':'0101','017-khajuraho':'1001','018-tungnath':'1011','019-shore-temple':'0100'}
norm=lambda s:re.sub(r'[^\u0900-\u097F0-9]','',s).replace('़','').replace('ँ','ं')
def align(txt,W,t0,t1):
    sw=txt.split(); a=[norm(x) for x in sw]; b=[norm(w[0]) for w in W]; T=[None]*len(sw)
    for i in range(len(a)):
        pass
    for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
        for j in range(m.size): T[m.a+j]=[W[m.b+j][1],W[m.b+j][2]]
    i=0
    while i<len(T):
        if T[i]: i+=1; continue
        j=i
        while j<len(T) and not T[j]: j+=1
        s=T[i-1][1] if i else t0; e=T[j][0] if j<len(T) else t1; L=[len(x)+1 for x in a[i:j]]; c=s
        for k in range(i,j): d=max(0,e-s)*L[k-i]/sum(L); T[k]=[c,c+d]; c+=d
        i=j
    return [[w,*t] for w,t in zip(sw,T)]
def voiced(a): n=np.where(np.abs(a)>0.015)[0]; return n[0]/SR,n[-1]/SR
def build(k):
    lines=[]; buf=[]; pos=0
    if k.startswith('013'):
        a,_=librosa.load('tts/padma.mp3',sr=SR); W=json.load(open('padma_words.json'))
        buf=[a]; L=[[]]
        for w,s,e in W:
            if w.startswith('['):
                if w!='[pause]' and L[-1]: L.append([])
                continue
            L[-1].append([w,s,e])
        lines=L
    else:
        for i,(t,_) in enumerate(S[k]['lines']):
            f=f'takes/{k}_{i}_{TAKE[k][i]}.wav'; a,_=librosa.load('tts/'+f,sr=SR); s,e=voiced(a); s=max(0,s-.03); e=e+.08
            W=align(t,A[f]['W'],s,e); a=a[int(s*SR):int(e*SR)]; a=a/np.abs(a).max()*.9; n=min(120,len(a)); a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n)
            lines.append([[w,x-s+pos,y-s+pos] for w,x,y in W]); buf+= [a,np.zeros(int(.22*SR))]; pos+=len(a)/SR+int(.22*SR)/SR
    a=np.concatenate(buf)
    # shorten pauses over 0.38 s to 0.30 s
    h=240; en=np.array([np.abs(a[i:i+h]).max() for i in range(0,len(a),h)])<0.012; cuts=[]; i=0
    while i<len(en):
        j=i
        while j<len(en) and en[j]: j+=1
        if (j-i)*h/SR>.38: cuts.append((i*h/SR+.15,j*h/SR-.15))
        i=max(j,i+1)
    keep=[];c=0
    for s,e in cuts: keep.append(a[int(c*SR):int(s*SR)]); c=e
    keep.append(a[int(c*SR):]); b=np.concatenate(keep)
    m=lambda t:t-sum(max(0,min(t,e)-s) for s,e in cuts if t>s)
    tempo=max(1.0,min(1.15,len(b)/SR/16.0)); w=f'aud/{k}'; os.makedirs(w,exist_ok=True)
    sf.write(f'{w}/raw.wav',b,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{w}/raw.wav','-af',f'atempo={tempo},apad=pad_dur=0.35','-ar',str(SR),f'{w}/vo_0.wav'],check=True)
    lines=[[[x,max(0,m(s)/tempo),m(e)/tempo] for x,s,e in l] for l in lines]
    dur=len(sf.read(f'{w}/vo_0.wav')[0])/SR
    return lines,dur,w
def at(l,sub):
    for x in l:
        if norm(x[0]).startswith(norm(sub)): return x[1]
    raise SystemExit('no word '+sub)
fr=lambda t:int(round(t*FPS))
CTA='उस दोस्त को भेजो'; RED=dict(bg='#d83a2e',color='#fff'); DK=dict(bg='rgba(0,0,0,.65)',color='#fff')
# scene = (line, start word or None, dict); times inside given as ('word') resolved below
D={
'013-padmanabhaswamy':[(0,0,dict(src='pd1',a=[.52,.6,1.02],b=[.52,.5,1.16],hook=['6वाँ तहखाना...','आज भी बंद क्यों?'],note='पद्मनाभस्वामी मंदिर, तिरुवनंतपुरम')),
 (1,0,dict(src='pd2',a=[.76,.5,1.0],b=[.80,.45,1.12],label='पद्मनाभस्वामी मंदिर',sub='केरल',dark=.5,chips=[dict(t='लंबी सोने की चेन',at='लंबी')],count=dict(v=18,suffix=' ft',label='',at='अठारह'))),
 (2,0,dict(kind='door',label='6वाँ: Vault B',chips=[dict(t='मान्यता: खोलना अशुभ',at='मान्यता',**RED)],note='चित्रण (Illustration) • असली दरवाज़े की फोटो नहीं')),
 (3,0,dict(src='pd3',a=[.38,.4,1.0],b=[.38,.4,1.12],dark=.45,cta=[CTA,'जो पूछेगा: अंदर है क्या?','अंदर']))],
'014-tirupati':[(0,0,dict(src='tr1',a=[.47,.5,1.0],b=[.47,.4,1.12],hook=['27 दिन में...','12 लाख लोगों के बाल?'],note='तिरुमला मंदिर • आँकड़े: 1 से 27 मई 2026')),
 (1,0,dict(src='tr3',a=[.6,.5,1.0],b=[.6,.35,1.12],label='तिरुपति बालाजी',sub='तिरुमला, आंध्र प्रदेश',chips=[dict(t='बाल चढ़ाना = अहंकार सौंपना',at='अपना',size=58)])),
 (2,0,dict(src='tr2',a=[.45,.9,1.05],b=[.45,.9,1.2],dark=.5,chips=[dict(t='नाई सेवा में लगे हैं',at='नाई')],count=dict(v=1100,suffix='+',label='',at='ग्यारह'))),
 (3,0,dict(src='tr1',a=[.47,.4,1.15],b=[.47,.5,1.0],dark=.45,cta=[CTA,'जो तिरुपति में बाल देकर आया','देकर']))],
'015-karni-mata':[(0,0,dict(src='km1',a=[.45,.5,1.0],b=[.45,.5,1.12],hook=['20,000 चूहे...','और इनका जूठा प्रसाद?'],note='असली फोटो: करणी माता मंदिर')),
 (1,0,dict(src='km2',a=[.4,.3,1.0],b=[.35,.3,1.12],label='करणी माता मंदिर',sub='देशनोक, राजस्थान')),
 (1,'मान्यता',dict(src='km4',a=[.2,.5,1.0],b=[.3,.5,1.1],chips=[dict(t='मान्यता: माता के वंशज',at='ये')])),
 (2,0,dict(src='km3',a=[.12,.5,1.0],b=[.2,.5,1.08],chips=[dict(t='एक भी मर गया?',at='एक',**RED),dict(t='सोने या चाँदी का चूहा दो',at='सोने')])),
 (3,0,dict(src='km4',a=[.55,.4,1.1],b=[.7,.5,1.0],dark=.45,cta=[CTA,'जो चूहा देखकर भागता है','देखकर']))],
'016-rameswaram':[(0,0,dict(src='rm1',a=[.5,.75,1.0],b=[.5,.55,1.2],hook=['एक ही गलियारा...','1200 खंभे?'],note='असली फोटो: गलियारा, रामनाथस्वामी मंदिर')),
 (1,0,dict(src='rm2',a=[.5,.8,1.0],b=[.5,.75,1.15],label='रामेश्वरम',sub='रामनाथस्वामी मंदिर, तमिलनाडु',chips=[dict(t='सबसे लंबा गलियारा',at='सबसे')])),
 (2,0,dict(src='rm4',a=[.45,.6,1.0],b=[.45,.4,1.1],chips=[dict(t='कथा: 2 शिवलिंग',at='दो'),dict(t='1. राम जी: रेत से',at='एक',**DK),dict(t='2. हनुमान जी: कैलाश से',at='दूसरा',**DK)])),
 (3,0,dict(src='rm3',a=[.5,.5,1.0],b=[.5,.55,1.15],dark=.45,cta=[CTA,'जिसके साथ यहाँ चलना है','गलियारे']))],
'017-khajuraho':[(0,0,dict(src='kj2',a=[.72,.5,1.0],b=[.72,.45,1.12],hook=['85 मंदिर...','और दुनिया भूल गई?'],note='असली फोटो: कंदारिया महादेव मंदिर')),
 (1,0,dict(src='kj3',a=[.5,.7,1.0],b=[.5,.4,1.12],label='खजुराहो',sub='मध्य प्रदेश',chips=[dict(t='चंदेल राजा • ~1000 साल पहले',at='चंदेल',size=56)])),
 (2,0,dict(src='kj4',a=[.05,.5,1.0],b=[.35,.5,1.08],chips=[dict(t='जंगल ने ढक लिया',at='जंगल',**DK),dict(t='1830 का दशक: फिर मिले',at='गाँव')],note='पुरानी असली फोटो: विश्वनाथ मंदिर (Getty Museum)')),
 (3,0,dict(src='kj1',a=[.5,.4,1.0],b=[.5,.35,1.08],dark=.45,label='आज बचे हैं सिर्फ़',count=dict(v=25,label='',at=0,scale=.55))),
 (3,'ये',dict(src='kj2',a=[.72,.45,1.12],b=[.72,.5,1.0],dark=.45,cta=[CTA,'जिसे ये कहानी नहीं पता','कहानी']))],
'018-tungnath':[(0,0,dict(src='tg1',a=[.42,.45,1.0],b=[.42,.42,1.15],hook=['पहाड़ों पर मंदिर...','6° तक झुका हुआ?'],note='असली फोटो: तुंगनाथ, सर्दियों में')),
 (1,0,dict(src='tg2',a=[.55,.5,1.0],b=[.55,.35,1.12],label='तुंगनाथ',sub='उत्तराखंड • 3,680 मीटर',chips=[dict(t='सबसे ऊँचे शिव मंदिरों में एक',at='सबसे',size=56)])),
 (2,0,dict(src='tg4',a=[.42,.5,1.0],b=[.42,.5,1.0],tilt=5.5,at='पाँच',chips=[dict(t='ASI • 2023',at='पुरातत्व',**DK),dict(t='5–6° झुका',at='पाँच',size=84)],note='झुकाव दिखाने के लिए फोटो घुमाई गई है')),
 (3,0,dict(src='tg3',a=[.4,.5,1.1],b=[.4,.5,1.0],dark=.45,cta=[CTA,'जिसके साथ यहाँ ट्रेक करना है','जिसके']))],
'019-shore-temple':[(0,0,dict(src='sh1',a=[.35,.5,1.0],b=[.35,.4,1.15],hook=['2004 की सुनामी...','और निकला एक मंदिर?'],note='महाबलीपुरम के पास का समुद्र')),
 (1,0,dict(src='sh2',a=[.45,.6,1.0],b=[.42,.55,1.15],label='महाबलीपुरम',sub='तमिलनाडु • 2004',chips=[dict(t='ग्रेनाइट का टूटा मंदिर दिखा',at='ग्रेनाइट',size=56)],note='फोटो शोर मंदिर की है, निकले हुए अवशेषों की नहीं')),
 (2,0,dict(src='sh1',a=[.3,.4,1.15],b=[.45,.4,1.0],chips=[dict(t='कहते हैं: 7 मंदिर थे',at='सात'),dict(t='6 समुद्र में डूबे',at='छह',**DK)],note='महाबलीपुरम के पास का समुद्र')),
 (2,'किनारे',dict(src='sh4',a=[.72,.5,1.0],b=[.72,.45,1.12],label='बचा बस ये एक',sub='शोर मंदिर')),
 (3,0,dict(src='sh3',a=[.52,.5,1.0],b=[.52,.45,1.12],dark=.45,cta=[CTA,'जो सिर्फ़ बीच देखकर आया','महाबलीपुरम']))],
}
def main():
    os.makedirs('props',exist_ok=True); pub='remotion/public'
    for f in os.listdir('ph/img'): subprocess.run(['ffmpeg','-y','-loglevel','error','-i','ph/img/'+f,'-vf',"scale='min(2400,iw)':-2",'-q:v','3',f'{pub}/{f}'],check=True)
    for k in D:
        lines,dur,w=build(k); n=fr(dur); st=[]
        for li,wd,_ in D[k]: st.append(0 if not st else max(0,fr((lines[li][0][1] if wd==0 else at(lines[li],wd))-.05)))
        sc=[]
        for i,(li,wd,d) in enumerate(D[k]):
            d=json.loads(json.dumps(d)); f0=st[i]; d['from']=f0; d['dur']=(st[i+1] if i+1<len(st) else n)-f0
            if 'src' in d: d['src']+='.jpg'
            ln=[x for x in lines[li] if x[1]*FPS>=f0-3]
            R=lambda v:v if not isinstance(v,str) else max(0,fr(at(ln,v))-f0)
            if 'at' in d: d['at']=R(d['at'])
            for c in d.get('chips',[]): c['at']=R(c['at'])
            if 'count' in d: d['count']['at']=R(d['count']['at'])
            if 'cta' in d: d['cta'][2]=R(d['cta'][2])
            sc.append(d)
        caps=[]
        for l in lines:
            g=[]
            for j,x in enumerate(l):
                g.append(x); s=' '.join(y[0] for y in g)
                if j==len(l)-2 and len(l[-1][0])<=5 and not re.search(r'[.!?।,]$',x[0]): continue
                if len(s)>=11 or j==len(l)-1 or re.search(r'[.!?।,]$',x[0]) or len(s)+len(l[j+1][0])>15:
                    caps.append([re.sub(r'\.\.\.|[।,]','',s).strip(),g[0][1],g[-1][2]]); g=[]
        C=[dict(text=(' ' if i else '')+t,startMs=int(s*1000),endMs=int(max(e,s+.12)*1000),timestampMs=int(s*1000),confidence=1) for i,(t,s,e) in enumerate(caps)]
        cut=[x/FPS for x in st]; engine.make_audio(w,1,cut,dict(bpm=92+int(k[:3])%5*4,boom_at=.1))
        subprocess.run(['cp',f'{w}/mix.wav',f'{pub}/{k}.wav']); json.dump(dict(id=k,audio=f'{k}.wav',dur=n,caps=C,scenes=sc),open(f'props/{k}.json','w'),ensure_ascii=False,indent=1)
        print(k,round(dur,1),'s',st,[c['text'] for c in C][:50])
if __name__=='__main__': main()
