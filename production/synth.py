"""Offline stereo instruments and mix engine for the Nano films. All audio is synthesised here."""
from pathlib import Path
from functools import lru_cache
from math import pi,cos,sin,tau
import math,random,json
import numpy as np
from scipy import signal as sg, ndimage as nd
import pyloudnorm as pyln
import soundfile as sf
ROOT=Path(__file__).resolve().parents[1]
RATE=48000
LENGTH=60
N=RATE*LENGTH
NAMES=['','codex-got-hands','my-room-has-physics','the-invisible-table','rgb-speedrun','works-on-my-seed']
TRACKS=['','Two Hands','Sun Patch','Night Vision','Quarter Drop','One Tick']
TEMPOS=[0,120,100,140,150,128]
def hz(m):return 440*2**((m-69)/12)
def clock(s):return np.arange(max(1,round(s*RATE)),dtype=np.float64)/RATE
def norm(x,peak=1):return x*(peak/max(1e-9,np.max(abs(x))))
def db(x):return 20*np.log10(max(1e-10,float(x)))
def filt(sig,hz,kind='lowpass',order=2):
    b=sg.butter(order,hz,btype=kind,fs=RATE,output='sos')
    return sg.sosfilt(b,sig,axis=0)
def window(t,a=.002,r=.006):
    def fade(x):return .5-.5*np.cos(np.minimum(1,x)*pi)
    return fade(t/a)*fade((t[-1]-t)/r)
def gate(t,on,length,release=.085,decay=4,sustain=.2):
    return np.minimum(1,t/on)*(sustain+(1-sustain)*np.exp(-decay*t))*np.exp(-np.maximum(0,t-length)*4/release)*window(t,.0006,.003)
def cycles(f,t,change=0,d=.025,drift=0):
    return f*t+change*d*(1-np.exp(-t/d))+drift*np.sin(t*tau*5.321)
def blep(u,dt):
    a=np.maximum(0,1-u/dt)
    b=np.maximum(0,1-(1-u)/dt)
    return -a*a+b*b
def saw(ph,f):
    u=ph%1
    return 2*u-1-blep(u,f/RATE)
def pulse(ph,f,pw=.43):
    u=ph%1
    return np.where(u<pw,1.,-1.)+blep(u,f/RATE)-blep((u-pw)%1,f/RATE)
def tri(ph):return 2/np.pi*np.arcsin(np.sin(tau*ph))
def wrap(x,d):return np.tanh(x*d)/np.tanh(d)
def white(t,seed):
    return np.random.default_rng(int(seed)%2**31).standard_normal(t.shape)
