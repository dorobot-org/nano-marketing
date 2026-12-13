"""Three test cells, a board of 50 verified cases, and the recorded wrist move from case 022."""
from motion import *
from sets import *
TITLE='Works on My Seed'
SLUG='works-on-my-seed'
BARS=32
BAR=60/BARS
DATA=np.load(ROOT/'assets/recordings/022.npz',allow_pickle=False)
END=[(y,.36-x,z) for x,y,z in DATA['final']]
RED,GREEN,BLUE=END
EDGE=.60
MINIMUM=.035
HEIGHT=.54
NAMES=('red','green','cobalt')
LANE=1.949
BOARD=(-2.09,0,1.345)
SLOT=(BOARD[0]+.164,0,BOARD[2]+.071)
STUDY=(EDGE-.307738,-.116,.0155079)
ANGLES,CENTER,ORIENT=[DATA[k] for k in ('angles','center','orient')]
def copy_at(t,i):
    phase=t/BAR+(.74 if i==1 else -.968)
    side=1 if i==1 else -1
    # The neighbouring test cells run different inspection gestures.
    base=(.001+.224*sin(phase*.78+i*.4),i*LANE+.088*cos(phase*.741),.18*sin(.941*phase))
    def gesture(sign):
        v=phase+(1.9 if sign!=side else 0)
        return (.16+.346*sin(v*2.5),1.251+.211*cos(v*1.86),-.862+.655*sin(v*2),.042+.261*sin(v*2),.26*sin(phase*1.54),.218+.331*cos(v*2.09))
    return pose_state(gesture(1),gesture(-1),(.45*sin(phase*1.633+i*.45),.112+.381*cos(phase*1.249)),base)
def actor(t):
    b=t/BAR
    base=curve(b,[(0,(-.108,-.04,.03)),(1.93,(-.023,.01,.112)),(3.27,(-.124,.093,-.083)),(4.71,(-.23,-.102,.114)),(6.38,(.029,.0,.019)),(8.76,(-.17,.106,-.462)),
          (11.83,(-.184,-.017,-.048)),(13.74,(.026,-.067,.09)),(18.0,(.114,-.076,.05)),(20.3,(-.082,-.101,.06)),(22.64,(-.261,-.083,.142)),
          (24.35,(-.13,-.022,-.176)),(26.17,(-.248,.027,.03)),(28.17,(-.16,-.064,.308)),(29.7,(-.004,.018,-.209)),(31.94,(-.108,-.04,.03))])
    head=look(b,[(0,(.239,-.112)),(1.56,(.028,-.14)),(2.62,(-.351,.294)),(3.86,(.773,.08)),(5.57,(-.6,.37)),(6.51,(.334,-.15)),
          (7.78,(.97,-.36)),(10.86,(-.62,.249)),(13.74,(-.04,-.136)),(17.97,(.284,-.175)),(20.34,(.389,-.281)),(21.28,(-.151,.128)),
          (22.42,(.078,-.341)),(23.99,(.161,-.04)),(24.78,(-.219,-.12)),(25.66,(.678,-.08)),(26.22,(.055,-.208)),
          (27.34,(-.604,-.184)),(28.28,(.495,.012)),(29.62,(.05,-.034)),(30.34,(-.13,-.24)),(31.24,(.094,.02)),(32,(.239,-.112))])
    parked=(.23,1.152,-.293,.23,.11,.32)
    left=curve(b,[(0,IDLE),(2.22,(.137,1.34,-1.534,.16,.091,OPEN)),(3.62,parked),(5.23,WAVE),(6.37,IDLE),(8.31,(.776,1.01,-1.273,.24,-.02,.23)),
          (10.76,parked),(13.5,IDLE),(18,(-.076,1.21,-2.092,.91,0,OPEN)),(19.2,WAVE),(20.58,parked),(22.35,IDLE),
          (23.72,(.31,1.136,-.761,.435,.71,.034)),(24.86,WAVE),(26.38,(.26,1.29,-.743,.287,-.16,.368)),(27.8,IDLE),
          (29.16,(.41,1.299,-1.891,.462,.11,.484)),(30.31,(*WAVE[:4],.583,-.096)),(31.26,parked),(32,IDLE)])
    right=curve(b,[(0,parked),(1.34,(*WAVE[:4],-.16,.343)),(2.24,parked),(3.5,IDLE),(4.72,WAVE),(6.5,parked),(8.99,IDLE),(11.72,parked),
          (13.46,IDLE),(17.92,(.214,1.092,-.964,.081,.141,.246)),(19.8,parked),(21.21,IDLE),(22.73,WAVE),(23.55,(*WAVE[:4],.68,.49)),
          (24.51,parked),(25.57,WAVE),(26.48,(.38,1.034,-1.03,.116,.219,.052)),(27.36,IDLE),(28.71,(*WAVE[:4],-.423,.391)),
          (29.55,(*WAVE[:4],.276,OPEN)),(30.57,IDLE),(31.43,WAVE),(32,parked)])
    g=GREEN;rot=(0,0,0);blue=BLUE
    idx=round(240*clamp((b-14.78)/1.82))
    if round(14*BAR*30)<=round(t*30)<round(18*BAR*30):
        q=ANGLES[idx]
        left=(*q[5:10],q[15]);right=(*q[10:15],q[16]);head=tuple(q[3:5])
        base=STUDY
        g=toworld(CENTER[idx],base)
        rot=(*ORIENT[idx][:2],ORIENT[idx][2]+base[2])
        blue=(-.295,.654,.02)
    return pose_state(left,right,head,base,red=RED,green=g,cobalt=blue,_rot=rot,lip=(EDGE,GREEN[1],HEIGHT),required=(EDGE+MINIMUM,GREEN[1],HEIGHT),
            gauge=(EDGE+.021,GREEN[1],.551),test=(.69,-.023,.573),front=(.145,-.021,.335),grid=(.18,0,.216),
            wheel=toworld((.119,.137,.059),base),board=BOARD,case=SLOT,scene=(.34,.001,.34),line=(.089,.12,.227),map=(0,-LANE,.296))
