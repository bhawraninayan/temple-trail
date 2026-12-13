"""Expressive Hindi voiceover from Kokoro.
lines.json: each line has "parts": [{"t": text, "s": style, "p": pause_after_seconds}]
styles: normal | surprise | whisper | slow | excited
Writes vo_<i>.wav (24 kHz) and sets line["t"] to the joined text (for captions).
usage: python3 vo2.py lines.json [voice]
"""
import sys, json, types, importlib.machinery as im
mod = types.ModuleType('spacy'); mod.__spec__ = im.ModuleSpec('spacy', None); sys.modules['spacy'] = mod
import numpy as np, soundfile as sf, librosa
from kokoro import KPipeline

SR = 24000
STYLE = {  # speed, semitones (unused: pitch-shifting distorts), gain
    'normal':   (1.10, 0.0, 0.90),
    'surprise': (1.22, 0.0, 1.00),
    'excited':  (1.25, 0.0, 1.00),
    'slow':     (0.90, 0.0, 0.85),
    'whisper':  (0.94, 0.0, 0.55),
}
rng = np.random.default_rng(0)

def trim(w):
    nz = np.where(np.abs(w) > 0.01)[0]
    return w[max(0, nz[0] - 600):nz[-1] + 1200] if len(nz) else w

def whisperize(w):
    # keep the spectral envelope, throw away pitch: magnitude with random phase
    S = librosa.stft(w, n_fft=1024, hop_length=256)
    mag = np.abs(S)
    mag = np.maximum(mag, 0) ** 1.0
    ph = np.exp(1j * rng.uniform(-np.pi, np.pi, mag.shape))
    y = librosa.istft(mag * ph, hop_length=256, length=len(w))
    # breathy high-shelf + a little of the dry voice for intelligibility
    hp = librosa.effects.preemphasis(y, coef=0.6)
    out = 0.85 * hp / (np.abs(hp).max() + 1e-9) + 0.12 * w / (np.abs(w).max() + 1e-9)
    return out

def soft(w):
    # quiet, close and dark: gentle low-pass, no phase tricks (they distort)
    S = librosa.stft(w, n_fft=1024, hop_length=256)
    f = np.linspace(0, SR / 2, S.shape[0])[:, None]
    S = S * (1 / (1 + (f / 3500) ** 2))
    return librosa.istft(S, hop_length=256, length=len(w))

def rise(w, semis=1.5):
    # pitch glide up over the last 40% (surprised question shape)
    n = len(w); k = int(n * 0.6)
    tail = librosa.effects.pitch_shift(w[k:], sr=SR, n_steps=semis)
    xf = min(1200, len(tail))
    head = w[:k].copy()
    out = np.concatenate([head, tail])
    if xf > 0 and k > xf:
        ramp = np.linspace(0, 1, xf)
        out[k:k + xf] = w[k:k + xf] * (1 - ramp) + tail[:xf] * ramp
    return out

def main():
    path = sys.argv[1]; voice = sys.argv[2] if len(sys.argv) > 2 else 'hm_omega'
    lines = json.load(open(path)); p = KPipeline(lang_code='h')
    for i, l in enumerate(lines):
        parts = l.get('parts') or [{'t': l['t'], 's': 'normal', 'p': 0}]
        segs = []
        for part in parts:
            sp, st, g = STYLE[part.get('s', 'normal')]
            w = trim(np.concatenate([a for _, _, a in p(part['t'], voice=voice, speed=sp)]))
            if st: w = librosa.effects.pitch_shift(w, sr=SR, n_steps=st)
            if part.get('s') == 'whisper': w = soft(w)
            w = w / (np.abs(w).max() + 1e-9) * 0.9 * g
            segs.append(w); segs.append(np.zeros(int(SR * part.get('p', 0.12))))
        out = np.concatenate(segs)
        sf.write(path.rsplit('/', 1)[0] + f'/vo_{i}.wav' if '/' in path else f'vo_{i}.wav', out, SR)
        l['t'] = ' '.join(pt['t'] for pt in parts)
        print(i, round(len(out) / SR, 2), flush=True)
    json.dump(lines, open(path, 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__': main()
