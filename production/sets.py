from cinema import *
def softbox(rim='70FFF0',key='FFEBDB',fill='A5CFFF',factor=1.):
    group('10    /    Lighting')
    return [
    area('Key  |  silk',(1.02,-.74,1.75),(.1,.05,.31),1.25,.85,66*factor,key),
    area('Fill  |  vertical strip',(.69,1.4,.94),(.08,0,.29),.34,1.55,46*factor,fill),
    area('Edge  |  cool',(-.83,.45,1.22),(.1,-.2,.32),.65,1.35,92*factor,rim),
    area('Edge  |  warm',(-.33,-1.2,.73),(0,0,.31),.38,.94,32*factor,'FF8253'),
    area('Top  |  ceiling',(-.05,0,2.02),(0,0,0),1.4,.75,35*factor,'E2F6FF')]
def slab(n='Stage',floor='141C2A',glaze=.28):
    mat('stage',floor,.34,.35,glaze)
    box(n,(0,0,-.029),(18,18,.058),'stage')
def launch():
    group('20    /    Launch bay')
    air('AFC5DE',.135)
    slab(floor='101823')
    mat('flightdeck','212D3C',.38,.41,.16)
    mat('edge','779BB2',.35,.42)
    mat('wall','17202D',.33,.55)
    mat('lamp','BBEEFF',.28,.05,.1,4.4)
    cyl('Dais  /  top plate',(0,0,-.04494),.92,.09,'flightdeck',.012,N=180)
    for rad,w,c in [(.55,.002,'iron'),(.573,.0011,'edge'),(.78,.003,'carbon'),(.81,.006,'iron'),(.82,.0015,'steel'),(.85,.005,'carbon'),(.898,.002,'ink')]:
        ring('Index  /  '+c,(0,0,0),rad,w,c,N=256)
    for i in range(72):
        a=i*tau/72
        r=.588
        box('Dial  /  index',(r*cos(a),r*sin(a),.00012),(.022 if i%3==0 else .009,.0021,.00021),'ink' if i%9==0 else 'edge',rot=(0,0,a))
    for i in range(8):
        a=i*tau/8
        ring('Power  /  segment',(0,0,.00022),.852,.005,'LED',start=i*45+1,stop=i*45+32,N=32)
        for t in [-.02,.02]:
            x=.789*cos(a+t);y=.789*sin(a+t)
            cyl('Plate  /  fastener',(x,y,.0003),.005,.00058,'iron',N=12)
    for j in [-1,1]:
        for i in range(-4,5):
            r=.08*i
            box('Deck  /  stripe',(.69*j,r,.00012),(.04,.009,.00025),'edge',rot=(0,0,.5))
    # A continuous sweep of architectural light fins frames the launch deck.
    for i in range(64):
        a=tau*i/64;r=2.82
        p=(r*cos(a),r*sin(a),1.45)
        box('Bay  /  baffle',p,(.08,.258,3),'wall',.008,(0,0,a))
        if i%4==0:
            box('Bay  /  strip',((r-.046)*cos(a),(r-.046)*sin(a),.62),(.009,.019,1.12),'lamp' if i%8==0 else 'ink',.003,(0,0,a))
            for j in range(3):
                box('Bay  /  status',((r-.047)*cos(a),(r-.047)*sin(a),1.23+j*.027),(.006,.036,.006),'ink',.001,(0,0,a))
    for r,z,w,m in [(2.6,.04,.016,'ink'),(2.59,.052,.003,'ghost'),(2.62,.4,.004,'iron'),(2.54,1.5,.034,'lamp')]:
        ring('Bay  /  seam',(0,0,z),r,w,m,N=240)
    for i in range(6):
        a=(i+.5)*tau/6
        for j in range(3):
            p=(2.3*cos(a),2.3*sin(a),.18+j*.031)
            box('Power rails',p,(.027,.38,.009),'ink' if j==0 else 'iron',.002,(0,0,a))
    return softbox()

def task_colors():
    for name,body,glow in [('mint','13E9AD','00FFCC'),('red','EF102D','FF152D'),('green','0DE176','00FF77'),('cobalt','174BFF','0D62FF'),('yellow','FFC417','FFCE15'),('violet','8947FF','9B60FF'),('pearl','FBF6E6','FFFBF0')]:
        mat(name,body,.235,.12,.4,.145,glow)
        mat(name+'.edge',glow,.22,.14,.24,2.7)
        mat(name+'.mark',body,.21,.36,.35)
def cargo(color,nm,letter=None,mod=.04,parent=None,edge=True):
    arm=obj(nm,parent=parent)
    r=mod/2
    box(nm+'  |  moulding',(0,0,0),(mod,mod,mod),color,.042*mod,parent=arm)
    if edge:
        for i in range(4):
            az=i*pi/2
            # Screen-printed contact marks sit on the actual cube faces.
            face=obj('Surface  /  print',None,(cos(az)*(r+.000115),sin(az)*(r+.000115),0),parent=arm,rot=(pi/2,0,pi/2+az))
            for j in (-1,1):
                for k in (-1,1):
                    v=.70*r*j;w=.70*r*k
                    tube('Fine  /  corner',[(v*.62,w,0),(v,w,0),(v,w*.62,0)],.037*r,color+'.edge',parent=face)
            if letter:
                text3('Surface  /  ID',letter,(0,0,.000012),.65*r,'snow' if color in ('red','cobalt','violet') else 'graphite',parent=face,extrude=.000008)
        for az in [0,pi/2]:
            box('Surface  /  centre cross',(0,0,r+.00002),(.46*r,.054*r,.000035),color+'.edge',rot=(0,0,az),parent=arm)
    return arm
def socket(name,at,top,color='mint',radius=.07,style='dark',parent=None):
    group('30    /    Payload')
    foot=obj(name,p=(*at,0),parent=parent)
    a='iron' if style=='dark' else 'snow'
    b='graphite' if style=='dark' else 'steel'
    r=radius
    cyl(name+'  /  plinth',(0,0,.009),r*1.1,.018,b,.003,parent=foot)
    cyl(name+'  /  stem',(0,0,(top-.023+.014)/2),r*.72,top-.023-.014,a,.004,parent=foot)
    cyl(name+'  /  inlay',(0,0,top-.035),r*.726,.004,color+'.edge',.0006,parent=foot)
    cyl(name+'  /  tray',(0,0,top-.011),r,.022,b,.002,parent=foot)
    cyl(name+'  /  rim',(0,0,top-.008),r*1.003,.0025,color+'.edge',.00038,parent=foot)
    for i in range(4):ring('Alignment',(0,0,top+.00003),r*.72,.0016,color+'.edge',parent=foot,start=i*90+8,stop=i*90+82,N=35)
    for i in range(4):
        a=i*pi/2+.785
        cyl(name+'  /  stud',(.89*r*cos(a),.89*r*sin(a),top),.002,.0001,'steel',parent=foot,N=6)
    return foot