Q=lens
shots=barcuts(BARS,[
 (0,'Would you ship it?','green',Q(140,24,.12,61,9,4,.003),Q(98,16,.144,58,9,0,.007),snap),
 (1,'On the table','test',Q(31,52,.31,53,9,-3,-.006,-.018),Q(-17,19,.423,55,8,2,.009,-.016)),
 (2,'An easy pass?','eye',Q(-21,21,.236,56,6,-4,.009),Q(8,13,.182,55,7,3,.001)),
 (3,'One robot','front',Q(7,47,1.221,42,7,-3,.06,-.184),Q(21,67,1.476,44,6,0,.033,-.089)),
 (4,'Every layout','grid',Q(2,82,5.26,33,8,-6,.078),Q(-24,74,4.884,29,8,3,.115)),
 (5.5,'Parallel cells','scene',Q(143,21,2.08,27,8,-2,.114),Q(187,34,1.586,29,7,3,.103)),
 (6.5,'Batch evaluation','deck',Q(24,78,.446,46,6,4,.019),Q(-5,84,.348,54,7,-2,.011)),
 (7.5,'Fifty registered layouts','board',Q(-22,13,1.754,44,8,-4,.061),Q(0,4,1.664,45,8,0,.049)),
 (9.5,'The verdict','board',Q(0,1,1.694,46,9,0,.074),Q(-5,8,1.561,44,9,0,-.017)),
 (11.5,'Case 022','case',Q(13,6,1.02,53,6,1,.022),Q(-7,1,.415,61,5,0,.011),snap),
 (12.5,'Read the evidence','body',Q(-13,61,.984,39,6,3,.066),Q(-45,41,1.23,31,7,-3,.03)),
 (14,'Green in the jaw','green',Q(71,15,.239,54,7,3,.012,-.008),Q(46,8,.132,59,8,-4,.011)),
 (15,'The second wrist','right',Q(-84,23,.244,48,7,1,.034,.019),Q(-79,29,.241,51,7,-4,.035,.022)),
 (16.5,'Wrist RGB','green',Q(43,27,.312,47,8,2,.019),Q(72,35,.515,44,8,-4,-.002,-.068)),
 (18,'After settling','test',Q(-12,58,.314,52,8,-1,.007,-.029),Q(28,77,.289,53,8,3,.004,-.019)),
 (19.5,'Inside by 26.2','gauge',Q(67,73,.194,64,9,2,.003),Q(90,86,.154,62,10,0,.003)),
 (21,'The missing 8.8 mm','gauge',Q(98,83,.149,59,9,-1,.003),Q(131,42,.129,66,11,-3,.002)),
 (22.5,'Case 025','board',Q(18,11,1.458,43,8,3,-.057),Q(-1,1,.515,55,7,0,-.061,0,-.535),snap),
 (23.5,'One tick','wheel',Q(43,3,.188,43,7,-4,-.005),Q(19,4,.151,47,7,1,.001)),
 (25,'Repair prompt','eye',Q(23,12,.249,47,7,-2,.031),Q(-9,21,.342,46,6,1,.019)),
 (26.5,'Every room again','grid',Q(21,62,3.786,31,8,4,.09),Q(-12,82,5.37,33,9,-2,.064)),
 (28,'Beat the baseline','front',Q(-23,47,1.072,40,8,3,.062,-.093),Q(6,36,.899,38,7,0,.062,-.072)),
 (29.5,'The challenge','eye',Q(-26,29,.398,42,7,2,.027),Q(4,12,.238,46,6,-2,.012)),
 (31,'Check the clearance','green',Q(72,41,.242,57,8,0,.005),Q(140,24,.12,61,9,4,.003))])
