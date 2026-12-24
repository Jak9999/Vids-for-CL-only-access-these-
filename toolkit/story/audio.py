
import numpy as np
from music_kit import bp,T,bell,SR
from scipy.io import wavfile
rng=np.random.default_rng(4);D=50.0;N=int(D*SR);fx=np.zeros(N+SR*2);nz=lambda n:rng.standard_normal(n)
BP=.48775;DN=86*BP
def add(s,t,g=1):
    i=int(max(0,t)*SR);k=len(fx)-i
    if k>0:fx[i:i+len(s)]+=s[:k]*g
def tone(f0,f1,d):t=T(d);return np.sin(2*np.pi*np.cumsum(np.linspace(f0,f1,len(t)))/SR)
def pop(t,g=.22):a=T(.13);add(np.sin(2*np.pi*np.cumsum(900*np.exp(-a*28)+260)/SR)*np.exp(-a*38),t,g)
def swish(t,g=.12,d=.45):a=T(d);add(bp(nz(len(a)),700,3800)*np.sin(np.pi*a/d)**2,t-d/2,g)
def thud(t,g=.4):a=T(.25);add(np.sin(2*np.pi*np.cumsum(70+90*np.exp(-a*30))/SR)*np.exp(-a*16),t,g)
def boom(t,g=.7):a=T(1);add(np.sin(2*np.pi*np.cumsum(110*np.exp(-a*3)+38)/SR)*np.exp(-a*3.4),t,g)
def boing(t,g=.22,f=190):q=T(.6);add(np.sin(2*np.pi*np.cumsum(f+85*np.sin(2*np.pi*9*q)*np.exp(-q*5)+60*q)/SR)*np.exp(-q*5.5),t,g)
def ding(t,g=.14,ms=(84,88,91),st=.07):
    for i,m in enumerate(ms):add(bell(m,1.0),t+i*st,g)
def clap(t,g=.2):
    for o in(0,.011,.022):q=T(.12);add(bp(nz(len(q)),900,3200)*np.exp(-q*38),t+o,g)
def sleigh(t,g=.06):
    q=T(.16);add((bp(nz(len(q)),6500,12000)*.6+.25*(np.sin(2*np.pi*5230*q)+np.sin(2*np.pi*6410*q)+np.sin(2*np.pi*7370*q)))*np.minimum(1,q/.006)*np.exp(-q*24),t,g)
def crick(t,g=.03):
    for k in range(3):q=T(.035);add(np.sin(2*np.pi*4300*q)*np.sin(np.pi*q/.035),t+k*.055,g)
def step(t):q=T(.09);add(bp(nz(len(q)),500,2200)*np.exp(-q*45),t,.12);thud(t,.16)
# the same little jingle every time Leo gives his one answer: it becomes part of the joke
def same(t,k):pop(t,.2);ding(t+.05,.13,(76,79,84),.085);step(t+.34);boing(t+.75,.05+.012*k,260-20*k)
ding(.05,.12,(76,79,84),.085);pop(2.07,.13);swish(2.0,.05,.3)
for k,t in enumerate((3.62,6.82,10.28,13.03)):same(t,k+1);swish(t-.02,.07,.25)
for t in(5.0,8.5,11.8):swish(t+.02,.24,.42)
pop(5.32,.13);pop(8.87,.13);pop(12.12,.12)
crick(4.5);crick(7.85);crick(11.2)
swish(14.3,.17,.6);boing(14.55,.16,260);pop(14.77,.13);swish(17.1,.05,.5);pop(17.77,.10);crick(18.5)
for m,o in((67,0),(63,.16),(58,.34)):q=T(.5);add(np.sin(2*np.pi*440*2**((m-69)/12)*q)*np.exp(-q*6),18.97+o,.16)
swish(18.97,.1,.25);thud(19.1,.3);swish(20.3,.17,.6);pop(20.57,.13)
for i,w in enumerate((22.5,25.55,28.6,31.65)):
    pop(w+.02,.15);L=w+.75;pop(w+.57,.08);swish(L-.02,.08,.3);q=T(.2);add(tone(260,520,.2)*np.sin(np.pi*q/.2),L-.1,.05)
    base=[72,74,76,79][i]
    for j,o in enumerate((0,4,7,12,16)):
        add(bell(base+o,.9),L+j*.065,.10)
    for j in range(6):sleigh(L+j*.07,.045)
    step(L+.34)
swish(35.0,.17,.6);add(tone(1500,300,.42),35.32,.07);boom(35.75,.85);q=T(.5);add(bp(nz(len(q)),200,1500)*np.exp(-q*9),35.75,.35)
for j in range(5):sleigh(35.8+j*.09,.07)
pop(36.12,.13)
for j in range(3):pop(38.12+j*.28,.12)
q=T(.55);add(bp(nz(len(q)),700,2600)*(q/.55)**1.6,38.72,.13)
boom(39.3,.4);pop(39.32,.25);ding(39.44,.17,(79,84,88,91,96),.06)
for j in range(10):sleigh(39.45+j*.09,.05)
step(39.72);clap(40.1,.1);clap(40.35,.1);clap(40.6,.1);pop(40.07,.1)
swish(41.55,.17,.6);boom(DN,.6);ding(DN+.02,.14,(84,88,91,96),.05)
for d in(.05,.15,.2,.25):pop(DN+.13+d,.12)
for k in range(17):
    t=DN+k*BP
    if t>49.4:break
    thud(t,.5 if k%2==0 else .22)
    if k%2:clap(t,.18)
    for h in(0,.5):sleigh(t+h*BP,.085 if h==0 else .06)
    add(bell([72,76,79,84,81,79,76,79][k%8],.5),t,.055);add(bell([76,79,84,88,84,81,79,84][k%8],.4),t+BP/2,.04)
pop(45.47,.13);pop(45.62,.13);pop(46.32,.12)
for k in range(int(14/BP)):sleigh(k*BP,.018)
b0=np.load('bed.npy').astype(float);n=np.arange(N);J=int(32*.9755*SR);X=int(39*SR);b=np.where(n<X,b0[np.minimum(n,len(b0)-1)],b0[np.clip(n-J,0,len(b0)-1)])
w=int(.03*SR);u=np.linspace(0,1,w);b[X-w:X]=b0[X-w:X]*(1-u)+b0[X-w-J:X-J]*u
g=np.interp(n/SR,[0,4.3,4.4,4.9,5.0,7.6,7.7,8.3,8.5,11,11.1,11.6,11.8,14.3,17.0,17.2,18.9,19,20.2,20.6,35.2,35.7,35.8,36.6,37.8,38,39.2,39.35,41.5,DN,49.2,50],
 [.8,.8,.2,.2,.8,.8,.2,.2,.8,.8,.2,.2,.8,.7,.6,.15,.1,0,.05,.8,.8,.3,.1,.7,.6,.05,.03,.8,.7,1,1,0])
mix=np.tanh((b*g*.62+fx[:N])*1.05);mix/=np.abs(mix).max()*1.15
Rr=mix.copy();d=int(.012*SR);Rr[d:]=.8*mix[d:]+.2*mix[:-d]
wavfile.write('xmas.wav',SR,(np.stack([mix,Rr],1)*32767).astype(np.int16))
