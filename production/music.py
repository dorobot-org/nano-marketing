"""Scores in 4/4. Notes are MIDI pitches, rhythm is counted in sixteenths, SFX in seconds."""
import sys
from synth import *

def paint(m,bar,inst,keyset,figure,vol,pan=.2,room=.33,delay=.17,bus='lead',swing=0):
    for i,entry in enumerate(figure):
        step,n,length,*accent=entry
        accent=accent[0] if accent else 1
        t=bar*m.bar+(step+swing*(int(step)%2))*m.step
        pitch=keyset[n] if keyset is not None else n
        m.note(inst,pitch,t,m.step*length,vol*accent,(1 if i%2==0 else -1)*pan,room,delay,bus)
def harmony(m,bar,voice,chord,attacks,level,pan=.67,room=.4,delay=.09,strum=.008):
    for j,measure in enumerate(attacks):
        start,glen,*amp=measure
        amp=amp[0] if amp else 1.
        for k,n in enumerate(chord):
            p=(k/(len(chord)-1)*2-1)*pan
            t=m.bar*bar+m.step*start+k*strum
            m.note(voice,n,t,glen*m.step,(1-k*.063)*level*amp,p,room,delay,'chord')
def kit(m,bar,hits,power=1,swing=0):
    for inst,pattern in hits.items():
        volume,pan,room={
          'kick':(.82,0,0),'snare':(.51,-.02,.245),'clap':(.46,.032,.287),'rim':(.34,-.17,.269),
          'snap':(.36,.074,.399),'hat':(.195,.21,.153),'open':(.239,.25,.232),'ride':(.177,-.29,.244),
          'crash':(.197,-.33,.29),'shaker':(.183,-.39,.179),'wood':(.254,.396,.208),'tick':(.133,-.28,.25),
          'tom':(.317,.27,.226),'clink':(.154,-.41,.355),'zap':(.19,-.432,.24)}[inst]
        for i,e in enumerate(pattern):
            step,amount=e if isinstance(e,tuple) else (e,1.)
            jitter=0 if inst=='kick' else m.r.uniform(-.0032,.0032)
            if inst in ('rim','snap','snare','clap'):jitter+=.0051
            t=bar*m.bar+m.step*(step+(swing if int(step)%2 else 0))+jitter
            amount*=1 if inst in ('kick','snare') else m.r.uniform(.91,1.025)
            m.hit(inst,t,amount*volume*power,pan,room)
def fill(m,end,count=8,inst='snare',dur=1,level=.287):
    for j in range(count):
        v=j/(count-1);at=end-dur+j*dur/count
        m.hit(inst,at,level*(.21+.79*v**1.57),.26-.57*v,.254)
def riff(m,bar,voice,root,figure,vol,swing=0):
    a=[(s,n+root,l,*q)for s,n,l,*q in figure]
    paint(m,bar,voice,None,a,vol,0,0,0,'bass',swing)

