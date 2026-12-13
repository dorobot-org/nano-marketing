"""An arcade retelling of the recorded three-cube run. Colour order and landings from the capture."""
from motion import *
from sets import *
TITLE='RGB Speedrun'
SLUG='rgb-speedrun'
BARS=37.5
BEAT=.4
BAR=1.6
START=6.5
NAMES=('red','green','cobalt')
# The Studio world is turned by -90 degrees for the film. The origin is shifted along the table.
REPORT=json.loads((STUDIO/'media'/'nano-three-cubes.json').read_text())
assert REPORT['provider']=='codex' and REPORT['task_success']
CUBES=[REPORT['cubes'][x] for x in ('red','green','blue')]
LAND=[(y,.36-x,.56) for x,y,z in [c['final_position_m'] for c in CUBES]]
PICKS=[(-.377,-.036,0),(-.244,-.353,0),(-.319,.412,0)]
SIDES=(1,-1,1)
ANGLES=(.141,.219,.079)
LIMITS=(.030,.058,.014)
SOURCE=[toworld(pos(ANGLES[i],.232,.02,SIDES[i]),PICKS[i]) for i in range(3)]
GRAB=1.48
RELEASE=6.32
HEIGHT=.54
LIFT=.018
DOCK=[]
for k in range(3):
    p=pos(LIMITS[k],.319,.56+LIFT,SIDES[k])
    DOCK.append((LAND[k][0]-p[0],LAND[k][1]-p[1],0))

