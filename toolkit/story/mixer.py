import numpy as np,sys,json,subprocess
from music_kit import bp,T,bell,SR
from scipy.io import wavfile
name=sys.argv[1];J=json.loads(subprocess.check_output(['node','-e',f"const F=require('./{name}.cjs');console.log(JSON.stringify({{TOT:F.TOT,sfx:F.sfx,duck:F.duck,dance:F.dance}}))"]))
rng=np.random.default_rng(4);D=J['TOT'];N=int(D*SR);fx=np.zeros(N+SR*2);nz=lambda n:rng.standard_normal(n);BP=.48775
def add(s,t,g=1):
    i=int(max(0,t)*SR);k=len(fx)-i
    if k>0:fx[i:i+len(s)]+=s[:k]*g
def tone(f0,f1,d):t=T(d);return np.sin(2*np.pi*np.cumsum(np.linspace(f0,f1,len(t)))/SR)
def pop(t,g=.22):a=T(.13);add(np.sin(2*np.pi*np.cumsum(900*np.exp(-a*28)+260)/SR)*np.exp(-a*38),t,g)
def swish(t,g=.12,d=.45):a=T(d);add(bp(nz(len(a)),700,3800)*np.sin(np.pi*a/d)**2,t-d/2,g)
def whoosh(t):swish(t,.22,.5);add(tone(300,900,.3)*np.sin(np.pi*T(.3)/.3),t-.1,.04)
def thud(t,g=.4):a=T(.25);add(np.sin(2*np.pi*np.cumsum(70+90*np.exp(-a*30))/SR)*np.exp(-a*16),t,g)
def boom(t,g=.7):a=T(1);add(np.sin(2*np.pi*np.cumsum(110*np.exp(-a*3)+38)/SR)*np.exp(-a*3.4),t,g)
def boing(t,g=.2,f=190):q=T(.6);add(np.sin(2*np.pi*np.cumsum(f+85*np.sin(2*np.pi*9*q)*np.exp(-q*5)+60*q)/SR)*np.exp(-q*5.5),t,g)
def ding(t,g=.14,up=0):
    for i,m in enumerate((79,84,88,91,96) if up else (84,88,91)):add(bell(m,1.0),t+i*.065,g)
def clap(t,g=.2):
    for o in(0,.011,.022):q=T(.12);add(bp(nz(len(q)),900,3200)*np.exp(-q*38),t+o,g)
def cheer(t):
    for j in range(26):clap(t+rng.random()*1.1,.05)
def crick(t,g=.03):
    for r in(0,.35):
        for k in range(3):q=T(.035);add(np.sin(2*np.pi*4300*q)*np.sin(np.pi*q/.035),t+r+k*.055,g)
def step(t):q=T(.09);add(bp(nz(len(q)),500,2200)*np.exp(-q*45),t,.12);thud(t,.16)
def step2(t,n):
    for k in range(int(n)):step(t+k*.235)
def run(t):
    for k in range(5):q=T(.06);add(bp(nz(len(q)),500,2400)*np.exp(-q*60),t+k*.1,.13);thud(t+k*.1,.13)
    swish(t+.25,.14,.5)
def clank(t,g=.3):
    for o,r in((0,1),(.24,.5),(.42,.25)):q=T(.7);add(sum(np.sin(2*np.pi*f*q)*np.exp(-q*k) for f,k in((523,7),(1187,9),(1933,12),(2741,15)))*.3,t+o,g*r)
def crash(t):boom(t,.8);clank(t,.22);q=T(.7);add(bp(nz(len(q)),400,5000)*np.exp(-q*6),t,.3)
def scratch(t,g=.4):q=T(.34);f=700+1500*np.abs(np.sin(2*np.pi*4.2*q));add((bp(nz(len(q)),500,2500)*.7+.5*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-q*5)*np.abs(np.sin(2*np.pi*4.2*q)),t,g)
def screech(t):q=T(.42);f=1900-900*q/.42+60*np.sin(2*np.pi*31*q);add((np.sin(2*np.pi*np.cumsum(f)/SR)*.35+bp(nz(len(q)),1200,4200)*.6)*np.sin(np.pi*np.minimum(1,q/.42+.12)),t,.22)
def suck(t):q=T(.55);add(bp(nz(len(q)),700,2600)*(q/.55)**1.6,t,.12)
def down(t):
    for m,o in((67,0),(63,.16),(58,.34)):q=T(.5);add(np.sin(2*np.pi*440*2**((m-69)/12)*q)*np.exp(-q*6),t+o,.14)
def fall(t,d=.32):add(tone(1500,330,d),t,.07)
def yawn(t):
    for m,o in((72,0),(69,.2),(65,.4),(60,.62)):add(bell(m,.8),t+o,.08)
def snore(t):
    q=T(.55);add(bp(nz(len(q)),180,520)*np.sin(np.pi*q/.55)**2,t,.10);q=T(.5);add(np.sin(2*np.pi*np.cumsum(np.linspace(900,1250,len(q)))/SR)*np.sin(np.pi*q/.5)**2,t+.65,.022)
def laugh(t,n=10):
    for k in range(int(n)):
        add(bell([84,81,84,81,88,84,81,84,81,77,84,81][k%12],.3),t+k*.115,.07)
        if k%3==0:pop(t+k*.115,.11)
