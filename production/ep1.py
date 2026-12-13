"""Pair programming. A mirrored pickup with two independent revolute grippers."""
from motion import *
from sets import *
TITLE='Codex Got Hands'
SLUG='codex-got-hands'
SOURCE=(-.48,.249,.202)
GOAL=(.634,.258,.268)
def transfer(t,side):
    a=0 if side==1 else 1.5
    grab=t-a
    g=curve(grab,[(25.5,OPEN),(26.4,GRIP),(39-a,GRIP),(40-a,OPEN)])
    sy,sr,sz=SOURCE;dy,dr,dz=GOAL
    if t<29.75:
        z=curve(grab,[(21,.364),(22,.364),(25.1,sz),(26.6,sz),(27.56-.14*a,.317),(29.45-.90*a,.381)])
        yaw=sy;r=sr
    else:
        u=ramp(t,30,35.4)
        yaw=mix(sy,dy,u)
        r=mix(sr,dr,u)-.036*sin(pi*u)
        z=curve(t,[(29.75,.381),(32.5,.426),(35.4,.372),(36,.372),(38.85,dz),(40.2,dz),(42,.382)])
    arm=ik(yaw,r,z,g)
    if grab<26.4:place=SOURCE
    elif t>39:place=GOAL
    else:place=(yaw,r,z)
    cube=pos(*place,side=side)
    return arm,cube,place[0]*side
def actor(t):
    pre1=(.14,1.15,-.04,.20,0,.33)
    pre2=(.16,1.23,-.24,.22,.04,.33)
    fan=(.32,1.36,-1.58,.22,0,-.16)
    fan2=(.12,1.17,-1.43,.27,0,-.16)
    L,pl,al=transfer(t,1);R,pr,ar=transfer(t,-1)
    def take(side,grasp):
        k=.13 if side==1 else -.15
        i=.2 if side==1 else 0
        loose=(.22,1.21,-.71,.20,k,.25)
        return curve(t,[(0,pre1),(.52,pre1),(1.84+i,fan),(2.4+i,fan2),(3.2,(*fan2[:4],k*4,.61)),(3.83,loose),
                  (4.5,pre2),(7.4,pre2),(8.8,loose),(9.6,(.08,.96,-.46,.25,.4,0)),
                  (10.48,(.17,1.21,-.21,.27,-.05,.1)),(12,pre1),(14.1,pre1),(15.7+i,loose),
                  (17.35+i,(.14,1.23,-.25,.32,.03,-.10)),(18.92+i,(.06,1.36,-.57,.31,0,OPEN)),
                  (20.82+i,grasp),(42.3,grasp),(43.72+i,loose),(45.25+i,pre1),
                  (46.67+i,fan2),(47.25+i,loose),(48.5+i,STOW),(49.55,STOW),
                  (51+i,(.24,1.09,-1.52,.27,k*2,-.16)),(52.2+i,(*WAVE[:4],k*4,.56)),
                  (53.15+i,(*fan[:4],-k*3,-.14)),(54+i,(*fan2[:4],k*3,.51)),
                  (55.7+i,loose),(56.4+i,IDLE),(58.2,IDLE),(59.55,pre1),(60,pre1)])
    yaw=curve(t,[(0,0),(2.5,-.08),(3.8,.0),(7.5,.0),(10.4,.0),(11.4,.2),(13.5,-.1),(15.65,0),(45,0),(47.4,.32),(49.55,-.245),(52,.12),(55.4,-.19),(57.9,.13),(59.65,0),(60,0)])
    head=look(t,[(0,(-.44,.29)),(.58,(-.04,-.055)),(1.4,(-.06,-.085)),(2.15,(.16,-.09)),
        (3.4,(.30,.06)),(4.3,(-.12,.12)),(7.8,(.18,.07)),(9.4,(.58,.16)),(11,(-.45,.28)),(13.5,(-.10,-.135)),
        (15.5,(.32,.08)),(17.6,(.02,.33)),(19,(.54,.65)),(20.72,(-.5,.67)),(22.2,(.42,.74)),(25,(.48,.77)),(26.3,(.26,.72)),(27.35,(-.47,.72)),(29.5,(-.15,.42)),
        (31,(.27,.24)),(34.6,(.87,.26)),(35.98,(-.78,.29)),(37.9,(-.78,.4)),(39.4,(.84,.49)),(41,(.86,.45)),(42.2,(.20,.30)),(43.25,(-.8,.32)),
        (45,(-.18,0)),(46.45,(.16,-.11)),(49.7,(-.11,-.11)),(51.1,(.55,-.04)),(53.6,(-.43,-.11)),(55.5,(-.08,.03)),(56.75,(.18,-.12)),(58.25,(-.13,-.17)),(59.95,(-.44,.29))])
    return pose_state(take(1,L),take(-1,R),head,(0,0,yaw),mint=pl,white=pr,_yaw=(al,ar),
                      pair=(pl[0],0,pl[2]),_spread=ramp(t,4.3,5.7)*(1-ramp(t,6.48,7.91)))
