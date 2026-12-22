import json,os,torch,soundfile as sf,difflib,re,numpy as np
torch.set_num_threads(2)
S=json.load(open('scripts.json')); os.makedirs('out',exist_ok=True)
from kokoro import KPipeline
p=KPipeline(lang_code='h')
for v in ['hm_omega','hf_alpha','hm_psi','hf_beta']:
    a=np.concatenate([x[2] for x in p('क्या आप जानते हैं? इस पुराने मंदिर की कहानी बहुत अनोखी है! सदियों से लोग यहाँ आते हैं, और आज भी इसका रहस्य सबको हैरान कर देता है।',voice=v,speed=1.0)])
    sf.write(f'ref_{v}.wav',a,24000)
_l=torch.load; torch.load=lambda *a,**k:_l(*a,**{**k,'map_location':'cpu'})
from chatterbox.mtl_tts import ChatterboxMultilingualTTS as M
from faster_whisper import WhisperModel
m=M.from_pretrained(device=torch.device('cpu')); w=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8')
norm=lambda s:re.sub(r'[^\u0900-\u097F0-9]','',s).replace('़','').replace('ँ','ं')
for k,r in S.items():
    for i,(t,ex) in enumerate(r['lines']):
        best=None
        for take in range(3):
            torch.manual_seed(100*take+i)
            a=m.generate(t,language_id='hi',audio_prompt_path=f"ref_{r['ref']}.wav",exaggeration=ex,cfg_weight=0.4).squeeze().numpy()
            f='tmp.wav'; sf.write(f,a,m.sr)
            import librosa
            seg,_=w.transcribe(librosa.resample(a,orig_sr=m.sr,target_sr=16000),language='hi',word_timestamps=True,beam_size=3); W=[(x.word,x.start,x.end) for s in seg for x in s.words]
            h=''.join(x[0] for x in W); q=difflib.SequenceMatcher(None,norm(t),norm(h)).ratio()
            if best is None or q>best[0]: best=(q,h,W,a)
            if q>0.9: break
        sf.write(f'out/{k}_{i}.wav',best[3],m.sr); json.dump(best[2],open(f'out/{k}_{i}.json','w'),ensure_ascii=False)
        print(k,i,round(best[0],2),round(len(best[3])/m.sr,1),best[1],flush=True)
print('ALLDONE')