def hands(m):
    """Metallic four-on-the-floor. The harmony opens up as both wrists rotate out."""
    chords=[(37,[52,56,59,63]),(33,[52,56,59,61]),(35,[51,54,59,61]),(30,[52,57,61,66])]
    seq=[0,0,1,2,0,1,2,3,0,1,3,2,0,0,1,2,0,3,1,2,0,1,3,2,1,2,0,1,2,0]
    melody=[
     [(0,73,1.13),(3,76,1.12),(6,80,2),(9,83,.7,.6),(10,80,1.61),(14,76,1.41)],
     [(0,73,2.23),(4,71,1.11),(7,68,1.85),(10,64,1.1,.72),(12,68,2.54)],
     [(0,71,1.23),(3,73,1.11),(6,75,2.61),(11,78,1.05),(14,75,1.57)],
     [(0,69,1.91),(3,73,1.25),(6,76,1.37),(9,73,.61),(10,71,1.16),(12,69,2.18)]]
    for bar,k in enumerate(seq):
        root,voicing=chords[k]
        full=bar in [*range(4,10),*range(15,23),*range(25,29)]
        if full:
            kit(m,bar,dict(kick=[0,4,8,12],clap=[4,12],snare=[(4,.43),(12,.47),(15,.22) if bar%4==3 else (6.5,.08)],
              hat=[(0,.61),(1,.41),(3,.64),(5,.39),(7,.58),(9,.64),(11,.47),(13,.51),(15,.65)],
              open=[(2,.777),(6,.711),(10,.811),(14,.841)],shaker=[1,4.5,8.5,11,14.5],tick=[3,(7,.39),12.5]),swing=.07)
            riff(m,bar,'spring',root,[(0,0,1.64),(2,0,1.31,.944),(3.5,12,.47,.67),(5,0,2.24),(7.56,7,.61,.84),
                (8,0,1.13),(10,0,1.41),(11.55,12,.462,.74),(13,0,.87),(14.44,7 if bar%2==0 else 0,1.21)],.374)
            harmony(m,bar,'chord',voicing,[(1.95,1.03),(6,1.59,.9),(10,1.13,.92),(14,1.63)],.098,delay=.228)
            if bar in [4,5,6,7,15,16,17,18,19,20,25,26,27,28]:
                paint(m,bar,'wire' if bar<15 else 'lead',None,melody[k],.207 if bar<15 else .157,.193,.37,.277)
            else:
                paint(m,bar,'glass',None,melody[k][::2],.141,.413,.51,.34)
            if 15<=bar<=22:
                harmony(m,bar,'strings',voicing[1:],[(0,14.98)],.102,.85,.27)
                paint(m,bar,'pluck',voicing,[(2,1,.6),(4,3,.62),(7,2,.6),(11,2,.63),(14,3,.74)],.094,-.45,.38,.199)
        else:
            harmony(m,bar,'pad',voicing,[(0,14.52)],.124,.78,.51)
            if bar in (0,1,2,8,10,11,23,24):
                kit(m,bar,dict(kick=[0,6 if bar%2==0 else 7.5,10.5],snare=[8],rim=[3,9.5,14],hat=[(2,.57),6,10,(11.5,.42),14,15.25]),.957,.074)
                riff(m,bar,'spring',root,[(0,0,3.2),(5,0,1.48),(7,7,.79),(10,0,2.68),(14,12,.88,.72)],.341)
                paint(m,bar,'pluck',None,melody[k],.173,.33,.48,.28)
            elif bar in (12,13,14):
                kit(m,bar,dict(kick=[0,8] if bar!=14 else [0,4],tick=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15],wood=[2,6,11,14]),.87)
                riff(m,bar,'spring',root,[(0,0,4.4),(8,0,4.12)],.296)
                paint(m,bar,'glass',voicing,[(0,2,1),(2,3,1),(6,1,1.2),(8,2,1),(12,0,1),(14,1,.76)],.124,.56,.43,.28)
            else:
                kit(m,bar,dict(kick=[0,8] if bar!=29 else [0],hat=[2,6,10],rim=[4,12]),.91)
                paint(m,bar,'glass',None,melody[k][0:4],.18,.29,.55,.3)
        if bar in (4,8,15,21,25,28):kit(m,bar,{'crash':[0]})
    for end in (8,16,30,50):
        m.sweep(end,1.16,.24);fill(m,end,7,'snare',.875,.281)
    for t in (4,8,14,16,21,28.5,30,41.5,46,50,56):m.impact(t,.323)
    m.sweep(5.68,1.31,.341,True,(-.6,.51));m.sweep(6.48,1.319,.224,False,(.47,-.26))
    for t in (4.53,4.63,5.1,5.32,6.8,7.14,7.46,7.84):m.latch(t,.237,m.r.uniform(-.6,.6))
    for t in (26.4,27.9,39.22,39.44):m.latch(t,.429,.27 if t in (26.4,39.22) else -.27)
    m.burst(16.22,11,1.23)
    m.ui(18,80);m.ui(19.5,83);m.ui(21,85)
    for j,n in enumerate((73,80,83,85)):m.ui(41.51+.125*j,n,.246)
    m.sweep(55.99,.756,.271)
    for j,n in enumerate((73,80,83,85)):m.ui(58.09+.128*j,n,.181)