def actor(t):
    b=round(t/BAR,9)
    k=int(clamp(math.floor((b-START)/8),0,2))
    u=b-START-k*8
    side=SIDES[k];a=ANGLES[k];d=LIMITS[k]
    pickup=PICKS[k];pl=DOCK[k];retreat=(pl[0]-.119,pl[1],0)
    base=curve(u,[(0,pickup),(2.38,pickup),(5.84,pl),(7.12,pl),(8,retreat)])
    if b<START:
        base=curve(b,[(0,(-.607,-.016,.11)),(2,(-.566,-.016,-.04)),(4.5,(-.498,-.036,.03)),(6.49,pickup)])
    elif b>=30.5:
        base=curve(b,[(30.5,retreat),(32.22,(-.175,-.147,.11)),(34.12,(-.323,-.009,-.114)),(36.42,(-.416,-.041,.026)),(37.5,(-.46,-.011,0))])
    head=look(u,[(-.1,(side*.39,.71)),(1.52,(side*.632,.76)),(2.48,(side*.41,.64)),(3.7,(side*.4,-.066)),(4.55,(side*.088,-.207)),(5.71,(.03,-.187)),(6.39,(side*.521,-.21)),(7.53,(side*.46,-.146)),(8,(-side*.22,-.026))])
    if b<START:
        head=look(b,[(0,(-.21,-.13)),(1.25,(.37,.34)),(2.22,(-.609,.43)),(3.18,(.643,.26)),(4,(.03,-.042)),(4.99,(-.39,-.14)),(6.5,(.39,.71))])
    if b>=30.5:
        head=look(b,[(30.5,(-.22,-.026)),(31.46,(.453,-.09)),(32.87,(-.094,-.15)),(33.82,(.52,-.18)),(34.36,(-.41,.16)),(35.28,(.073,-.078)),(36.46,(-.152,-.16)),(37.5,(-.21,-.13))])
    stand=(.089,1.141,-.307,.39,.07,.197)
    off=curve(u,[(0,stand),(2.53,(.224,.913,-.573,.383,.014,.268)),(5,(.43,.961,-.374,.16,0,.061)),(7.548,stand)])
    grip=curve(u,[(.92,OPEN),(GRAB,GRIP),(RELEASE,GRIP),(6.86,OPEN),(7.95,OPEN)])
    if u<2.5:
        z=curve(u,[(0,.144),(.96,.02),(1.57,.02),(2.59,.19)])
        arm=floor_ik(a,.232+.014*ramp(-u,-.89,0),z,grip)
    elif u<4.08:
        m=herm((u-2.46)/1.62)
        arm=ik(mix(a,.131,m),.251+.047*m,.308+.311*m,grip,(1-m)*pi/2)
    else:
        yaw,r,z=curve(u,[(4.08,(.131,.298,.619)),(5.13,(.134,.302,.628)),(5.83,(d,.319,.611)),(6.27,(d,.319,.56+LIFT)),(6.94,(d,.319,.56+LIFT)),(7.94,(d,.245,.618))])
        arm=ik(yaw,r,z,grip,0)
    L,R=(arm,off) if side==1 else (off,arm)
    if b<START:
        L=curve(b,[(0,WAVE),(1,(*WAVE[:5],.52)),(2,IDLE),(3.27,(.25,1.44,-1.29,.081,0,OPEN)),(4.45,stand),(6.5,IDLE)])
        R=curve(b,[(0,(*WAVE[:5],.42)),(1,WAVE),(2,(*WAVE[:5],.34)),(3.12,stand),(4.45,IDLE),(6.5,stand)])
    if b>=30.5:
        L=curve(b,[(30.5,arm),(31.97,(*WAVE[:4],-.37,.264)),(33.69,IDLE),(34.41,stand),(35.09,WAVE),(35.53,(*WAVE[:4],.48,.436)),(36.25,(*WAVE[:4],-.19,-.172)),(37.5,WAVE)])
        R=curve(b,[(30.5,stand),(31.31,(*WAVE[:4],.23,.09)),(32.56,stand),(33.02,IDLE),(34.52,WAVE),(35.55,(*WAVE[:4],-.48,.43)),(36.61,(.05,1.29,-1.36,.21,.39,-.126)),(37.5,(*WAVE[:5],.42))])
    locations=[];rotations=[]
    for i in range(3):
        beat=b-START-i*8
        if beat<GRAB:
            locations.append(SOURCE[i]);rotations.append((0,0,ANGLES[i]*SIDES[i]))
        elif beat<RELEASE:
            locations.append(toworld(carried(arm,side),base))
            rotations.append((0,sum(arm[1:4])-pi/2,side*arm[0]))
        else:
            locations.append((*LAND[i][:2],.56+drop((beat-RELEASE)*BAR,LIFT,4.0)))
            rotations.append((0,-pi/2,SIDES[i]*LIMITS[i]))
    return pose_state(L,R,head,base,**dict(zip(NAMES,locations)),_rot=rotations,target=locations[k],
        path=(base[0]+.158,base[1]+side*.058,.364),result=(.68,.085,.559),pad=(.71,.024,.53),
        lineup=(-.092,.08,.12),wide=(.144,.037,.384),final=(-.109,-.024,.372))