def finish():
    air('F1F8FF',.226)
    mat('Cloud','DCE4F0',.31,.11,.16)
    mat('Mist','CED7E6',.44,.13,.09,noise=(143,.00021,.24))
    mat('Gel','244BFF',.32,.25,.27)
    mat('Cobalt blue','1534D3',.33,.26,.21)
    mat('Ultramarine','081D7B',.29,.31,.19)
    mat('Ice','CADBFA',.29,.05,.06,.14)
    mat('Dove','F6F4F1',.37,.06,.08)
    mat('Score dark','24376D',.26,.31,.18)
    mat('Positive','0B41DB',.42,.11,.05,.151)
    mat('Negative','FF4C0C',.44,.12,.08,.13)
    mat('Rule','FF390A',.29,.04,.08,.24)
    mat('Pale','A1B3CE',.43,.1,.05)
    mat('Pass mark','EEF5FF',.32,.12,.05,.49)
    mat('Flash','CEE9FF',.24,.14,.2,3.88)
    mat('Edge test','FFB21E',.4,.13,.14)
    mat('Line work','465889',.41,.16,.08)
    s.view_settings.exposure=-.687
def cell(num):
    group(f'2{num-21}    /    Test cell '+str(num))
    y=LANE*(num-22)
    rig=obj('Cell '+str(num),p=(0,y,0))
    box('Pad  /  base',(.056,0,-.103),(3.719,1.923,.182),'Ultramarine',.057,parent=rig)
    box('Pad  /  floor',(.056,0,-.034),(3.652,1.882,.068),'Cloud',.033,parent=rig)
    for sgn in (-1,1):
        box('Channel',(.062,.859*sgn,.000073),(3.496,.017,.00012),'Cobalt blue',parent=rig)
        for k in range(23):
            x=-1.59+k*.147
            box('Interleave',(x,.815*sgn,.00012),(.01,.033,.00014),'Cobalt blue' if k%3==0 else 'Pale',rot=(0,0,sgn*.32),parent=rig)
        box('Datum',(.0,.384*sgn,.000128),(2.011,.004,.0002),'Pale',parent=rig)
    text3('Lane ID','0'+str(num),(-.977,0,.000163),.292,'Cobalt blue',rot=(0,0,pi/2),parent=rig,mono=True)
    text3('Lane ID','N A N O',(-.695,0,.000165),.052,'Line work',rot=(0,0,pi/2),parent=rig)
    for i in range(4):
        ring('Turn',(-.117,0,.000147),.501,.0046,'Pale',rig,start=i*90+4,stop=i*90+71,N=37)
    # A precise, squared-off leading edge makes the centre-to-edge ruler unambiguous.
    box('Table  /  top',(1,0,.527),(.8,1.4,.026),'Dove',.00072,parent=rig)
    box('Table  /  skirt',(1,0,.488),(.776,1.39,.061),'Cobalt blue',.006,parent=rig)
    box('Table  /  pinstripe',(.611,-.003,.493),(.002,1.25,.0045),'Flash',.0007,parent=rig)
    for sy in (-1,1):
        for sx in (-1,1):
            leg=obj('Post',p=(1+.31*sx,.602*sy,0),parent=rig)
            for z,r,h,ma in [(.019,.072,.038,'Ultramarine'),(.069,.06,.066,'Cobalt blue'),(.281,.049,.366,'Mist'),(.443,.069,.043,'Gel')]:
                cyl('Trestle',(0,0,z),r,h,ma,.003,parent=leg,N=40)
        for k in range(8):
            box('Table  /  tick',(.72+k*.076,sy*.663,.540042),(.005,.034 if k%4==0 else .011,.00008),'Cobalt blue',parent=rig)
    text3('Test zone','0'+str(num),(1.202,0,.540124),.115,'Pale',(0,0,pi/2),rig,mono=True)
    if num!=22:
        rng=random.Random(num)
        for i,c in enumerate(NAMES):
            obj1=cargo(c,'Test cube  /  '+c,parent=rig,edge=False)
            obj1.location=(.683+rng.uniform(-.031,.073),-.366+.283*i+rng.uniform(-.061,.051),.56)
            obj1.rotation_euler.z=rng.uniform(-1,1)
    return rig
