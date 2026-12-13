"""Cut narration into vo_<i>.wav at given line start times (from ElevenLabs word timestamps).
usage: python3 el_cut.py <work> <audio> <start0,start1,...> <end>"""
import sys, subprocess, numpy as np, soundfile as sf
SR=24000; work, src = sys.argv[1], sys.argv[2]
st=[float(x) for x in sys.argv[3].split(',')]; end=float(sys.argv[4])
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
a=np.frombuffer(raw,np.float32).copy()
b=st+[end+0.25]
for i in range(len(st)):
    s=max(0,b[i]-0.06); e=b[i+1]-0.04
    seg=a[int(s*SR):int(e*SR)]
    thr=np.abs(a).max()*0.03; nz=np.where(np.abs(seg)>thr)[0]
    if len(nz): seg=seg[:nz[-1]+int(.18*SR)]
    sf.write(f'{work}/vo_{i}.wav',seg,SR); print(i,round(len(seg)/SR,2))
