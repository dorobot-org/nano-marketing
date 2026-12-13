"""A low-light investigation. Metric set and verdict from the archived seed 43 comparison."""
from motion import *
from loft import oak_table,timber
from sets import *
TITLE='The Invisible Table'
SLUG='the-invisible-table'
BARS=35
EDGE=.48281935
HEIGHT=.54
OFFSET=.0872651577
TOUCH=EDGE+OFFSET
ARM=(-.115,.321,.579)
DOCK=(TOUCH-pos(*ARM)[0],-.108,0)
DROP=pos(*ARM)[2]-HEIGHT-.02
LAND=toworld(pos(*ARM),DOCK)
def actor(t):
    b=t*BARS/60
    base=curve(b,[(0,(-.168,-.105,.03)),(1.74,(-.087,-.105,.0)),(3.64,(-.03,-.106,.0)),(5.73,(0,-.106,.0)),
                  (8.91,(0,-.106,.0)),(10.03,(.0,-.106,.0)),(17.25,(0,-.106,0)),(19.6,(-.15,-.106,.02)),(21,(0,-.108,0)),(24.3,(0,-.108,0)),
                  (27.33,(DOCK[0]*.73,-.108,0)),(28.56,DOCK),(30.52,DOCK),(32.5,(-.068,-.108,-.055)),(34.37,(-.168,-.105,.044)),(35,(-.168,-.105,.03))])
    head=look(b,[(0,(.26,.14)),(.87,(.068,-.13)),(1.43,(-.5,.02)),(2.67,(.55,-.21)),(3.17,(.18,-.18)),(4.24,(.0,-.16)),
            (5.44,(-.47,-.27)),(6.3,(.68,-.24)),(6.97,(-.32,-.04)),(7.31,(-.32,-.04)),(7.96,(0,-.20)),
            (9.62,(.45,-.09)),(10.36,(-.09,-.195)),(11,(0,-.195)),(16.56,(.0,-.195)),
            (17.52,(-.23,.053)),(18.1,(.57,-.185)),(19.36,(-.12,.066)),(20,(.21,-.205)),(21,(0,-.195)),(24.38,(0,-.19)),
            (26,(.29,-.18)),(27.84,(.091,-.15)),(29.2,(.401,-.27)),(30.84,(.234,-.14)),(32,(.56,-.13)),(33.5,(.088,-.19)),
            (34.25,(.017,-.27)),(35,(.26,.14))],.35)
    ready=(-.46,.479,.024,-1.468,0,.064)
    # A second optic peers across the front edge while the left arm holds the cube.
    right=curve(b,[(0,(*IDLE[:4],0,.21)),(2.08,(.22,1.21,-.38,.16,0,.17)),(3.98,ready),(5.6,(-.79,.64,-.13,-1.4,0,.11)),
        (6.5,(.157,.71,-.22,-1.335,0,-.113)),(8.62,ready),(10.84,(-.48,.57,-.13,-1.385,0,.17)),(16.5,ready),(18.5,(.03,1.31,-.74,.341,0,.081)),
        (19.55,(*IDLE[:4],0,.21)),(20.56,ready),(22.7,(-.34,.654,-.154,-1.388,0,.067)),(24.42,ready),(26.38,(.36,1.12,-.36,.187,0,.18)),
        (31,(.18,1.16,-.34,.23,0,.13)),(32.5,(.19,1.09,-.67,.2,0,.25)),(33.63,(*WAVE[:4],0,.34)),(34.32,(*WAVE[:4],0,-.1)),(35,(*IDLE[:4],0,.21))])
    g=curve(b,[(29.38,GRIP),(29.99,OPEN),(31.78,OPEN),(32.85,.16),(34.71,.22),(35,GRIP)])
    yaw,r,z,tilt=curve(b,[(0,(.18,.302,.47,.31)),(1.65,(.28,.302,.504,.19)),(2.72,(.128,.311,.588,.064)),(4.02,(.28,.285,.572,.032)),
          (5.35,(.18,.27,.579,.043)),(6.88,(.12,.281,.56,.062)),(7.7,(.12,.281,.56,.062)),(8.16,(.102,.29,.559,.06)),
          (10.94,(.21,.301,.58,.046)),(16.4,(.19,.301,.584,.033)),(17.75,(.12,.281,.56,.062)),(19.57,(.18,.302,.47,.31)),
          (21,(.21,.276,.576,.018)),(23.91,(.17,.282,.582,.042)),(25.65,(.23,.291,.624,-.031)),
          (27.88,(-.10,.309,.616,-.013)),(28.52,(-.115,.321,.61,0)),(29.26,(*ARM,0)),(30.13,(*ARM,0)),(30.87,(-.114,.249,.618,.012)),
          (32.42,(.29,.266,.56,.059)),(34.1,(.22,.268,.548,.29)),(35,(.18,.302,.47,.31))])
    left=ik(yaw,r,z,g,tilt)
    if b<=29.40:
        point=toworld(carried(left),base)
        rot=(0,tilt-pi/2,base[2]+yaw)
    else:
        point=(*LAND[:2],HEIGHT+.02+drop((b-29.40)*60/BARS,DROP,5.6))
        rot=(0,-pi/2,ARM[0])
    return pose_state(left,right,head,base,cube=point,_rot=rot,optics=toworld(wrist_optic(right,-1),base),rim=(EDGE,-.03,HEIGHT),
        desk=(EDGE+.296,0,.536),top=(TOUCH,LAND[1],HEIGHT),side=(EDGE,-.681,.503),cross=(EDGE,LAND[1],HEIGHT),
        frame=(base[0]*.73+.212,-.061,.392),corner=(EDGE,.681,.52),pan=(.303,-.064,.45))
