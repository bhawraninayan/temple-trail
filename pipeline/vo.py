import sys, types, json, importlib.machinery as im
mod=types.ModuleType('spacy'); mod.__spec__=im.ModuleSpec('spacy',None); sys.modules['spacy']=mod
import numpy as np, soundfile as sf
from kokoro import KPipeline
lines=json.load(open(sys.argv[1])); voice=sys.argv[2]; speed=float(sys.argv[3])
p=KPipeline(lang_code='h')
for i,l in enumerate(lines):
    w=np.concatenate([a for _,_,a in p(l['t'],voice=voice,speed=speed)])
    # trim silence
    nz=np.where(np.abs(w)>0.01)[0]; w=w[max(0,nz[0]-1200):nz[-1]+2400]
    sf.write(f'vo_{i}.wav',w,24000); print(i,round(len(w)/24000,2),flush=True)