Q=lens
shots=barcuts(BARS,[
 (0,'RGB  /  ready','eye',Q(13,23,.156,48,7,-8,.007),Q(-22,7,.321,39,7,5,-.025),snap),
 (.75,'R','red',Q(50,9,.164,47,8,5,.016),Q(-9,14,.109,52,8,-4,.011)),
 (1.25,'G','green',Q(-40,11,.162,51,7,-4,.016),Q(-12,26,.101,59,7,4,.007)),
 (1.75,'B','cobalt',Q(75,19,.163,43,6,4,.009),Q(34,34,.109,49,7,-4,.006)),
 (2.25,'The order matters','lineup',Q(7,59,1.847,31,8,-8,.092),Q(-17,73,1.896,32,8,3,.067)),
 (3.5,'Codex selection','body',Q(38,21,1.176,33,8,2,.097),Q(10,45,.889,42,7,-3,.059)),
 (5.5,'Countdown','deck',Q(12,78,.542,43,6,5,.011),Q(-4,86,.328,56,6,-2,.007)),
 (6.5,'Round 1  /  reach','red',Q(54,16,.351,43,9,-4,.101),Q(24,9,.175,54,9,1,.037)),
 (7.5,'Grip  /  red','red',Q(19,5,.131,59,10,0,.012),Q(-6,5,.112,65,9,-3,.008)),
 (8.25,'Up  /  red','red',Q(34,4,.134,58,8,-5,.022),Q(62,11,.232,47,8,4,.025)),
 (9,'Drive  /  red','target',Q(43,14,.251,48,7,2,.016),Q(20,24,.383,43,6,-6,.002)),
 (10.5,'First lap','path',Q(107,49,1.219,34,7,6,-.035,.109),Q(72,28,.934,33,6,-5,-.024,.051)),
 (12,'Final approach','red',Q(11,13,.286,56,6,3,-.017),Q(29,6,.159,68,8,-1,-.006)),
 (12.75,'Drop  /  red','red',Q(69,5,.129,59,9,-5,-.002),Q(91,56,.301,47,8,0,.002),herm),
 (14.5,'Round 2  /  right arm','green',Q(-43,39,.451,39,8,7,.129),Q(-71,6,.165,54,9,-3,.025)),
 (15.5,'Grip  /  green','green',Q(-29,5,.118,62,11,-1,.018),Q(4,9,.142,57,10,2,.014)),
 (16.25,'Lift  /  green','green',Q(-54,6,.162,54,8,-4,.032),Q(-31,14,.202,52,8,0,.023)),
 (17,'Onboard RGB','green',Q(-4,27,.312,51,7,-4,.009),Q(-73,22,.503,41,7,4,-.02)),
 (18.75,'Race  /  second line','path',Q(-84,20,.993,31,6,-4,.035),Q(-108,34,1.194,39,7,3,.013,.164)),
 (20.1,'The green payload','green',Q(-59,15,.217,64,8,5,-.012),Q(-19,4,.131,58,10,-2,.003)),
 (21,'Drop  /  green','green',Q(-21,27,.147,53,8,-1,.011),Q(42,55,.392,46,8,3,.001,-.002,.092)),
 (22.5,'Round 3  /  last cube','cobalt',Q(30,4,.213,55,9,-3,.048),Q(52,11,.17,62,10,1,.022)),
 (23.5,'Grip  /  blue','cobalt',Q(22,4,.117,62,9,2,.013),Q(-3,7,.128,52,8,0,.017)),
 (24.23,'The third lift','cobalt',Q(16,13,.194,57,8,-4,.016),Q(52,7,.159,56,9,4,.009)),
 (25,'Full throttle','cobalt',Q(54,7,.161,55,8,3,.009),Q(6,22,.373,54,8,-5,.007)),
 (26.5,'Racing line','path',Q(28,78,.976,32,8,9,.038,.084),Q(-10,68,1.022,37,7,-5,.074,.129)),
 (27.75,'Room to land','result',Q(67,26,.451,43,9,3,.032,-.069),Q(22,13,.333,51,7,0,.041,-.029)),
 (28.5,'Close call','cobalt',Q(1,5,.118,67,8,-2,.012),Q(2,6,.104,65,9,0,.004)),
 (29.5,'Three settled','result',Q(31,34,.333,53,9,3,.027),Q(3,79,.478,48,8,0,.036)),
 (30.5,'Finish line','result',Q(-28,29,.428,52,8,-3,.035),Q(3,6,.538,49,8,4,.057)),
 (32,'Evidence  /  Codex','wide',Q(113,36,1.797,39,7,-4,.083,.097),Q(80,53,1.689,33,7,0,.016,.019)),
 (34,'The scoreboard','eye',Q(32,22,.365,46,6,4,.022),Q(-12,4,.197,54,7,-3,-.01)),
 (35.5,'Your move','final',Q(12,35,1.211,34,6,-3,.041,-.146),Q(-3,61,1.299,37,8,0,.019,-.074)),
 (37,'Next round','eye',Q(-9,7,.311,51,7,0,-.01),Q(13,23,.156,48,7,-8,.007))])