def room(m):
    """Swing, soft keys, wood percussion and a short mallet phrase for the daylight loft."""
    chords=[(38,[53,60,64,69]),(41,[52,57,60,67]),(36,[52,55,59,62]),(31,[50,57,58,65]),(33,[52,55,61,64])]
    seq=[0,0,1,2,3,4,0,1,2,3,0,1,2,3,4,0,1,2,3,4,0,1,2,3,0]
    call=[
      [(0,69,1.67),(3,72,1.65),(6,76,2.07),(9,74,1.61),(12,69,2.67)],
      [(1,72,1.63),(4,69,2.1),(7,67,.88),(9,65,2.1),(12,64,2.46)],
      [(0,67,1.63),(3,71,1.32),(6,74,1.63),(8,76,2.46),(12,72,2),(15,71,.7)],
      [(0,70,2.23),(3,69,1.91),(7,67,1.62),(10,65,1.17),(12,62,2.53)],
      [(0,64,1.71),(4,67,2.03),(7,69,1.8),(10,73,1.33),(12,76,2.1),(15,73,.62)]]
    for i,k in enumerate(seq):
        b,v=chords[k]
        spare=i in (0,1,4,5,9,10,13,14,19,20,24)
        harmony(m,i,'keys',v,[(0,4.28),(5.81,2.17,.783),(9.22,1.473,.861),(12.04,3.42,.93)],.163,.61,.35,.137,.013)
        if i in (0,1,4,7,8,10,14,15,16,17,18,20,21,22,23,24):
            harmony(m,i,'pad',v[:-1],[(0,14.51)],.093,.829,.486)
        if spare:
            kit(m,i,dict(kick=[0,6.0,(10.5,.76)] if i!=24 else [0],snap=[4,12],tick=[3,11.5],hat=[(2,.7),6,10,(11,.49),14]),.875,.154)
        else:
            kit(m,i,dict(kick=[0,(3.5,.68),6.26,(8,.74),10.5] if i%2==0 else [0,(2.5,.67),7,10,14.38],
                  snare=[(4,.87),(12,.91),(15,.27)],rim=[(4,.52),9.35,(12,.45)],hat=[.0,(1,.48),2,(3,.38),(5,.56),6,(8,.67),(9,.47),10,(12,.52),14,(15,.47)],
                  shaker=[1,3,5,7,9,11,13,15],open=[(6.46,.51),(14.14,.652)],wood=[(2.84,.65),7,13.47]),.898,.131)
        if i!=24:
            riff(m,i,'picked',b,[(0,0,2.7),(3.4,12,.66,.8),(5.5,7,1.94),(8,0,1.66),(10,12,1.4,.844),(12.7,7,1.74),(15,-2 if i%2 else 0,.74,.75)],.346,.13)
        else:riff(m,i,'picked',b,[(0,0,7.45)],.334)
        if i in [0,2,3,6,7,8,11,12,15,16,17,18,21,22,23,24]:
            paint(m,i,'marimba',None,call[k],.21,.286,.411,.273,swing=.137)
            if 15<=i<19 or i in [21,22,23]:
                paint(m,i,'velvet',None,[(s,n-12,d) for s,n,d in call[k]],.112,-.204,.319,.191,swing=.137)
        else:
            paint(m,i,'glass',None,call[k][::2],.13,.52,.64,.247,swing=.123)
        if i in [2,6,11,15,21,23]:kit(m,i,dict(crash=[(0,.73)]))
        if i in (2,5,8,12,16,18,22):
            paint(m,i,'chime',v,[(1,2,.97),(4,1,1.36),(7,2,.85),(11,3,1.07),(13,0,1.31)],.11,.47,.391,.22,swing=.149)
    for t in (4.8,12.,19.2,26.4,36.,45.6,55.2):m.sweep(t,.683,.183,rise=False)
    for t in (1.2,4.8,7.2,12,14.4,19.2,26.4,36,48.4,55.2):m.impact(t,.252)
    for j,t in enumerate((5.12,5.73,6.34,7.93,8.49,9.05,12.81,13,13.19,13.38,14.39)):
        m.latch(t,.27 if j!=10 else .433,.37*cos(1.46*j),'plastic')
    for j,n in enumerate((62,69,72,76)):m.ui(14.411+j*.153,n,.151)
    m.latch(20.109,.364,.05,'plastic');m.latch(20.419,.119,.03,'plastic')
    m.burst(21.84,13,1.812,.099)
    m.latch(35.159,.401,.09)
    m.sweep(38.398,.46,.182,True,(.26,-.41),False)
    m.latch(48.446,.356,-.11,'plastic');m.latch(48.547,.115,.13,'plastic')
    for j,n in enumerate((69,72,76,81)):m.ui(50.458+j*.145,n,.17)
    for j,n in enumerate((74,69,64,65)):m.ui(57.67+j*.163,n,.14)