Q=lens
shots=barcuts(BARS,[
 (0,'Where did the table go?','pan',Q(110,16,1.67,32,6,3,-.008,.059),Q(84,11,1.467,33,6,-3,-.022,-.044),snap),
 (1,'Optical reflex','eye',Q(-9,18,.179,61,7,-9,.003),Q(-26,19,.127,70,7,0,.002)),
 (2,'The payload','cube',Q(99,8,.263,58,8,-2,.01),Q(55,3,.136,67,9,4,.014)),
 (3,'Still holding','frame',Q(64,53,1.198,40,6,-3,-.029,-.117),Q(89,28,1.058,37,7,2,-.016,-.037)),
 (4,'Approach the rim','rim',Q(125,14,.54,44,6,5,-.008,-.062,.196),Q(104,22,.764,39,8,1,-.034,-.067,.148)),
 (5,'No lock','eye',Q(-53,25,.271,53,5,4,.012),Q(34,23,.259,47,7,-3,.009)),
 (6,'Two eyes searching','optics',Q(5,27,.151,57,7,2,-.003),Q(-7,14,.132,54,6,-5,.004)),
 (7,'Timeout','pan',Q(-75,29,1.06,39,8,-7,-.014),Q(-103,11,1.43,35,7,0,-.021)),
 (8,'Hand off to Claude Code','frame',Q(144,39,1.178,39,6,3,.011),Q(189,60,1.31,42,6,-3,.07)),
 (10,'Into the sensor','eye',Q(26,11,.245,51,6,4,.009),Q(1,10,.049,55,8,0,.0005),herm),
 (11,'Head RGB','eye',Q(.5,10,.055,58,6,0,0),Q(-9,12,.194,65,7,3,.01)),
 (12.25,'Right wrist RGB','optics',Q(12,18,.189,55,8,-6),Q(37,12,.115,56,6,0)),
 (13.5,'One exposure','frame',Q(-109,43,1.18,45,5,0,-.021),Q(-85,18,1.261,39,6,0,.025)),
 (15.5,'The oak sample','corner',Q(136,14,.309,52,6,-4,.008),Q(151,4,.145,54,7,0,.008)),
 (16.5,'Ten levels short','desk',Q(154,34,1.923,42,7,0,-.06),Q(116,14,1.625,34,6,-4,-.069)),
 (18,'Rewind the approach','frame',Q(37,39,.956,37,6,4,-.027),Q(-34,77,1.34,41,6,-7,-.012),herm),
 (19.5,'Find a common edge','eye',Q(14,22,.31,57,6,-1,.012),Q(1,12,.151,61,7,1,.002)),
 (20.5,'Second view','optics',Q(17,19,.095,62,8,0,.003),Q(-8,30,.207,49,7,-3,-.022)),
 (21.5,'The stereo test','pan',Q(-76,59,.981,45,8,1,-.034,-.054),Q(-129,72,1.041,40,7,-3,-.056,-.043)),
 (23,'The edge in 3D','rim',Q(-151,21,1.571,37,7,2,-.069),Q(-97,11,.693,46,7,-2,-.019,-.036,-.16)),
 (24.5,'Same seed','cube',Q(36,13,.151,68,8,-3,.002),Q(89,5,.335,53,7,2,.002)),
 (26,'Repaired approach','pan',Q(111,27,1.55,38,6,4,-.038,.102),Q(80,16,1.111,41,7,-2,-.03,.041)),
 (27.5,'Clearance','cube',Q(10,4,.279,60,8,0,-.027),Q(46,6,.181,68,8,-4,-.01)),
 (29,'Gravity','cube',Q(20,6,.132,68,10,0,-.001),Q(93,13,.18,51,9,2,.004)),
 (30.5,'Inset','top',Q(69,33,.171,59,8,1,.011,-.016),Q(89,79,.292,49,7,0,.005,-.037)),
 (31.5,'Settled','top',Q(-19,8,.214,59,7,2,.029),Q(4,15,.47,44,7,-4,.011)),
 (33,'Find your edge','eye',Q(32,19,.272,46,5,-3,.015),Q(-15,12,.296,44,7,3,.016)),
 (34.25,'Lights return','pan',Q(83,31,1.099,38,7,0,.012,.036),Q(110,16,1.67,32,6,3,-.008,.059))])