@lru_cache(maxsize=768)
def pitched(kind,midi,msec):
    length=msec*.001
    f=hz(midi)
    release=dict(pad=.585,strings=.45,glass=.45,marimba=.27,keys=.53,bell=.49,choir=.52,pluck=.25,mallet=.235).get(kind,.078)
    t=clock(length+release)
    p=tau*f*t
    if kind in ('spring','picked','reese','arcsub','round'):
        # A short pitch transient and an independently articulated octave keep the riff clear on small speakers.
        u=cycles(f,t,.12*f,.033)
        p=tau*u
        sub=np.sin(p)
        if kind=='spring':
            x=1.15*sub+.48*np.sin(2*p+.34*np.sin(p*2))+.46*np.sin(3*p)*np.exp(-9*t)+.19*np.sin(5*p)*np.exp(-18*t)
            x=wrap(x,1.62)
        elif kind=='picked':
            x=sub+.45*np.sin(2*p+.14)+.32*np.sin(3*p)*np.exp(-5.5*t)+.27*np.sin(5*p)*np.exp(-10*t)
            x+=.19*np.sin(6*p+.14*np.sin(p))*np.exp(-16*t)+.081*filt(white(t,midi+1748),(380,2900),'bandpass')*np.exp(-48*t)
            x=wrap(x,1.32)
        elif kind=='reese':
            x=1.03*sub+.46*np.sin(p*2+1.41*np.sin(p*.998)*np.exp(-2.6*t))
            x+=filt(.52*saw(u*2.013,f*2)+.56*saw(u*1.988+.04,f*2),575)
            x=wrap(x,1.86)
        elif kind=='arcsub':
            x=sub+.37*tri(2*u+.12)+.26*filt(pulse(u, f,.34),1040)+.21*np.sin(4*p)*np.exp(-18*t)
            x=wrap(x,1.16)
        else:
            x=wrap(1.08*sub+.59*np.sin(p*2+.46*np.sin(p))+.28*np.sin(p*3+.19)*np.exp(-6.9*t),1.37)
        x*=gate(t,.0034,length,release,6,.52 if kind in ('picked','arcsub') else .76)
    elif kind in ('glass','bell','marimba','keys','mallet'):
        a,b,c,k={
            'glass':(2.001,4.007,5.032,.82),'bell':(2.762,4.048,6.092,1.18),
            'marimba':(3.995,5.996,9.193,.46),'keys':(.9968,2.002,7.013,.48),
            'mallet':(2.006,3.012,4.019,.58)}[kind]
        x=np.sin(p+k*np.sin(p*2.002)*np.exp(-8.5*t))
        x+=.269*np.sin(p*a)*np.exp(-4.98*t)+.148*np.sin(p*b)*np.exp(-9.84*t)+.088*np.sin(p*c)*np.exp(-16.32*t)
        if kind=='keys':
            x+=.36*np.sin(1.003*p+.521*np.sin(.991*p)*np.exp(-3.9*t))+.19*np.sin(3.0*p)*np.exp(-7.8*t)
            x=wrap(x,.91)
        else:x+=.026*filt(white(t,20003+midi),(750,5600),'bandpass')*np.exp(-112*t)
        x*=gate(t,.002 if kind!='keys' else .007,length,release,dict(keys=2.8,marimba=10.4,mallet=9.2).get(kind,6.87),.13)
    elif kind in ('pad','strings','choir'):
        # A slowly beating cluster with independent non-integer oscillators.
        x=0
        for i,d in enumerate((-.013,-.0043,.0,.0061,.0101)):
            phase=tau*f*t*(1+d)+.07*np.sin((i+2)*t*2.16+i)+i*.127
            y=np.sin(phase)+.29*np.sin(phase*2+i*.42)+.17*np.sin(phase*3+.38)
            if kind=='strings':y+=.169*np.sin(phase*4-.42)+.09*np.sin(phase*7+.02)
            if kind=='choir':y+=.275*np.sin(phase*3)*np.cos(phase*.996)+.127*np.sin(phase*5)
            x+=y*(.89+.11*np.cos(t*6+i*1.78))
        x=filt(x,2900 if kind=='strings' else 1914)
        x*=gate(t,min(length*.45,.128),length,release,1.56,.738)*(.928+.072*np.sin(t*10))
    elif kind in ('pluck','wire','acid','chime'):
        u=cycles(f,t,.026*f,.013,.002)
        a=tau*u
        colour={'pluck':.79,'wire':1.53,'acid':2.123,'chime':1.14}[kind]
        x=np.sin(a+colour*np.exp(-11.3*t)*np.sin(a*(2 if kind!='acid' else 1)))
        x+=.47*np.sin(a*2.0036)*np.exp(-6.2*t)+.31*np.sin(a*3)*np.exp(-11.1*t)+.19*np.sin(a*4.003)*np.exp(-21*t)
        if kind=='acid':
            x+=.49*saw(u,f)*np.exp(-5.9*t)+.39*np.sin(5.14*a)*np.exp(-13*t);x=wrap(x,1.36)
        if kind=='wire':x+=.16*pulse(u,f,.294)*np.exp(-7.3*t)
        x=filt(x,5300)
        x*=gate(t,.0023,length,release,8.64 if kind!='chime' else 6.0,.18)
    elif kind in ('pulse','pixel','arcade','lead','brass','chord','velvet'):
        u=cycles(f,t,.11*f if kind=='pixel' else -.045*f,.013,.039 if kind in ('lead','velvet') else .0)
        if kind in ('pulse','pixel','arcade'):
            pw={'pulse':.51,'pixel':.233,'arcade':.37}[kind]
            x=.62*pulse(u,f,pw)+.449*tri(u+.071)+.137*np.sin(tau*2*u)
            if kind=='arcade':x+=.26*pulse(1.004*u,f,.6)+.181*tri(2*u)
            if kind=='pixel':x+=.19*pulse(1.999*u,f*2,.31)*np.exp(-13*t)
            x=filt(x,6490 if kind=='pixel' else 4010)
        else:
            x=.47*saw(u,f)+.39*saw(u*1.007+.016,f)+.31*saw(u*.993+.23,f)+.301*np.sin(u*tau+.16)
            if kind=='velvet':x=.63*x+.54*np.sin(tau*u-.342)+.38*np.sin(tau*u*1.995)
            if kind=='brass':x+=.172*pulse(2*u,f*2,.49)
            x=filt(wrap(x,1.14),{'chord':1980,'lead':3444,'brass':2976,'velvet':2705}[kind])
        x*=gate(t,{'brass':.013,'chord':.015,'velvet':.009}.get(kind,.0027),length,release,7.9,.43 if kind in ('pixel','pulse','chord') else .67)
    else:raise KeyError(kind)
    return norm(x).astype('float32')