def munch(t,n=6):
    for k in range(int(n)):q=T(.09);add(bp(nz(len(q)),1200,5200)*np.exp(-q*38),t+k*.286,.16);q=T(.05);add(bp(nz(len(q)),2500,7000)*np.exp(-q*70),t+k*.286+.06,.10)
def magic(t):
    for i,m in enumerate((84,86,88,91,93,96)):add(bell(m,.7),t+i*.045,.07)
def drum(t,d=1):
    for k in range(int(d/.042)):q=T(.05);add(bp(nz(len(q)),180,2400)*np.exp(-q*60),t+k*.042,.05+.13*k*.042/d)
def whistle(t):add(tone(900,1500,.2),t,.05);add(tone(1500,1100,.22),t+.2,.05)
def fire(t):add(tone(500,1300,.35)*np.linspace(1,.2,len(T(.35))),t-.35,.03);boom(t,.22);q=T(.8);add(bp(nz(len(q)),3000,9000)*np.exp(-q*5)*(rng.random(len(q))>.6),t+.04,.09)
def clop(t,n=4,sp=.16):
    for k in range(int(n)):
        for o,f in((0,820),(sp*.45,640)):q=T(.09);add((np.sin(2*np.pi*f*q)+.5*np.sin(2*np.pi*f*1.52*q))*np.exp(-q*70),t+k*sp*1.35+o,.16)
def tip(t,n):
    for k in range(int(n)):add(bell([72,75][k%2],.25),t+k*.2,.06);q=T(.05);add(bp(nz(len(q)),600,2000)*np.exp(-q*70),t+k*.2,.05)
def low(t):
    for m,o in((43,0),(42,.35)):q=T(.9);add(np.sin(2*np.pi*440*2**((m-69)/12)*q)*np.exp(-q*3)*np.minimum(1,q/.02),t+o,.22)
def alarm(t):
    for k in range(3):
        add(bell(81,.4),t+k*.36,.12);add(bell(76,.4),t+k*.36+.18,.12)
def floor(t):add(bell(76,.9),t,.13);add(bell(72,.9),t+.16,.10);q=T(.05);add(bp(nz(len(q)),1500,5000)*np.exp(-q*80),t,.12)
def heart(t,n):
    for k in range(int(n)):thud(t+k*.49,.34);thud(t+k*.49+.15,.2)
def siren(t,d=1.6,g=.07):
    q=T(d);f=np.where((q*2.6%1)<.5,760,570);e=np.minimum(1,np.minimum(q/.05,(d-q)/.15));p=2*np.pi*np.cumsum(np.convolve(f,np.ones(900)/900,'same'))/SR;add((np.sin(p)+.3*np.sin(2*p)+.12*np.sin(3*p))*e,t,g)
def gavel(t,n=2):
    for k in range(int(n)):thud(t+k*.24,.7);q=T(.1);add((bp(nz(len(q)),500,2600)+.8*np.sin(2*np.pi*430*q))*np.exp(-q*48),t+k*.24,.3)
def click(t):
    for o in(0,.09):q=T(.05);add((bp(nz(len(q)),2500,8000)+.6*np.sin(2*np.pi*2600*q))*np.exp(-q*85),t+o,.3)
def tick(t,n):
    for k in range(int(n)):q=T(.04);add(np.sin(2*np.pi*(1900 if k%2 else 1500)*q)*np.exp(-q*120),t+k,.14)
def flash(t):q=T(.25);add(bp(nz(len(q)),2000,9000)*np.exp(-q*22),t,.25);add(tone(2500,5200,.3)*np.exp(-T(.3)*6),t+.05,.02)
for e in J['sfx']:globals()[e[0]](*e[1:])
b0=np.load('bed.npy').astype(float);n=np.arange(N);Jp=int(32*.9755*SR);Xx=int(39*SR);b=np.where(n<Xx,b0[np.minimum(n,len(b0)-1)],b0[np.clip(n-Jp,0,len(b0)-1)])
w=int(.03*SR);u=np.linspace(0,1,w);b[Xx-w:Xx]=b0[Xx-w:Xx]*(1-u)+b0[Xx-w-Jp:Xx-Jp]*u
for a,z in J['dance']:
    k=int(np.ceil(a/BP-.01));boom(k*BP,.45);ding(k*BP+.02,.1,1)
    j=0
    while k*BP<z-.1:
        t=k*BP;thud(t,.5 if k%2==0 else .22)
        if k%2:clap(t,.18)
        q=T(.04);add(bp(nz(len(q)),6000,11000)*np.exp(-q*90),t+BP/2,.07)
        add(bell([72,76,79,84,81,79,76,79][j%8],.5),t,.055);add(bell([76,79,84,88,84,81,79,84][j%8],.4),t+BP/2,.04);k+=1;j+=1
g=np.interp(n/SR,[p[0] for p in J['duck']],[p[1] for p in J['duck']])
mix=np.tanh((b*g*.62+fx[:N])*1.05);mix/=np.abs(mix).max()*1.15
Rr=mix.copy();d=int(.012*SR);Rr[d:]=.8*mix[d:]+.2*mix[:-d]
wavfile.write(name+'.wav',SR,(np.stack([mix,Rr],1)*32767).astype(np.int16));print(name,D)