def lab():
    group('20    /    Night lab')
    air('7D6ACF',.115)
    mat('Porcelain','28233B',.36,.26,.17,noise=(87,.00034,.36))
    mat('Violet','7837F7',.32,.2,.24,2.4,'873FFF')
    mat('Edge violet','D9BEFF',.29,.2,.12,3.7,'AB76FF')
    mat('Black anodised','171225',.34,.53,.21)
    mat('Fluorescent','32264D',.32,.43,.14)
    mat('Glass slat','1C172F',.21,.36,.12)
    mat('Blade','36185D',.36,.21,.13)
    mat('Lead','323049',.33,.42,.21)
    timber('Top grain','3D200C','98541F',axis='y',scale=1.12)
    timber('Leg grain','422517','8D521B',axis='z',scale=.9)
    timber('Edge grain','43250F','935125',scale=1.11)
    for title in ('Top grain','Leg grain','Edge grain'):
        bsdf=M[title].node_tree.nodes['Principled BSDF']
        bsdf.inputs['Roughness'].default_value=.55
        bsdf.inputs['Specular IOR Level'].default_value=.175
        bsdf.inputs['Coat Weight'].default_value=.012
    box('Dark subfloor',(0,0,-.046),(24,24,.072),'Black anodised')
    for p in range(-3,4):
        for q in range(-3,4):
            box('Resin floor',(.927*p,.927*q,-.02205),(.925,.925,.044),'Porcelain',.002)
    for j in (-1,1):
        for x in range(-7,9):
            x*=.235
            box('Track  /  tick',(x,.811*j,.0002),(.01,.049,.0005),'Lead')
        for y in (1.12,1.143):
            box('Floor  /  rail',(0,j*y,.00032),(5.34,.004,.00065),'Violet' if y>1.12 else 'Black anodised',.0003)
    # High slats interrupt a diffuse violet bank of light behind the robot.
    for i in range(4):
        mount=obj('Wall  |  bay '+str(i),rot=(0,0,i*pi/2))
        box('Wall  /  cavity',(2.95,0,1.01),(.056,5.89,2.5),'Black anodised',.004,parent=mount)
        for u in (-1,0,1):
            y=u*1.91
            box('Wall  /  backlight',(2.918,y,1.05),(.02,1.87,1.869),'Violet' if u!=0 else 'Blade',.005,parent=mount)
            box('Wall  /  pilaster',(2.748,y-.923,1.046),(.22,.11,2.09),'Glass slat',.017,parent=mount)
            for z in (.089,.907,1.737):
                box('Wall  /  fixture',(2.576,y-.92,z),(.091,.143,.024),'Lead',.003,parent=mount)
            for j in range(13):
                box('Slatted shade',(2.702,y,.181+.139*j),(.091,1.775,.116),'Black anodised' if j%3 else 'Glass slat',.008,(0,.48,0),mount)
            for k in range(4):
                box('Alarm',(2.6,y-.924,.501+.037*k),(.001,.034,.017),'ink' if k==2 else 'Lead',.001,parent=mount)
            box('Light track',(2.651,y,.139),(.013,1.654,.009),'Edge violet',.002,parent=mount)
        box('Rack',(2.685,0,1.896),(.179,5.67,.207),'Fluorescent',.005,parent=mount)
        for j in range(6):
            box('Long fixture',(2.593,-2.297+j*.909,1.896),(.025,.699,.061),'Edge violet',.004,parent=mount)
    group('10    /    Night lighting')
    area('Soft key',(1.52,-1.29,1.96),(.21,-.13,.32),1.12,.67,44,'FFDFD1')
    area('Dusk  |  fill',(.779,1.56,.964),(0,0,.31),.36,1.77,30,'AFAFFF')
    area('Edge  |  ice',(-.734,.757,.837),(.16,-.21,.32),.39,.922,72,'995DFF')
    area('Edge  |  horizon',(-.233,-1.43,.817),(0,0,.31),.32,1.32,38,'ED69FF')
    area('Ceiling  |  bounce',(.19,.198,2.21),(.19,0,0),1.24,.942,19,'C6BDFF')
    area('Warm ramp',(1.81,.28,.843),(.406,.05,.466),.18,.783,17,'FFAF50')
    daylight=area('Glare  |  animated',(.743,-.187,1.946),(.748,-.014,.373),.887,1.401,97,'FFF5DF')
    daylight.data.spread=radians(53)
    edge=area('Edge solved',(.27,-.14,.99),(.49,.077,.47),.062,1.16,0,'CBFF3B')
    return daylight,edge