Q=lens
shots=[
    (0,'Boot pulse','eye',Q(-20,9,.130,74,10,-5),Q(-3,4,.168,64,8,0),snap),
    (1,'Unfold','body',Q(-5,11,.835,52,7,0,.044),Q(9,19,1.097,44,6,0,.055)),
    (2.5,'Pinch test','left',Q(71,20,.287,53,7,-10,.0,.066),Q(46,7,.219,72,7,1,.0,.088)),
    (4,'From the URDF',(.08,0,.354),Q(12,35,.95,43,6),Q(-21,22,1.52,34,6,0,.036)),
    (6.5,'Assembly lock',(.09,0,.348),Q(-49,42,1.44,42,7,-4,.047),Q(-3,14,.858,47,6,0,0)),
    (8,'Joint detail',(.135,.24,.425),Q(85,29,.359,66,5,5),Q(58,22,.22,65,5,-5,.008,.048)),
    (10,'Dual arms','body',Q(7,55,.73,50,8,-8,.038),Q(-6,29,.866,61,6,0,.048)),
    (12,'Studio on deck','deck',Q(15,81,.397,51,8,3),Q(-7,87,.327,56,8)),
    (14,'Studio Agent','eye',Q(-13,12,.257,64,5,-3,-.004),Q(12,18,.303,64,5,3,.003)),
    (16,'The brief',(.215,0,.284),Q(-13,19,1.07,45,8,0,.044),Q(0,28,.98,47,6,0,.03)),
    (18,'Mint target','mint',Q(19,21,.162,62,6,4),Q(50,15,.101,76,8,-3,.003)),
    (19.5,'Pearl target','white',Q(-54,17,.157,68,7,-3),Q(-16,27,.111,72,7,4)),
    (21,'Line up',(.22,0,.305),Q(-13,64,.77,62,9,0,.045),Q(5,51,.895,66,9,0,.032)),
    (23.5,'Find the first gap','mint',Q(35,15,.252,58,10,4,.067),Q(10,8,.142,69,10,0,.028)),
    (25.5,'Left hinge','mint',Q(8,6,.122,67,10,-2,.015),Q(-9,-1,.118,64,10,1,.018)),
    (27,'Right hinge','white',Q(-16,9,.112,65,10,3,.012),Q(8,3,.157,63,11,-2,.017)),
    (28.5,'Lift in sync','pair',Q(3,5,.481,58,8,0,.045),Q(0,8,.610,54,8,0,.018)),
    (30,'Outward sweep',(.212,0,.323),Q(-17,42,.796,52,8,-6,.041),Q(8,61,.97,49,8,4,.044)),
    (32.5,'Track the payload','mint',Q(64,1,.235,48,6,-5,.049),Q(21,12,.324,60,6,0,.056)),
    (35,'Countermove','white',Q(-28,8,.227,48,7,-2,.036),Q(-60,17,.157,60,9,4,.013)),
    (37.5,'Touch down','mint',Q(52,26,.172,55,9,3,.022),Q(28,11,.137,71,10,0,.018)),
    (39.5,'Let go','white',Q(-33,4,.127,66,10,-2,.014),Q(-59,19,.247,58,8,3,.044)),
    (41.5,'Two for two',(.22,0,.296),Q(16,55,1.14,53,10,4,.042),Q(-8,82,1.14,56,10,0,.048)),
    (44,'Contact check','mint',Q(20,9,.178,58,8,-4,.016),Q(51,3,.122,62,8,0,.009)),
    (45.5,'A clean release',(.18,0,.34),Q(10,16,1.23,39,7),Q(-28,20,1.16,41,7,0,.024)),
    (48,'Read the evidence','name',Q(-22,15,.44,60,4,-6,-.01),Q(13,4,.351,57,5,0,.012)),
    (50,'Second take','body',Q(4,38,1.08,49,7,-4,.06),Q(18,20,1.122,43,7,0,.046)),
    (52,'Wrist flourish','right',Q(-46,34,.348,49,7,4,0,.04),Q(-19,5,.216,60,8,-6,.02,.05)),
    (54,'Creator challenge','body',Q(-23,13,1.26,38,8,0,.07),Q(1,18,.876,54,7,0,.05)),
    (56,'AISLE Studio','body',Q(4,14,.912,52,7,0,.07),Q(9,21,.84,58,8,0,.058)),
    (59,'Back to frame one','eye',Q(4,7,.254,60,9,0),Q(-20,9,.13,74,10,-5))
]
def build():
    palette('48FFCB');task_colors()
    n=Nano();lights=launch()
    group('30    /    Payload')
    cubes=[];pads=[]
    for side,name,letter in [(1,'mint','L'),(-1,'pearl','R')]:
        cubes.append(cargo(name,'Payload '+letter,letter))
        for target in (SOURCE,GOAL):
            p=pos(*target,side=side)
            pads.append(socket(letter+' / pad',p[:2],p[2]-.02,name,.061))
    animation=Animation(n,shots,1)
    power=[l.data.energy for l in lights]
    explode={'head_mount':(0,0,.053),'head_pan':(0,0,.066),'head_tilt':(0,0,.071),
            'base_cover':(0,0,.036),'screen_frame':(0,0,.096),'screen_surface':(0,0,.112)}
    for side,ys in (('left',1),('right',-1)):
        for part,p in [('shoulder',(0,.088*ys,.058)),('upper_arm',(0,.02*ys,.058)),('forearm',(0,0,.047)),('wrist_pitch',(0,0,.051)),('wrist_roll',(.047,0,.029)),('wrist_housing',(.052,0,0)),('wrist_cam',(0,0,.058)),('finger_a',(.04,-ys*.015,0)),('finger_b',(.04,ys*.015,0))]:
            link=side+'_'+part
            # Rest frame axes of this origin's parent.
            parent=n.origins[link].parent
            parentname=next(k for k,v in n.links.items() if v==parent)
            explode[link]=n.rest[parentname].to_3x3().inverted()@Vector(p)
    offsets={link:n.origins[link].location.copy() for link in explode}
    def extra(a,t,d):
        h=ramp(t,16.05,17.82)*(1-ramp(t,47.43,48.33))
        for j,c in enumerate(cubes):
            p=d[['mint','white'][j]]
            a.loc(c,(*p[:2],p[2]-(1-h)*(.31 if t>=39 else .226)))
            a.rot(c,(0,0,d['_yaw'][j]))
        for j,p in enumerate(pads):a.loc(p,(*p.location[:2],(-.31 if j%2 else -.226)*(1-h)))
        for l,pwr in zip(lights,power):
            a.watt(l,pwr*(.35+.65*ramp(t,.055,.48))*(1-.65*ramp(t,59.48,59.95)))
        for link,diff in explode.items():a.loc(n.origins[link],offsets[link]+Vector(diff)*d['_spread'])
    animation.bake(actor,extra)
    return animation
