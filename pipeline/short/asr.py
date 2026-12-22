import json,re,glob,difflib,os,librosa
from faster_whisper import WhisperModel
S=json.load(open('scripts.json')); w=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=2)
norm=lambda s:re.sub(r'[^\u0900-\u097F0-9]','',s).replace('़','').replace('ँ','ं')
R=json.load(open('asr.json')) if os.path.exists('asr.json') else {}
for f in sorted(f for f in glob.glob('takes/0[23]*.wav')):
    if f in R: continue
    a,_=librosa.load(f,sr=16000); seg,_=w.transcribe(a,language='hi',word_timestamps=True,beam_size=4,condition_on_previous_text=False)
    W=[[x.word.strip(),round(x.start,2),round(x.end,2)] for s in seg for x in s.words]; h=' '.join(x[0] for x in W)
    q=1
    if 'takes' in f:
        k,i,t=re.match(r'takes/(.+)_(\d)_(\d+)\.wav',f).groups(); q=difflib.SequenceMatcher(None,norm(S[k]['lines'][int(i)][0]),norm(h)).ratio()
    R[f]=dict(q=round(q,3),dur=round(len(a)/16000,2),h=h,W=W); print(f,R[f]['q'],R[f]['dur'],h,flush=True)
    json.dump(R,open('asr.json','w'),ensure_ascii=False)
print('ALLDONE')