def build():
    palette('C5FF45');task_colors()
    n=Nano()
    daylight,edge=lab()
    tb,top,legs=oak_table((EDGE+.4,0),HEIGHT)
    group('30    /    Low light')
    cube=cargo('red','Seed 43  |  red',edge=False)
    probe=obj('Common edge  |  stereo')
    box('Common edge  |  traced',(0,0,0),(.004,.004,.004),'LED',.0003,parent=probe)
    wave=obj('Scan line')
    box('Scan line',(.0,.0,.0),(.003,1.392,.0005),'ink',.00016,parent=wave)
    # Reconstruct the two angular rays as a cinematic illustration of the camera comparison.
    rays=[]
    for i in range(2):
        beam=obj('Triangulation '+str(i))
        cyl('Projection line',(0,0,.5),.00071,1,'ink',parent=beam,N=10)
        rays.append(beam)
    cursor=ellipsoid('Correspondence',(0,0,0),(.005,)*3,'LED',N=18)
    mark=obj('Inset  |  87.3 mm')
    for i in (0,1):
        box('Inset',(.5*OFFSET,(i*2-1)*.059,0),(OFFSET,.001,.00009),'ink',parent=mark)
        for j in (0,1):
            box('Inset',(j*OFFSET,(i*2-1)*.059,0),(.0017,.013,.00012),'ink',parent=mark)
    for i in (-1,1):
        for j in (-1,1):
            x=OFFSET+i*.036;y=j*.036
            tube('Settle  |  centre',[(x-.014*i,y,0),(x,y,0),(x,y-.014*j,0)],.0012,'LED',parent=mark)
    a=Animation(n,shots,3)
    def extra(a,t,st):
        b=t*BARS/60
        a.loc(cube,st['cube']);a.rot(cube,st['_rot'])
        a.watt(daylight,158*(1-ramp(b,.07,.625)+ramp(b,34.43,35))+12*ramp(b,24,27)*(1-ramp(b,33.5,34.45)))
        energy=ramp(b,21.48,22.16)*(1-ramp(b,24.32,25.26))
        a.watt(edge,8.9*energy)
        start=ramp(b,21.5,21.9)*ramp(-b,-24.62,-24.18)
        solve=ramp(b,21.88,22.8)
        location=(EDGE-.001,-.556+1.12*solve,HEIGHT+.001)
        a.loc(cursor,location);a.size(cursor,.0052*start+.000001)
        for i,key in enumerate(['eye','optics']):
            p=Vector(st[key]);v=Vector(location)-p
            a.loc(rays[i],p);a.rot(rays[i],v.to_track_quat('Z','Y').to_euler())
            a.size(rays[i],(start+.00001,start+.00001,v.length))
        a.loc(probe,(EDGE-.001,-.557*(1-solve),HEIGHT+.00091))
        a.size(probe,tuple(max(.0001,y) for y in (start,283*solve*start,start)))
        a.loc(wave,(EDGE+.80*(1-ramp(b,20.97,22.21)),0,HEIGHT+.00026))
        a.size(wave,.0001+.9999*energy)
        a.loc(mark,(EDGE,LAND[1],HEIGHT+.0005 if round(1800*30.5/BARS)<=a.frame<round(1800*31.5/BARS) else -4))
    a.bake(actor,extra)
    return a
