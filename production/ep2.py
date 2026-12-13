"""From a room photo to a simulated task. Match the dimensions in the Studio demo."""
from motion import *
from loft import *
TITLE='My Room Has Physics'
SLUG='my-room-has-physics'
SIDE=.118
REACH=.229
Y0=-.26
PICK=(-.221,Y0,0)
DOCK=(.372,Y0,0)
TABLE=.574
DROP=.015
TARGET=(-.082,.326,TABLE+.02+DROP)
CUBE=toworld(pos(SIDE,REACH,.02),PICK)
LAND=toworld(pos(*TARGET),DOCK)
def actor(t):
    # The first two shots are a cold open. The room is then rebuilt from measurements.
    base=curve(t,[(0,(-.282,-.26,0)),(2.40,(-.44,-.26,0)),(8.,(-.72,Y0,0)),(21.4,(-.72,Y0,0)),(24,(-.637,Y0,0)),(28.76,PICK),(40.1,PICK),(45.5,DOCK),(51.4,DOCK),(55.7,(-.026,Y0,0)),(58.74,(-.178,Y0,0)),(60,(-.276,Y0,0))])
    head=look(t,[(0,(.15,.71)),(1.35,(.45,.53)),(2.4,(-.34,-.16)),(8,(.39,-.1)),(12,(.91,.15)),(17.34,(-.38,.23)),(18.6,(-.17,.09)),
        (20,(.36,.35)),(22,(.26,.36)),(24,(.14,.08)),(26.45,(.3,.4)),(29.7,(.54,.72)),(31.8,(.66,.76)),(35,(.77,.78)),(38,(.78,.68)),
        (41,(.55,-.14)),(43,(.36,-.21)),(46,(.19,-.16)),(49,(.43,-.31)),(51,(.45,-.19)),(54,(.29,.08)),(55,(.39,-.13)),(57,(.68,-.16)),(59,(.32,.23)),(60,(.15,.71))])
    grip=curve(t,[(0,.11),(3,.25),(18,.12),(23.4,.20),(27,.03),(30.3,OPEN),(34.35,OPEN),(35.16,GRIP),(48.12,GRIP),(49.06,OPEN),(53,OPEN),(55,.21),(60,.11)])
    z=curve(t,[(28.8,.207),(31.36,.113),(34.14,.020),(35.4,.020),(38.54,.212)])
    low=floor_ik(SIDE,REACH+.012*(1-ramp(t,28.8,32.9)),z,grip)
    high=ik(.095,.3,.626,grip,0)
    target=ik(*TARGET,grip,0)
    stow=(.05,.95,-.46,.38,.014,.14)
    right=curve(t,[(0,stow),(2.1,(.11,.96,-.71,.23,0,.23)),(6.,IDLE),(21,stow),(25.2,(.32,1.22,-.43,.34,-.12,.13)),
    (30.4,stow),(34,IDLE),(39,(.17,.94,-.16,.14,0,.04)),(44.4,(.26,1.07,.02,.35,0,.21)),(51.3,(.24,1.1,-.21,.27,.0,.24)),(54.8,stow),(57.6,WAVE),(59.44,stow),(60,stow)])
    left=curve(t,[(0,IDLE),(1.95,(.04,1.11,-.82,.41,0,.29)),(6,stow),(16,stow),(21,IDLE),(23.34,stow),(25.2,(.09,1.34,-1.32,.41,0,.28)),
        (28.8,(.19,1.45,-1.13,.61,0,OPEN)),(41.9,high),(44,high),(46.14,ik(-.082,.304,.626,grip,0)),
        (47.88,target),(49.15,target),(50.85,ik(-.072,.261,.631,OPEN,0)),(53,ik(.087,.253,.624,OPEN,0)),(55.0,(.22,1.24,-1.14,.28,0,.05)),(56.6,stow),(57.94,(.26,1.32,-1.45,.36,.12,.17)),(59.8,IDLE)])
    if 28.8<=t<38.4:left=low
    elif 38.4<=t<41.9:
        # A match cut elides the change of elbow configuration. Hold the payload in frame.
        u=herm((t-38.16)/(41.9-38.16))
        left=ik(mix(SIDE,.095,u),.268+.032*u,.346+.28*u,grip,(1-u)*pi/2)
    if t<=53.0:left=(*left[:5],grip)
    if t<35.16:
        point=CUBE;rot=(0,0,SIDE)
        if 2.4<=t<19.2:point=(*CUBE[:2],-3)
        elif 19.2<=t<20.4:point=(*CUBE[:2],.02+drop(t-19.28,.283,3.45))
    elif t<48.18:
        point=toworld(carried(left),base);rot=(0,sum(left[1:4])-pi/2,left[0])
    else:
        point=(*LAND[:2],TABLE+.02+drop(t-48.18,DROP,4.8))
        rot=(0,-pi/2,TARGET[0])
    return pose_state(left,right,head,base,cube=point,_rot=rot,loft=(0,0,.51),top=(1.13,0,.57),target=(.812,-.06,.59),seam=(.73,-.26,.57),
                      frame=(base[0]+.2,-.157,.348),view=(.08,0,.392))