def testlab():
    group('24    /    Qualification lab')
    box('Floor',(0,0,-.23),(30,30,.071),'Gel')
    for i in (-1,1):
        wall=obj('Gallery',p=(.216,5.39*i,0))
        box('Acoustic panel',(0,0,1.34),(9.1,.12,3.691),'Mist',.017,parent=wall)
        for j in range(19):
            box('Fin',(-3.48+.387*j,-.076*i,1.446),(.073,.194,3.09),'Dove',.026,parent=wall)
    for x in (4.16,-2.58):
        root=obj('Wing',p=(x,0,0),rot=(0,0,0 if x<0 else pi))
        box('Partition',(.0,0,1.747),(.19,11.6,4.19),'Pale',.031,parent=root)
        for j in range(-3,4):
            box('Cobalt panel',(.186,1.865*j,1.47),(.144,1.85,3.16),'Ultramarine' if j%2 else 'Cobalt blue',.067,parent=root)
            for k in (-1,1):
                box('Cove',(.258,1.865*j+.843*k,1.423),(.023,.019,2.5),'Flash',.009,parent=root)
            for k in range(4):
                box('White stripe',(.266,1.865*j-.432+.225*k,.834),(.012,.112,.321),'Cloud',.006,(.26,0,0),parent=root)
    group('10    /    Bounce')
    area('Key  /  neutral',(1.116,-1.451,2.432),(.269,.05,.48),1.81,1.093,108,'FFF5EB')
    area('Top  /  diffuser',(.48,.145,3.62),(.237,.213,.14),2.441,4.251,151,'DEECFF')
    area('Rear',(-1.481,-.043,1.914),(.136,0,.312),.541,3.16,91,'DAEFFF')
    area('Fill',(.357,2.929,1.582),(.063,.011,.36),2.173,1.467,89,'F1F5FF')
    area('Scoreboard',(1.419,-.376,2.312),BOARD,.85,1.813,53,'F6F5FF')
