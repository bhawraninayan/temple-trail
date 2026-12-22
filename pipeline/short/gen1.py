import json,os,sys,torch,soundfile as sf,numpy as np
torch.set_num_threads(2)
S=json.load(open('scripts.json'))
_l=torch.load; torch.load=lambda *a,**k:_l(*a,**{**k,'map_location':'cpu'})
from chatterbox.mtl_tts import ChatterboxMultilingualTTS as M
m=M.from_pretrained(device=torch.device('cpu'))
for take in range(int(sys.argv[1]),int(sys.argv[2])):
  for k,r in S.items():
    if len(sys.argv)>3 and k not in sys.argv[3:]: continue
    for i,(t,ex) in enumerate(r['lines']):
        f=f'takes/{k}_{i}_{take}.wav'
        if os.path.exists(f): continue
        torch.manual_seed(100*take+i)
        a=m.generate(t,language_id='hi',audio_prompt_path=f"ref_{r['ref']}.wav",exaggeration=ex,cfg_weight=0.4).squeeze().numpy()
        sf.write(f,a,m.sr); print('OK',f,round(len(a)/m.sr,1),flush=True)
print('ALLDONE',flush=True)