Q=lens
shots=[
 (0,'Floor level','cube',Q(51,6,.122,65,7,-6,.009),Q(28,12,.234,52,6,0,.025),snap),
 (1.2,'Room reveal','frame',Q(64,17,1.14,40,6,-2,.055),Q(90,29,1.6,36,7,0,.03)),
 (2.4,'Survey','loft',Q(-166,21,3.68,35,8,0,.32),Q(-181,29,4.36,37,8,0,.24)),
 (4.8,'Walls from a photograph','loft',Q(-163,54,7.98,48,8,0,.38),Q(-188,48,7.17,41,7,0,.21)),
 (7.2,'Six metre shell','loft',Q(-203,57,7.78,47,8,-3,.28),Q(-168,62,6.6,46,6,2,.18)),
 (9.6,'Into the room','loft',Q(-150,51,6.8,36,8,2,.05),Q(-152,30,3.25,33,6,0,.09)),
 (12,'Four legs','top',Q(-147,18,1.96,39,6,0,-.12),Q(-176,29,1.83,48,7,0,.035)),
 (14.4,'One top','top',Q(-198,49,2.04,52,8,-4,-.036),Q(-215,35,1.81,45,7,-1,-.058)),
 (16.8,'Five colliders','seam',Q(-76,20,.63,60,4,-3,-.055,0,-.31),Q(-116,8,.488,65,4,1,-.05,0,-.34)),
 (19.2,'Four centimetres','cube',Q(128,7,.38,54,7,1,.006),Q(84,12,.141,67,7,-3,.015),snap),
 (21.6,'One instruction','eye',Q(35,11,.203,63,7,1,.012),Q(-8,16,.306,63,6,0,.02)),
 (24,'Bind the task','frame',Q(62,32,1.16,40,7,-4,.041),Q(98,39,1.275,46,9,0,.032)),
 (26.4,'Drive','name',Q(-26,-6,.549,45,5,-4,.021),Q(27,-2,.457,59,6,3,.042)),
 (28.8,'Reach','cube',Q(70,12,.396,47,8,0,.155),Q(49,7,.241,59,9,1,.083)),
 (31.2,'Parallel jaws','cube',Q(4,6,.217,63,9,0,.046),Q(22,8,.139,69,9,0,.025)),
 (33.6,'Close on red','cube',Q(34,4,.136,72,12,-3,.018),Q(5,3,.111,64,10,0,.015)),
 (36,'Clear the floor','cube',Q(83,12,.202,63,9,2,.031),Q(49,6,.132,62,9,0,.012)),
 (38.4,'Lift','cube',Q(49,6,.132,62,9,0,.012),Q(14,9,.219,60,8,-4,.019)),
 (40.8,'Follow the payload','frame',Q(94,15,1.295,38,8,0,.047,.09),Q(72,17,1.02,40,7,2,.057,.04)),
 (43.2,'Dock','cube',Q(113,11,.397,59,7,-4,-.036),Q(80,13,.513,60,8,0,-.026)),
 (45.6,'The table rim','cube',Q(30,6,.233,63,8,2,.012),Q(3,4,.171,73,10,0,.009)),
 (48,'Release','target',Q(40,4,.143,62,10,0,.005),Q(68,8,.227,67,10,-2,.005)),
 (50.4,'Backing off','target',Q(13,8,.19,64,7,0,.014),Q(11,12,.388,53,7,2,.043)),
 (52.8,'Run evidence','target',Q(47,29,.52,65,6,-3,.06),Q(69,36,.738,56,6,0,.016)),
 (55.2,'Real space to simulation','view',Q(93,32,1.694,38,8,1,.038,.217),Q(102,24,1.537,39,8,-1,.026,.179)),
 (57.6,'Studio','eye',Q(30,9,.297,47,7,1,-.019),Q(9,3,.254,47,7,0,-.021)),
 (58.8,'Back to red','target',Q(7,12,.226,57,8,2,.008),Q(42,5,.122,65,8,-5,.009))]
def build():
    palette('49DFFD');task_colors()
    n=Nano()
    walls,lights,west=loft()
    red=M['red'].node_tree.nodes['Principled BSDF']
    red.inputs['Base Color'].default_value=(*rgb('CE0323'),1)
    red.inputs['Emission Strength'].default_value=.038
    tb,top,legs=oak_table()
    group('23    /    Red cube')
    cube=cargo('red','Red cube  |  40 mm',edge=False)
    # Dimension lines live in the 3D scene so that the orbit preserves parallax.
    guide=obj('Measurement  |  overlay')
    for a,b in [((.73,-.70,.66),(.73,.70,.66)),((.73,-.78,.636),(1.53,-.78,.636)),((.692,-.761,.01),(.692,-.761,.574))]:
        tube('Ruler',[a,b],.006,'Survey',parent=guide)
        for end in [a,b]:ellipsoid('Anchor',end,(.015,)*3,'Survey',parent=guide,N=16)
    text3('Width','1.40 m',(.72,0,.731),.061,'ink',(pi/2,0,-pi/2),guide)
    text3('Depth','0.80 m',(1.13,-.78,.718),.059,'ink',(pi/2,0,0),guide)
    origin={w:w.location.copy()for w in [*walls,*legs,top]}
    a=Animation(n,shots,2)
    def extra(a,t,st):
        a.loc(cube,st['cube']);a.rot(cube,st['_rot'])
        a.loc(west,(-3.04,0,-5 if 2.4<=t<16.8 else 0))
        for i,w in enumerate(walls):
            h=1 if t<4.8 else ramp(t,5.12+.61*i,7.93+.56*i)
            a.loc(w,origin[w]-Vector((0,0,(1-h)*2.72)))
        for i,l in enumerate(legs):
            h=1 if t<4.8 else ramp(t,11.87+.19*i,12.81+.19*i)
            a.loc(l,origin[l]-Vector((0,0,(1-h)*.6)))
        u=ramp(t,13.04,14.39)
        if 4.8<=t<12:h=-1
        elif t<4.8:h=0
        else:h=.55*(1-u)
        a.loc(top,origin[top]+Vector((0,0,h)))
        a.loc(guide,(0,0,0 if 14.4<=t<16.8 else -4))
    a.bake(actor,extra)
    return a