@lru_cache(maxsize=200)
def drum(episode,kind,take):
    gen=5000*episode+take*113+sum(ord(c) for c in kind)
    rng=np.random.default_rng(gen)
    tune=[0,51.93,55,43.654,55,49.0][episode]
    if kind=='kick':
        t=clock([0,.409,.382,.52,.314,.432][episode])
        u=cycles(tune,t,139,.025)+1.44*(1-np.exp(-t/.0023))
        core=np.sin(tau*u-.1)+.174*np.sin(2*tau*u)*np.exp(-18*t)
        body=wrap(core,1.72 if episode!=2 else 1.26)*np.exp(-t*(6.8 if episode!=3 else 5.8))
        click=filt(white(t,gen+2),(1800,7128),'bandpass')*np.exp(-t*212)
        x=(body+.16*click)*window(t,.00022,.055)
    elif kind in ('clap','snare','rim','snap'):
        t=clock(.414)
        f=[0,192,202,171,214,188][episode]*(.989+rng.random()*.022)
        p=tau*cycles(f,t,112,.011)
        skin=(np.sin(p)+.367*np.sin(p*1.862)*np.exp(-t*9))*np.exp(-t*24)
        air=filt(white(t,gen),(978,11100),'bandpass')
        grain=filt(white(t,gen+1),(660,3270),'bandpass')
        if kind=='snare':
            x=.82*skin+.42*air*np.exp(-t*18)+.29*grain*np.exp(-t*14)
        if kind=='clap':
            train=0
            for s in (0,.0069,.0148,.0247):
                train+=np.exp(-np.maximum(t-s,0)*(152 if s<.02 else 12.8))*(t>=s)
            x=.35*skin+(.28*air+.54*grain)*train
        if kind=='rim':
            x=(np.sin(3.18*p)+.56*np.sin(5.41*p+.31)+.46*grain)*np.exp(-t*63)+.22*air*np.exp(-t*29)
        if kind=='snap':
            x=.61*np.sin(p*2.42)*np.exp(-t*31)+(.61*air+.56*grain)*np.exp(-t*53)
        x=wrap(x,1.379)*window(t,.00028,.045)
    elif kind in ('hat','shaker','open','crash','ride'):
        duration={'hat':.123,'shaker':.147,'open':.342,'crash':1.98,'ride':.685}[kind]
        t=clock(duration)
        noise=white(t,gen)
        f=[4895,5802,6716,8020,9141,12117]
        metallic=sum(np.sin(t*tau*v*(1+.071*rng.random())+rng.random()*tau) for v in f)/4.1
        x=filt(noise+.97*metallic,4520 if kind!='crash' else 3210,'highpass')
        if kind=='ride':
            x+=.56*np.sin(t*tau*4021)+.28*np.sin(t*tau*4637)
        x=filt(x,15600)
        decay={'hat':58,'open':13.7,'shaker':48,'crash':3.2,'ride':8.1}[kind]
        x=x*np.exp(-t*decay)*window(t,.0072 if kind=='shaker' else .00069,.027)
    elif kind in ('tom','tick','wood','zap','clink'):
        t=clock(.282)
        f=dict(tom=134,tick=2941,wood=606,zap=298,clink=1321)[kind]
        u=cycles(f*(.984+.032*rng.random()),t,1483 if kind=='zap' else f*.79,.023 if kind=='zap' else .009)
        x=np.sin(tau*u)+.42*np.sin(tau*1.59*u+.13)+.27*np.sin(tau*2.571*u)
        x+=.31*filt(white(t,gen),(1104,6309),'bandpass')*np.exp(-t*49)
        x*=np.exp(-t*dict(tom=16,tick=107,wood=45,zap=28,clink=25)[kind])*window(t,.00041,.012)
    else:raise KeyError(kind)
    return norm(x).astype('float32')