def night(m):
    """Half-time electro. A ten-step fall in the diagnostic cue turns into a two-camera phrase."""
    chord=[(32,[51,56,59,63]),(28,[52,56,59,63]),(30,[49,54,58,61]),(37,[49,52,56,59]),(39,[51,58,61,65])]
    progression=[0,0,1,2,0,0,1,4,0,3,0,0,1,1,2,3,4,4,0,0,1,3,2,4,0,0,1,2,3,3,1,2,0,4,0]
    top=[
      [(0,80,1.01),(1.5,78,1.41),(5.5,75,1.04),(7,71,2.22),(12,68,2)],
      [(1,76,1.1),(3,75,.82),(6,71,2.74),(10.5,68,1.4),(12,71,1.11)],
      [(0,78,1.14),(1.5,75,1.42),(6,73,1.14),(8,70,2.41),(13,66,1.21)],
      [(1,73,1.17),(3,68,2.22),(7,71,1.18),(10,76,1.21),(14,75,1.02)],
      [(0,75,2.41),(4,73,1.1),(6,70,1.07),(8,66,2.3),(11,70,1.11),(14,75,.71)]]
    for i,k in enumerate(progression):
        root,voicing=chord[k]
        main=i in [*range(2,7),*range(18,24),*range(24,31),32,33]
        quiet=i in [7,11,12,13,14,16,17,31]
        if main:
            kit(m,i,dict(kick=([0,5.5,10.5,14] if i%2 else [0,3,6.5,10,13.5]),
                snare=[8,(7.5,.193),(15,.206)],clap=[(8,.56)],hat=[(0,.6),2,4,(5,.53),6,(7,.7),9.5,10,12,14,(15,.55),(15.5,.33)],
                open=[(4,.61),12.1],shaker=[3,7,11,13],rim=[(3,.46),(14,.41)],zap=[(7.5,.73)] if i%3==0 else []),.963)
            riff(m,i,'reese',root,[(0,0,4.834),(5.5,7,1.87,.91),(8.7,0,2.141),(12,0,1.21),(14,12,.764)],.469)
            harmony(m,i,'choir',voicing[1:],[(0,13.66)],.109,.81,.661)
            paint(m,i,'acid',voicing,[(0,0,.66),(2,1,.77,.72),(3,0,1),(6,2,.8),(7.5,3,.43),(9.5,1,.91),(12,0,.74),(14,2,.72)],.133,-.32,.41,.28)
            if i>=24 or i in (2,4,6,19,22,23):
                paint(m,i,'bell' if i<24 or i in (32,33)else 'velvet',None,top[k],.169,.31,.59,.391)
            if 24<=i<31:
                harmony(m,i,'brass',voicing,[(0,1.52),(5.46,.82,.84),(10,1.81,.781)],.112,.789,.37,.15)
                kit(m,i,{'ride':[(2,.71),(6,.71),10,(14,.64)]})
        else:
            harmony(m,i,'choir',voicing,[(0,14.7)],.127,.73,.68,.135)
            riff(m,i,'reese',root,[(0,0,5.371),(10,0,3.06,.813)],.26 if quiet else .354)
            if quiet:
                kit(m,i,dict(kick=[0] if i not in (7,17) else [],tick=[2,4,(5,.51),7,10,12,14],clink=[(6,.684)],snap=[(8,.735)]),.72)
                paint(m,i,'glass',voicing,[(0,1,1.85),(5,2,1.68),(10,3,1.68)],.127,.469,.631,.49)
            else:
                kit(m,i,dict(kick=[0,6.5,11],snare=[8],hat=[2,4,6,9,10,12,13,14,15],tick=[5,10,15],tom=[(3,.55),(14,.77)]),.87)
                paint(m,i,'glass',None,top[k],.141,-.279,.64,.58)
        if i in [0,2,8,18,24,26,31,33]:kit(m,i,{'crash':[(0,.83)]})
    # The room loses power. The transient has a descending, pitched tail.
    t=clock(.81);p=tau*cycles(37,t,784,.192)
    down=(np.sin(p)+.29*np.sin(2*p)+.14*np.sin(3*p))*window(t,.023,.249)*np.exp(-2.81*t)
    m.add('fx',.187,down,.175,(.25,-.41),.31)
    m.latch(.64,.429);m.impact(1.04,.499)
    for b in (2,7,11,13.5,18,19.5,21.5,24.5,26,29,30.5,33):
        m.impact(m.bar*b,.347)
    for b in (2,7,11,18,21.5,24.5,30.5,33):m.sweep(m.bar*b,1.12,.293)
    for i in range(3):
        m.note('pulse',56-5*i,m.bar*7+.125*i,.113,.153,.31-.29*i,.58,.36,'fx')
    for j in range(10):
        m.note('pixel',85-j,15.613*m.bar+.0831*j,.04,.068,-.31+j*.068,.34,.2,'fx')
    m.burst(8.37*m.bar,12,1.74,.118)
    m.burst(11.04*m.bar,4,.384,.236)
    for i in range(8):
        m.ui((21.386+.162*i)*m.bar,[68,71,75,80,78,75,83,87][i],.135,-.5+.132*i)
    m.latch(29.4*m.bar,.364,-.232)
    m.latch(29.4*m.bar+.349,.421,-.081,'plastic')
    fill(m,24.5*m.bar,9,'snare',m.bar*.75,.31)
    for j,n in enumerate((68,75,80,83,87)):m.ui(30.5*m.bar+j*.111,n,.174)