def arena():
    group('20    /    Colour circuit')
    air('BBD4FF',.236)
    mat('Concrete','8696AA',.42,.27,.08,noise=(137,.00041,.37))
    mat('Pearl grid','E7EAF1',.36,.26,.24)
    mat('Tarmac','384655',.37,.27,.26,noise=(182,.0002,.18))
    mat('Touch pad','1B2738',.29,.29,.24)
    mat('Score glass','121825',.28,.35,.27)
    mat('Rubber beam','17202B',.32,.32,.21)
    mat('Cool white','EFFDFF',.21,.08,.18,3.9)
    mat('Royal','254CF4',.46,.13,.15)
    mat('Shell','D4D9E4',.28,.14,.44)
    mat('Light bronze','D3A847',.25,.4,.36)
    # Painted racing court and a pair of checkerboard sidelines.
    box('Playfield',(0,0,-.033),(21,21,.066),'Tarmac')
    for i in (-1,1):
        for y,w,ma in [(1.14,.036,'Pearl grid'),(1.207,.011,'Cool white'),(1.3,.158,'Rubber beam')]:
            box('Out of bounds',(0,y*i,.00013),(6.8,w,.00022),ma)
        for k in range(-42,43):
            box('Checker',(k*.079,i*(1.261+.079*(k%2)),.00033),(.079,.079,.00011),'Pearl grid')
        for j in range(7):
            x=.278-.212*j
            box('Mark',(x,.976*i,.00022),(.071,.013,.00033),'Pearl grid',rot=(0,0,-.81*i))
        for j in (-1,1):
            box('Trim  /  corner',(1.518*j,.066*i,.0002),(.008,1.71,.00037),'iron')
    for i,name in enumerate(NAMES):
        x,y,z=SOURCE[i]
        for p,r in enumerate([.082,.093,.156]):
            for j in range(4):ring('Starting mark',(x,y,.00037),r,.0029 if p!=1 else .0067,name+'.edge' if p==1 else 'Pearl grid',start=j*90+1,stop=j*90+78,N=24)
        for j in (-1,1):
            for k in (0,1):
                box('Starting mark',(x+.206+k*.061,y+.016*j,.00011),(.012,.051,.00026),name+'.edge',rot=(0,0,-.76*j))
        text3('Racer','0'+str(i+1),(x-.117,y,.00027),.022,'snow',rot=(0,0,pi/2),mono=True)
    # Chamfered finish table with short concentric dampers.
    group('21    /    Finish line')
    box('Drop zone',(1,0,HEIGHT-.026),(.8,1.4,.052),'Touch pad',.005)
    box('White fascia',(1,0,HEIGHT-.066),(.795,1.382,.057),'Shell',.011)
    box('Subframe',(1,0,HEIGHT-.109),(.734,1.315,.038),'iron',.009)
    for i in range(16):
        for j in range(2):
            box('Finish  /  checker',(.6+.018*(j+.5),.294-.036*i,.540043),(.018,.036,.000052),'Pearl grid' if (i+j)%2==0 else 'graphite')
    for i in range(3):
        box('Finish  /  light',(.59925,.456*(i-1),HEIGHT-.023),(.0019,.414,.012),NAMES[2-i]+'.edge',.0004)
    for v in (-1,1):
        for u in (-1,1):
            support=obj('Strut',p=(1+.281*u,.563*v,0))
            for z,r,h,ma in [(.014,.094,.028,'Rubber beam'),(.041,.087,.025,'iron'),(.064,.078,.027,'Shell'),(.244,.061,.335,'steel'),(.365,.075,.073,'Rubber beam'),(.405,.087,.027,'Pearl grid')]:
                cyl('Suspension',(0,0,z),r,h,ma,.003,parent=support,N=48)
            for k in range(9):
                ring('Suspension',(0,0,.09+.0245*k),.067,.013,'steel' if k%3 else 'Pearl grid',parent=support,N=50)
    for i,(px,py) in enumerate(((1.013,.46),(1.013,.0),(1.013,-.46))):
        name=NAMES[i]
        for j in range(4):
            box('Lap stripe',(px-.084+j*.049,py,.540134),(.021,.21,.00016),name if j!=3 else 'snow',rot=(0,0,-.25))
    group('22    /    Grandstand')
    for k in range(4):
        root=obj('Bank '+str(k),rot=(0,0,k*pi/2))
        box('Backdrop',(3.45,0,1.54),(.19,6.95,3.29),'Concrete',.014,parent=root)
        box('Skirt',(3.31,0,.12),(.27,6.8,.24),'Score glass',.027,parent=root)
        box('Cove',(3.174,0,.133),(.011,6.579,.034),'Cool white',.004,parent=root)
        for j in range(-4,5):
            y=j*.706
            name=NAMES[(4-j)%3]
            root2=obj('Bank  /  tile',p=(0,y,0),parent=root)
            box('Light bank',(3.287,0,1.229),(.127,.695,1.896),'Pearl grid' if j%2==0 else 'Shell',.033,parent=root2)
            box('Colour panel',(3.21,0,1.014),(.037,.599,1.221),name,.018,parent=root2)
            box('Signal',(3.184,0,1.004),(.011,.533,.611),'Score glass',.005,parent=root2)
            # A seven-segment display built as 3D light bars.
            value=(4-j)%3+1
            for ix,(x,z,flag) in enumerate([(0,.184,0),(.113,.092,1),(.113,-.092,1),(0,-.184,0),(-.113,-.092,1),(-.113,.092,1),(0,0,0)]):
                active=ix in ({1,2},{0,1,3,4,6},{0,1,2,3,6})[value-1]
                box('Digit',(3.174,-x,z+1),(.012,.033 if flag else .185,.156 if flag else .034),name+'.edge' if active else 'graphite',.004,parent=root2)
            for h,w in ((.56,.29),(1.551,.423),(1.848,.536)):
                box('Stripe',(3.178,0,h),(.009,w,.027),'Cool white',.002,parent=root2)
        box('Cornice',(3.221,0,2.276),(.246,6.8,.151),'Rubber beam',.017,parent=root)
        box('Cornice  /  rail',(3.095,0,2.256),(.079,6.81,.034),'Cool white',.008,parent=root)
    group('10    /    Arena lighting')
    area('Main softbox',(1.256,-.91,2.187),(.018,.019,.311),1.31,.846,67,'FFECDE')
    area('Midday',(-.021,.201,2.72),(-.12,-.02,.01),1.63,1.42,81,'D1E9FF')
    area('Track wash',(.69,2.42,.96),(.07,-.099,.51),.32,1.92,63,'E3F7FF')
    area('Over the shoulder',(-1.539,-.16,1.113),(.07,0,.312),.287,1.42,85,'BDDDFF')
    lights=[]
    for i,c in enumerate(('FF2739','16FF87','2373FF')):
        lights.append(area('Round '+str(i+1),(-.66,-1.79,.585),(-.005,.08,.192),.913,.711,76,c))
    return lights
def build():
    palette('FFF4AD');task_colors()
    n=Nano();lights=arena()
    group('30    /    Three cubes')
    cubes=[cargo(color,'Round '+str(i+1),edge=True) for i,color in enumerate(NAMES)]
    halos=[]
    for i,(x,y,z) in enumerate(LAND):
        halo=obj('Completed  /  '+str(i+1),p=(x,y,HEIGHT+.00029))
        for j in range(4):
            ring('On target',(0,0,0),.032,.00147,NAMES[i]+'.edge',halo,start=j*90+5,stop=j*90+80,N=18)
        halos.append(halo)
    a=Animation(n,shots,4)
    def extra(a,t,st):
        b=round(t/BAR,9)
        for i,c in enumerate(NAMES):
            a.loc(cubes[i],st[c]);a.rot(cubes[i],st['_rot'][i])
            u=b-START-8*i
            a.watt(lights[i],10+89*ramp(u,-.44,.12)*(1-ramp(u,7.53,8.12)))
            fire=ramp(u,6.54,6.75)
            a.size(halos[i],.00001+fire+.092*sin(fire*pi))
    a.bake(actor,extra)
    return a
