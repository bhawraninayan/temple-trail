import time, sys, torch, soundfile as sf, torchaudio
def _load(path, *a, **k):
    w, sr = sf.read(path, dtype='float32', always_2d=True); return torch.from_numpy(w.T.copy()), sr
torchaudio.load = _load
from huggingface_hub import hf_hub_download
ck = hf_hub_download('SPRINGLab/F5-Hindi-24KHz', 'model_2500000.safetensors'); vo = hf_hub_download('SPRINGLab/F5-Hindi-24KHz', 'vocab.txt')
from f5_tts.api import F5TTS
t = time.time(); m = F5TTS(model='F5TTS_Small', ckpt_file=ck, vocab_file=vo, device='cpu'); print('T load', round(time.time() - t, 1), flush=True)
ref, reftxt, gen, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
t = time.time()
wav, sr, _ = m.infer(ref_file=ref, ref_text=reftxt, gen_text=gen, file_wave=out, nfe_step=24, remove_silence=False)
print('T gen', round(time.time() - t, 1), round(len(wav) / sr, 2), flush=True)