def arcade(m):
    """Fast breakbeat and square-wave counterpoint. Each colour owns an eight-bar round."""
    # A minor, F major, C major, G major, then a variation.
    harmony_table=[(33,[52,57,60,64]),(29,[53,57,60,65]),(36,[52,55,60,64]),(31,[50,55,59,62]),(38,[53,57,62,65]),(40,[52,56,59,64])]
    lead=[
       [(0,69,1.16),(2,72,1.89),(5,76,.84),(6,81,2.32),(9,79,1.22),(11,76,.77),(12,72,2.35),(15,76,.71)],
       [(0,77,1.61),(3,76,.91),(4,72,1.21),(7,69,.9),(8,72,1.43),(11,76,.78),(13,77,1.1),(15,79,.61)],
       [(0,79,1.71),(3,76,1.11),(5.5,72,.87),(7,67,1.52),(10,72,1.42),(12,76,1.98)],
       [(0,71,1.32),(2,74,2.4),(6,79,1.21),(8,81,2.27),(11,79,.944),(12,74,2.04),(15,71,.69)],
       [(0,74,1.41),(3,77,1.41),(6,81,2.21),(9,77,.88),(11,74,1.05),(13,72,1.55)],
       [(0,76,1.89),(3,71,1.33),(5,68,1.8),(8,71,2.21),(11,76,1.42),(14,80,1.12)]]
    def play(bar,k,section,part):
        root,voicing=harmony_table[k]
        dense=section in (0,1,2) and part not in (0,6)
        if part in (0,6):
            kit(m,bar,{'kick':[0,(3,.674),10.5],'clap':[4,12],'tick':[1,2,6,8,10,14],'rim':[3.5,7,15]},.917)
        else:
            back=([0,3,7,(8.5,.671),10,14] if part%2 else [0,2.5,6,8,10.5,13])
            kit(m,bar,dict(kick=back,snare=[4,(7.5,.189),(11,.245),12,(14.5,.193)],clap=[(4,.387),(12,.457)],
                hat=[0,(1,.47),2,(3,.65),5,(6,.817),(7,.52),8,(9,.458),10,11.5,13,(14.5,.57),15.25],
                open=[(2.5,.481),(6,.672),(10.5,.684),(14,.862)],shaker=[1,3,5,7,9,11,13,15],wood=[(3,.44),(11.5,.334)]),.926,.038)
        if section>=0:
            riff(m,bar,'arcsub',root,[(0,0,1.69),(2,12,.823),(3,0,.872),(5,0,1.03),(7,7,.836),(8,0,1.512),(10,0,1.25),(12,12,.843),(13,0,1.831),(15,7,.75)], .351)
        else:
            riff(m,bar,'arcsub',root,[(0,0,2.16),(3,0,1.63),(7,12,.864),(8,0,2),(11,7,1.341),(14,0,1.436)],.339)
        harmony(m,bar,'brass' if section!=1 else 'chord',voicing,[(0,1.35),(3,.97,.821),(6,1.58,.733),(10,1.28,.841),(13,1.63,.86)],.105,.66,.315,.12,.0038)
        if dense:
            voice=['arcade','wire','pixel'][section]
            paint(m,bar,voice,None,lead[k],.15 if section!=1 else .178,.17,.278,.178)
            arp=[(s, [0,2,3,1,3,1,2,3][j],.617)for j,s in enumerate((1,3,5,7,9,11,13,15))]
            paint(m,bar,'pixel' if section==1 else 'glass',voicing,arp,.091,.496,.257,.196)
        else:
            paint(m,bar,'pulse' if section<0 else 'mallet',None,lead[k][::2],.13 if section<0 else .162,.284,.3,.257)
        if part in [0,3,6]:kit(m,bar,dict(crash=[(0,.71)]))
    for i,k in enumerate([0,1,2,3,4,5]):play(i,k,-1,i)
    for s in range(3):
        start=6.5+8*s
        chords=[[0,1,2,3,0,4,1,5],[4,3,2,0,4,1,3,5],[0,2,1,3,4,5,0,0]][s]
        for i,k in enumerate(chords):play(start+i,k,s,i)
        t=m.bar*start
        m.impact(t,.332)
        m.sweep(t,.812,.28,pan=(-.44,.37))
        m.latch(t+1.48*m.bar,.455,.17*(-1)**s)
        m.latch(t+6.32*m.bar,.34,.13*(-1)**s)
        m.latch(t+6.32*m.bar+.242,.402,.18*(-1)**s,'plastic')
        for j,n in enumerate([(69,76,81),(74,77,81,86),(76,79,84,88,93)][s]):
            m.ui(t+6.508*m.bar+.088*j,n,.182,-.215+.13*j)
        fill(m,t+3.0*m.bar,7,'snare',.617,.243)
    for i,k in enumerate([0,1,2,3,4,5,0]):play(30.5+i,k,-1,i)
    for j,n in enumerate([69,72,76]):m.ui(1.2+.8*j,n,.212,-.28+.21*j)
    m.burst(5.907,11,1.224,.135)
    for j in range(4):
        m.note('pixel',81 if j<3 else 93,8.8+j*.4,.099 if j<3 else .235,.12,0,.38,.244,'fx')
    for t in (3.6,5.6,8.8,48.8,51.2,54.4,56.8):m.impact(t,.317)
    for j,n in enumerate((69,72,76,81,88)):m.ui(56.9+j*.108,n,.178,-.3+.15*j)
    m.sweep(59.22,.49,.183)

