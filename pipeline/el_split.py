"""Split one ElevenLabs narration (lines separated by [long pause]) into vo_<i>.wav per line.
usage: python3 el_split.py <work_dir> <audio.mp3>
work_dir/lines.json must have "t" (spoken text, no tags) for each line, in order.
"""
import sys, json, subprocess
import numpy as np, soundfile as sf

SR = 24000
work, src = sys.argv[1], sys.argv[2]
lines = json.load(open(f'{work}/lines.json'))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).copy()
hop = int(0.02 * SR)
rms = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, 'same'))[::hop]
thr = max(rms.max() * 0.03, 1e-4)
sil = rms < thr
runs = []; i = 0
while i < len(sil):
    if sil[i]:
        j = i
        while j < len(sil) and sil[j]: j += 1
        if (j - i) * 0.02 >= 0.28: runs.append(((i + j) / 2 * 0.02, (j - i) * 0.02, i * 0.02, j * 0.02))
        i = j
    else: i += 1
speech = np.where(~sil)[0]; t0 = speech[0] * 0.02; t1 = speech[-1] * 0.02
w = np.array([len(l['t'].replace(' ', '')) for l in lines], float); cum = np.cumsum(w)[:-1] / w.sum()
expect = t0 + cum * (t1 - t0)
cuts = []; used = set(); last = 0
for e in expect:
    cand = [(abs(r[0] - e) - 0.15 * r[1], k) for k, r in enumerate(runs) if k not in used and r[0] > last]
    if not cand: sys.exit('could not split: not enough pauses')
    _, k = min(cand); used.add(k); cuts.append(runs[k]); last = runs[k][0]
bounds = [t0 - 0.05] + [c[0] for c in cuts] + [t1 + 0.3]
for i in range(len(lines)):
    s, e = bounds[i], bounds[i + 1]
    seg = a[int(max(0, s) * SR):int(e * SR)]
    nz = np.where(np.abs(seg) > thr)[0]
    if len(nz): seg = seg[max(0, nz[0] - int(.08 * SR)):nz[-1] + int(.15 * SR)]
    sf.write(f'{work}/vo_{i}.wav', seg, SR)
    print(i, round(len(seg) / SR, 2), lines[i]['t'][:30])