def ambience(send,seconds,seed):
    rng=np.random.default_rng(seed)
    t=clock(seconds);r=np.zeros((len(send),2),dtype='float32')
    for i in range(2):
        ir=rng.standard_normal(len(t))*np.exp(-6.61*t/seconds)*np.minimum(1,t/.029)
        ir=filt(ir,(225,5940),'bandpass')
        ir*=.67/np.linalg.norm(ir)
        for loc,lev in [(.017,.16),(.03,.211),(.079,.111),(.114,-.09)]:
            ir[int((loc+rng.uniform(-.008,.008))*RATE)]+=lev
        dry=send[:,i]*.68+send[:,1-i]*.32
        result=sg.oaconvolve(dry,ir.astype('float32'),mode='full')
        delay=int(RATE*.011)
        r[delay:,i]=result[:len(send)-delay]
    return r

class Track:
    def __init__(self,ep):
        self.ep=ep;self.seed=R=65951+ep*3717
        self.r=random.Random(R);self.tempo=TEMPOS[ep];self.B=60/self.tempo;self.step=self.B/4;self.bar=self.B*4
        self.buses={k:np.zeros((N,2),'float32')for k in ('kick','drums','bass','chord','lead','fx','echo','room')}
        self.duck=np.ones(N,'float32')
        self.pulses=[]
        self.events=[]
    def add(self,bus,at,wave,vol=1,pan=0,verb=0,echo=0):
        off=round(at*RATE)
        start=max(0,-off);end=min(len(wave),N-off)
        if end<=start:return
        sl=slice(off+start,off+end)
        if np.isscalar(pan):
            lr=vol*np.array([cos((pan+1)*pi/4),sin((pan+1)*pi/4)],dtype='float32')
            x=wave[start:end,None]*lr[None,:] if wave.ndim==1 else wave[start:end]*lr[None,:]
        else:
            p=np.linspace(*pan,len(wave),dtype='float32')[start:end]
            x=wave[start:end,None]*np.stack([np.cos((p+1)*pi/4),np.sin((p+1)*pi/4)],axis=1)*vol
        self.buses[bus][sl]+=x
        if verb:self.buses['room'][sl]+=verb*x
        if echo:self.buses['echo'][sl]+=echo*x
    def note(self,voice,pitch,t,length,vol,pan=0,room=.0,delay=.0,bus='lead'):
        self.add(bus,t,pitched(voice,pitch,round(length*1000)),vol,pan,room,delay)
    def hit(self,kind,t,vol=1,pan=0,room=.11,bus='drums',take=None):
        if take is None:take=0 if kind=='kick' else self.r.randrange(7)
        if kind=='kick':
            bus='kick';room=0
            self.pulses.append(round(t,4))
            t0=round(t*RATE);h=clock(self.B*.72);N1=min(N-t0,len(h))
            if N1>0 and t0>=0:
                e=np.exp(-h/(self.B*.202))
                self.duck[t0:t0+N1]=np.minimum(self.duck[t0:t0+N1],1-e[:N1]*.906)
        self.add(bus,t,drum(self.ep,kind,take),vol,pan,room)
    def impact(self,t,vol=.33):
        x=clock(.657)
        y=(np.sin(tau*cycles(45,x,123,.038))+.3*np.sin(tau*cycles(93,x,223,.021)))*np.exp(-7*x)
        self.add('fx',t,norm(y*window(x,.0005,.04)),vol,0,.31)
        self.hit('tom',t+.003,vol*.52,.14,.38,'fx')
    def sweep(self,at,dur,level,up=True,pan=(.3,-.26),rise=True):
        x=clock(dur);v=x/dur;u=v if up else 1-v
        shade=white(x,self.r.randrange(200000))
        tone=filt(shade,(331,4802),'bandpass')*(.87-u*.691)+filt(shade,(4422,11930),'bandpass')*(u**1.51)
        if rise:
            phase=tau*(182*x+677*dur*u**3/3)
            tone+=.128*np.sin(phase)+.057*np.sin(phase*1.99)
        wave=tone*u**2.61*window(x,.022,.029)
        self.add('fx',at-dur if up else at,norm(wave),level,pan,.386,.07)
    def servo(self,at,dur,vol=.096,pan=0,direction=1,control=None):
        t=clock(dur);u=t/dur
        if control is None:speed=np.maximum(0,np.sin(pi*u))**.552
        else:
            speed=np.interp(u,np.linspace(0,1,len(control)),control)
            speed=.035+speed/(max(.012,np.percentile(speed,99))+.002)
        f=95+speed*172+34*direction*(u-.5)+5*np.sin(73*t)+2.1*np.sin(433*t)
        phase=tau*np.cumsum(f)/RATE
        gear=np.sin(phase)+.44*np.sin(phase*2+.28)+.31*np.sin(phase*2.993)+.22*np.sin(phase*5.78)
        gear+=1.43*filt(white(t,self.r.randrange(212120)),(404,3262),'bandpass')
        gear=gear*speed*(.804+.196*np.cos(138*t))*window(t,.021,min(.117,dur*.16))
        self.add('fx',at,norm(gear),vol,pan,.22)
    def latch(self,at,vol=.28,pan=0,material='metal'):
        t=clock(.134)
        f=self.r.uniform(498,734) if material=='metal' else self.r.uniform(296,398)
        p=tau*cycles(f,t,233,.008)
        wave=(np.sin(p)+.61*np.sin(p*2.373)+.33*np.sin(p*4.12))*np.exp(-t*116)
        wave+=.81*filt(white(t,self.r.randrange(200000)),(563,9982),'bandpass')*np.exp(-t*128)
        self.add('fx',at,norm(wave*window(t,.00022,.017)),vol,pan,.16)
        self.hit('wood',at+.019,vol*.27,pan-.07,.21,'fx')
        if material=='metal':self.hit('clink',at+.031,vol*.196,pan+.04,.32,'fx')
    def ui(self,t,n,level=.16,pan=0):
        self.note('glass' if self.ep!=4 else 'pixel',n,t,.061,level,pan,.41,.21,'fx')
    def burst(self,at,n=8,dur=.69,vol=.11):
        for i in range(n):
            self.latch(at+i*dur/n+self.r.random()*dur/n*.46,vol*self.r.uniform(.51,1.14),self.r.uniform(-.44,.47),'plastic')
    def mix(self):
        bus=self.buses
        t=np.arange(N,dtype='float32')/RATE
        echo=np.zeros_like(bus['echo'])
        sl=int(self.B*.75*RATE)
        wet=filt(bus['echo'],(357,5916),'bandpass').astype('float32')
        for j in range(1,7):
            echo[j*sl:]+=wet[:-j*sl,::-1 if j%2 else 1]*(.691*.471**(j-1))
        room=ambience(bus['room']+echo*.52,[0,1.33,1.04,2.43,1.02,1.65][self.ep],self.seed)
        side=nd.uniform_filter1d(self.duck,round(.008*RATE))[:,None]
        music=(bus['bass']*side+bus['chord']*(.289+.711*side)+bus['lead']*(.646+side*.354)+
              bus['kick']+bus['drums']+echo*(.67+.33*side)+room*(.69+.31*side))
        fx=bus['fx']
        main=filt(music+fx,28,'highpass').astype('float32')
        env=np.sqrt(np.maximum(0,nd.uniform_filter1d(np.mean(main**2,axis=1),size=round(RATE*.096))))
        volume=nd.uniform_filter1d(np.minimum(1,(.205/(env+1e-5))**.43),size=round(.061*RATE))
        main*=volume[:,None]
        main=wrap(main,1.187)
        main*=window(t,.0023,.355)[:,None]
        meter=pyln.Meter(RATE)
        target=[0,-14,-14.45,-14.36,-13.8,-14][self.ep]
        for j in range(3):
            main*=10**((target-meter.integrated_loudness(main))/20)
            bound=nd.maximum_filter1d(np.max(np.abs(main),axis=1),size=round(RATE*.05))
            gain=nd.uniform_filter1d(np.minimum(1,.812/(bound+.000001)),size=round(.040*RATE))
            main*=gain[:,None]
        tp=db(np.max(np.abs(sg.resample_poly(main,4,1,axis=0))))
        if tp>-1.45:main*=10**((-1.45-tp)/20)
        report=dict(title=TRACKS[self.ep],bpm=self.tempo,time=len(main)/RATE,
          integrated_lufs=round(float(meter.integrated_loudness(main)),2),
          sample_peak_db=round(float(db(abs(main).max())),2),true_peak_dbtp=round(float(min(-1.45,tp)),2),
          stereo_correlation=round(float(np.corrcoef(*main.T)[0,1]),3),kick_count=len(self.pulses))
        assert np.isfinite(main).all()
        out=ROOT/'scores'/f'{self.ep:02}-{NAMES[self.ep]}.wav'
        out.parent.mkdir(exist_ok=True)
        sf.write(out,main,RATE,subtype='PCM_24')
        log=ROOT/'.work/logs';log.mkdir(exist_ok=True,parents=True)
        (log/f'audio{self.ep}.json').write_text(json.dumps(report,indent=2))
        print(report,flush=True)
        return main