def seed(m):
    """Broken two-step, wide suspended chords, staccato replies from the card wall."""
    chords=[(36,[51,55,58,62]),(32,[51,55,60,63]),(39,[53,55,58,62]),(34,[50,53,60,62]),(29,[51,56,60,63])]
    seq=[0,1,2,3,0,1,4,3,0,1,2,3,0,0,4,1,2,3,0,1,4,3,0,0,1,3,0,2,1,4,3,0]
    hook=[
      [(0,67,1.26),(3,70,2.11),(7,72,1.96),(10,74,1.23),(12.5,75,1.93)],
      [(1,75,1.57),(4,72,1.46),(6,70,1.17),(9,67,2.49),(13,63,1.172)],
      [(0,70,1.19),(3,74,1.21),(6,75,2.13),(9.5,79,1.162),(12,77,1.18),(15,75,.69)],
      [(0,74,1.69),(3,72,2.11),(6,70,1.84),(10,65,1.43),(13,62,1.54)],
      [(1,68,1.72),(3,72,1.14),(6,75,2.36),(9,72,.96),(12,68,2.4)]]
    for i,k in enumerate(seq):
        root,ch=chords[k]
        quiet=i in [0,1,11,12,13,16,17,19,20,21,22,23,25,31]
        harmony(m,i,'pad',ch,[(0,14.78)],.119,.87,.51,.139)
        if quiet:
            kit(m,i,dict(kick=[0,7.5,(10,.66)] if i!=31 else [0],snap=[4,12] if i not in (21,22) else [(12,.59)],shaker=[2,5,9,14],rim=[3.5,(10,.472)],tick=[1,7,9,13,15]),.859,.166)
            riff(m,i,'round',root,[(.02,0,5.48),(8.25,0,3.565),(13,7,1.206)],.322)
            paint(m,i,'mallet',None,hook[k][::2],.18,.271,.56,.443,swing=.137)
        else:
            kit(m,i,dict(kick=[0,(3.66,.485),6.29,10,14.51] if i%2==0 else [0,3,7.32,9.74,(13.5,.756)],
              snare=[(4,.843),12,(15,.268)],clap=[(4,.561),(12,.396)],hat=[(1,.577),2,(3,.667),(5,.582),6,(8,.47),(9,.537),10,11,(13,.52),14,15],
              open=[(2.25,.687),(6.318,.564),(10.094,.742),(14.17,.86)],shaker=[1,3,5,7,9,11,13,15],rim=[(1,.341),(9,.51)],wood=[(7,.46),(11,.45)]),.961,.121)
            riff(m,i,'round',root,[(0,0,2.46),(3,0,1.29),(5.39,7,1.14),(7.25,0,1.674),(10,0,1.417),(12.41,12,1.13,.764),(14.1,0,1.27)],.421,.128)
            harmony(m,i,'keys' if i<13 else 'chord',ch,[(1.77,1.428),(4.56,1,.828),(7.24,1.76),(10.07,1.24),(13.291,1.68,.846)],.146 if i<13 else .106,.655,.39,.19)
            paint(m,i,'chime' if i<14 else 'velvet',None,hook[k],.192 if i<14 else .161,.18,.432,.381,swing=.104)
            if i>=26:
                harmony(m,i,'strings',ch[1:],[(0,15.02)],.083,.881,.418,.07)
                paint(m,i,'glass',None,[(s,n+12,d)for s,n,d in hook[k][1::2]],.102,-.441,.59,.391,swing=.104)
        if i in (2,4,8,14,18,24,26,28,30):kit(m,i,dict(crash=[(0,.85)]))
    for i in range(50):
        t=(7.61+.043*i+.278)*m.bar
        pan=(i%5-2)*.26
        m.latch(t,.094 if i not in (22,25,40,49) else .225,pan,'plastic')
        if i in (22,25,40,49):m.note('wire',55,t,.092,.125,pan,.31,.177,'fx')
    m.burst(25.19*m.bar,11,1.34,.123)
    for b in [2,4,7.5,10,11.5,14,18,19.5,21,22.5,23.5,26.5,28,29.5]:
        m.impact(b*m.bar,.298)
    for b in [4,7.5,11.5,16.5,18,22.5,26.5,28,31]:m.sweep(b*m.bar,.81,.243)
    for j in range(4):
        m.ui((19.54+j*.241)*m.bar,[72,74,75,79][j],.142,.31-.176*j)
    fill(m,26.5*m.bar,9,'rim',1.19,.239)
    for j,n in enumerate((67,70,72,79)):m.ui(29.63*m.bar+j*.166,n,.197)
