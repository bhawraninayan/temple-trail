import numpy as np, soundfile as sf, json, cv2
VO='/home/claude/reel5'; SR=24000; GAP=0.12
lines=json.load(open(f'{VO}/lines.json'))
parts=[np.concatenate([sf.read(f'{VO}/vo_{i}.wav')[0],np.zeros(int(GAP*SR))]) for i in range(len(lines))]
starts=np.cumsum([0]+[len(p)/SR for p in parts[:-1]])
vo=np.concatenate(parts); N=len(vo); t=np.arange(N)/SR; T=N/SR; rng=np.random.default_rng(1)
beat=np.zeros(N); spb=60/100
def add(buf,at,sig,g=1):
    i0=int(at*SR)
    if 0<=i0<N: buf[i0:i0+len(sig)]+=g*sig[:N-i0]
tt=np.arange(int(.5*SR))/SR
kick=np.sin(2*np.pi*(55+90*np.exp(-tt*30))*tt)*np.exp(-tt*9)
snap=rng.normal(0,1,len(tt))*np.exp(-tt*40)*.35
tabla=np.sin(2*np.pi*380*tt*(1+.15*np.exp(-tt*20)))*np.exp(-tt*14)*.5
b=0.6;k=0
while b<T:
    if k%4 in(0,2): add(beat,b,kick)
    if k%4==3: add(beat,b,snap)
    add(beat,b+spb/2,tabla,.6 if k%2 else .9); b+=spb;k+=1
drone=sum(a*np.sin(2*np.pi*69.3*h*t) for h,a in [(1,1),(2,.5),(3,.3)])
sfx=np.zeros(N)
nz=rng.normal(0,1,int(.4*SR)); ln=np.arange(len(nz))/SR
whoosh=cv2.GaussianBlur(nz.reshape(1,-1),(1,31),0).ravel()*np.sin(np.pi*ln/ln[-1])**2
for s in starts[1:]: add(sfx,s-.15,whoosh,.6)
tb=np.arange(int(1.5*SR))/SR
boom=np.sin(2*np.pi*(40+60*np.exp(-tb*8))*tb)*np.exp(-tb*2.5)+rng.normal(0,1,len(tb))*np.exp(-tb*25)*.3
add(sfx,0.55,boom,1.0)
# pops for counters/question
pp=np.sin(2*np.pi*900*tt[:2400])*np.exp(-tt[:2400]*60)
for at in [2.6, starts[5]+0.2, starts[5]+0.45, starts[5]+0.7, starts[6]+0.0, starts[6]+0.2, starts[6]+0.4]: add(sfx,at,pp,.5)
n=lambda x:x/max(1e-6,np.abs(x).max())
duck=1-.55*np.clip(cv2.GaussianBlur(np.abs(vo).reshape(1,-1),(1,4001),0).ravel()*25,0,1)
mix=n(vo)*.85+(n(beat)*.18+n(drone)*.05)*duck+n(sfx)*.22
mix*=np.minimum(1,(T-t)/.6)
mix=mix/max(1e-6,np.abs(mix).max())*0.95  # normalise, never clip
sf.write('/home/claude/reel5/mix.wav',mix,SR); print('audio ok',round(T,2))