def scoreboard():
    group('30    /    Registered layouts')
    origin=obj('R03  /  qualification',p=BOARD,rot=(pi/2,0,pi/2))
    box('Frame',(0,0,-.136),(1.482,1.836,.147),'Dove',.046,parent=origin)
    box('Backplane',(0,0,-.071),(1.411,1.58,.024),'Ultramarine',.009,parent=origin)
    text3('Header','N A N O   /   R 3',(-.437,.846,-.055),.039,'Ultramarine',parent=origin,mono=True)
    text3('Header','5 0   C A S E S',(.445,.846,-.055),.039,'Ultramarine',parent=origin,mono=True)
    cards=[]
    for j in range(50):
        x=(j%5-2)*.274
        y=(4.5-j//5)*.142
        flip=obj('Case '+str(j).zfill(3),p=(x,y,.012),parent=origin)
        cards.append(flip)
        ok=bool(DATA['passed'][j])
        color='Positive' if ok else 'Negative'
        box('Tile',(0,0,0),(.264,.132,.017),color,.006,parent=flip)
        box('Back',(0,0,-.0091),(.257,.125,.0027),'Ice',.001,parent=flip)
        text3('Case  /  number',str(j).zfill(3),(-.042,0,.00942),.053,'Pass mark',parent=flip,mono=True)
        if ok:
            tube('Pass',[(.059,-.001,.0094),(.073,-.015,.0094),(.099,.018,.0094)],.008,'Pass mark',parent=flip)
        else:
            for sign in (-1,1):
                tube('Miss',[(.061,.018*sign,.0094),(.098,-.018*sign,.0094)],.008,'Pass mark',parent=flip)
    return cards
def ruler():
    group('31    /    Centre clearance')
    rail=obj('022  |  measurement origin')
    x=GREEN[0]-EDGE
    for px,name in ((0,'Cobalt blue'),(x,'Line work'),(.035,'Rule')):
        box('Gauge',(px,0,0),(.00102,.198,.00007),name,parent=rail)
    for i in range(38):
        box('Gauge',(i*.001,.042,0),(.00021,.0041 if i%5==0 else .0018,.000085),'Line work',parent=rail)
    for y,d,color in ((-.032,x,'Ultramarine'),(.036,.035,'Rule')):
        box('Dimension',(d/2,y,.000084),(d,.00061,.00004),color,parent=rail)
        for xx in (0,d):
            box('End',(xx,y,.000094),(.00063,.0051,.000045),color,parent=rail)
    for i in range(2):
        box('Centre',(x,0,.04012),(.008,.00082,.00009),'Dove',rot=(0,0,pi/2*i),parent=rail)
    return rail
def build():
    palette('009BFF');task_colors();finish()
    for k in ('green','red','cobalt'):
        bsdf=M[k].node_tree.nodes['Principled BSDF']
        bsdf.inputs['Emission Strength'].default_value=.235
        bsdf.inputs['Specular IOR Level'].default_value=.16
        bsdf.inputs['Roughness'].default_value=.375
        bsdf.inputs['Coat Weight'].default_value=.02
        bsdf.inputs['Base Color'].default_value=(*rgb(dict(green='00AD50',red='E70F22',cobalt='1744FA')[k]),1)
    n=Nano('Nano 022');clones=[]
    for i in (-1,1):
        bot=Nano('Nano 0'+str(i+22))
        clones.append((bot,lambda t,n=i:copy_at(t,n)))
    for j in range(21,24):cell(j)
    testlab();cards=scoreboard();marks=ruler()
    group('32    /    Measured landings')
    cubes=[cargo(k,'Case 022  /  '+k,edge=False)for k in NAMES]
    a=Animation(n,shots,5)
    def extra(a,t,st):
        b=t/BAR
        for ob,k in zip(cubes,NAMES):a.loc(ob,st[k])
        a.rot(cubes[1],st['_rot'])
        a.loc(marks,(EDGE,GREEN[1],HEIGHT+.000164 if round(19.5*BAR*30)<=a.frame<round(22.5*BAR*30) else -3))
        for j,obj1 in enumerate(cards):
            p=7.61+.043*j
            a.rot(obj1,(pi*(1-ramp(b,p,p+.477)),0,0))
            if j in (22,25):
                z=.161*ramp(b,11.35,11.84)*(1-ramp(b,12.6,13.54)) if j==22 else .104*ramp(b,22.2,22.79)*(1-ramp(b,23.53,24.25))
                a.loc(obj1,((j%5-2)*.274,(4.5-j//5)*.142,.012+z))
    a.bake(actor,extra,clones)
    return a
