"""Kinetic titles and cut-ins. Captures are separate from the illustrative Blender sequences."""
from graphics import *
from blocking import pos,carried,GRIP,OPEN

def small_title(f,t,copy,accent=None,y=253,size=91):
    u=swoop(timed(f.t,t,.179))
    f.wash('top',power=.954 if f.light else .863)
    return f.label(copy,72,y,size,'cond',accent or f.fg,846,opacity=u,slide=u,kern=-.65)
def key(f,t,tag,x,y,keycolor):
    intro=back(timed(f.t,t,.21));w,h=textsize(tag,54,'mono')
    if intro<.04:return
    y+=(1-intro)*24
    f.box((x,y,x+w+54,y+94),keycolor,13)
    f.box((x+4,y+4,x+w+50,y+83),f.ink,9)
    f.label(tag,x+27,y+(86-h)//2,54,'mono',keycolor)
def clamp_angle(f,t,joint,which):
    # This counter is the actual hinge rotation of the display rig, in degrees.
    q=f.state['q'][joint];deg=q*180/pi
    u=swoop(timed(f.t,t,.231))
    f.wash('bottom',False)
    x=72;y=1306
    f.label(which.upper()+' GRIPPER',x,y,31,'mono',MINT,opacity=u)
    f.label(('%+.1f°'%deg).replace('-','−'),x,y+48,103,'black',WHITE,opacity=u)
    x=419;y+=79
    for i in range(29):
        a=(q-OPEN)/(GRIP-OPEN)
        if i/28<u:
            h=48 if i%7==0 else 29
            f.box((x+17*i,y-h/2,x+17*i+7,y+h/2),MINT if a*28>=i else '#405365')
def graph(f,t,index,title,col):
    f.wash('bottom',False)
    x,y=74,1332
    u=swoop(timed(f.t,t,.251))
    f.label(title,x,y,30,'mono',col,opacity=u)
    sig=np.array([r['q'][index]for r in data(f.ep)[max(0,f.i-90):f.i+1]])
    sig=(sig-sig.min())/(np.ptp(sig)+.0001)
    xs=np.linspace(x,x+694,len(sig))
    f.line((x,y+137),(x+694*u,y+137),'#465561',2)
    for j in range(1,len(sig)):
        if j/len(sig)<=u:
            f.line((xs[j-1],y+136-76*sig[j-1]),(xs[j],y+136-76*sig[j]),col,4)
    if u>.99:
        f.dot((x+694,y+136-76*sig[-1]),8,col)
        f.label(str(round(f.state['q'][index]*180/pi))+'°',923,y+68,46,'mono',WHITE,align='right')
def tag_cube(f,p,c,size=47):
    x,y=f.project(p)
    if 61<x<976 and 548<y<1372:
        f.brackets(x,y,size,size,c,.94,4)
def hands(f):
    t=f.t
    if t<4:
        f.brand();f.title(0,'GIVE CODEX|TWO HANDS.',162,first=True)
        if t>=1:f.sub(1,'Can they lift together?','A SIMULATION CHALLENGE',59)
    elif t<8:
        f.brand('BLENDER  /  URDF')
        f.title(4,'MEET|ADORA NANO.',144)
        f.sub(4.436,'Start with the URDF.','28 VISUAL MESHES',55)
    elif t<10:
        f.title(8,[('17',MINT,203),('MOVING JOINTS',WHITE,99)])
        graph(f,8.034,7,'LEFT ELBOW  /  ANGLE',MINT)
    elif t<12:
        f.title(10,'TWO ARMS.|THREE CAMERAS.',135)
        f.anchor('eye',(-268,-147),'HEAD',MINT,swoop(timed(t,10.14)))
    elif t<14:
        f.title(12,'OPEN|STUDIO AGENT.',125)
        f.wash('bottom',False)
        key(f,12.169,'CMD',73,1367,MINT)
        f.label('+',257,1394,50,'mono',WHITE,opacity=swoop(timed(t,12.21)))
        key(f,12.236,'J',302,1367,MINT)
        f.label('on Mac',424,1395,43,'heavy',WHITE,opacity=swoop(timed(t,12.292)))
    elif t<16:
        f.brand('STUDIO AGENT')
        f.title(14,'CODEX OR|CLAUDE CODE.',146)
        f.sub(14.16,'Use your local sign-in.',size=55)
    elif t<21:
        f.brand('TWO-ARM TASK')
        if t<18:
            f.title(16,'THE BRIEF.',146)
        elif t<19.5:
            f.title(18,[('LEFT',MINT,158),('MINT CUBE',WHITE,84)])
        else:
            f.title(19.5,[('RIGHT',WHITE,158),('WHITE CUBE',MINT,84)])
        f.console(16,21,'TRY THIS PROMPT',['Lift both cubes.','One in each hand.'])
    elif t<23.5:
        f.title(21,'RUN IT IN|NEXUS 3D.',141)
        for k in ('mint','white'):tag_cube(f,k,WHITE if k=='white'else MINT,46)
        f.sub(21.09,'Line up the fingers.',size=55)
    elif t<28.5:
        if t<25.5:
            f.brand('ANIMATED DEMO');f.title(23.5,'WATCH|THE GAP.',144)
        elif t<27:small_title(f,25.5,'LEFT CLOSES.',MINT,size=113)
        else:small_title(f,27,'THEN RIGHT.',WHITE,size=113)
        clamp_angle(f,23.5 if t<27 else 27,15 if t<27 else 16,'left' if t<27 else 'right')
    elif t<30:
        f.title(28.5,[('LIFT.',MINT,184)])
    elif t<32.5:
        f.title(30,'MOVE APART.',146)
        q=f.state['q'];a=carried((*q[5:10],q[15]));d=carried((*q[10:15],q[16]),-1)
        space=math.dist(a,d)
        left=f.project('mint');right=f.project('white')
        xa,ya=left;xb,yb=right
        if xa-xb>161:
            f.line((xb,yb+41),(xb,1281),MINT,2);f.line((xa,ya+41),(xa,1281),MINT,2)
            f.arrow((xb,1261),(xa,1261),MINT,4,True)
        f.sub(30.06,f'{space*100:04.1f} cm','CUBE SPACING',75)
    elif t<37.5:
        if t<35:small_title(f,32.5,'HOLD THE MINT CUBE.',MINT,size=93)
        else:small_title(f,35,'MATCH IT ON THE RIGHT.',WHITE,size=88)
    elif t<41.5:
        f.brand('ANIMATED DEMO')
        f.title(37.5,'LAND BOTH.',149)
        if t>=39.5:f.sub(39.5,'Now open the jaws.',size=54)
    elif t<44:
        f.title(41.5,'TWO FOR TWO.',141)
        tag_cube(f,'white',WHITE);tag_cube(f,'mint',MINT)
        f.sub(41.62,'That’s the target.','BLENDER CHOREOGRAPHY',53)
    elif t<48:
        f.title(44,'CHECK YOUR|SIM RUN.',131)
        f.sub(44.173,'Open Evidence. Replay the grip.','AISLE STUDIO',51)
    elif t<50:
        small_title(f,48,'NOW CHANGE THE TASK.',MINT,size=91)
    elif t<54:
        f.brand('YOUR TURN');f.title(50,'MOVE ONE|CUBE BACK.',138)
        f.sub(50.17,'Can your controller adapt?',size=56)
    elif t<56:
        f.title(54,'SHOW US|THE REPLAY.',145)
    elif t<59:
        f.lock(56,59,'Try the two-hand challenge.','Use Codex or Claude Code.','NANO  /  SIMULATION')
    else:
        f.brand()

def edit(f):
    (None,hands,room,night,arcade,seed)[f.ep](f)
    return f.im

@lru_cache(maxsize=2)
def clearance(ep):
    with np.load(ROOT/'assets'/f'clearance{ep}.npz')as data:return data['left']

def dimension(f,p1,p2,caption,delay):
    a,b=f.project(p1),f.project(p2)
    u=swoop(timed(f.t,delay,.549));v=mix(a,b,u)
    if u<.031:return
    f.line(a,v,WHITE,9);f.arrow(a,v,COBALT,5,True)
    if u>.915:
        x,y=mix(a,b,.5);x=clamp(x,155,880);y=clamp(y,441,1445)
        w,h=textsize(caption,34,'mono')
        f.box((x-w/2-23,y-h/2-15,x+w/2+23,y+h/2+15),COBALT,6)
        f.label(caption,x,y-h/2,34,'mono',WHITE,align='center')

def survey_clip(f,table=False):
    # The saved 24 fps walkthrough has very small marks at phone size.
    # Accent only the vertices already marked in the recording.
    if table:
        origin=9.6;source0=660.75;rate=11/12
        bounds=(186,316,764,700);base=(186,316)
        points=[(669,56,116),(680,192,80),(691,511,105),(702,462,165)]
        accent='#4EF4F9'
        label='STUDIO CAPTURE  /  SURVEY & ASSETS'
    else:
        origin=2.4;source0=225;rate=4/3
        bounds=(110,188,887,720);base=(18,138)
        points=[(237,304,160),(261,677,160),(285,677,399),(309,304,399)]
        accent='#FFB735'
        label='STUDIO CAPTURE  /  SCENE'
    elapsed=f.i-round(origin*30)
    sample=source0+elapsed*rate
    span=(source0/24,(source0+71*rate)/24)
    x,y,w,h=f.insert(origin,origin+2.4,'loft',bounds,label,span,1.036,870,910)
    if table and round(sample)>=713:
        # The recorded cursor refines the first vertex.
        points[0]=(713,69,121)
    for tick,cx,cy in points:
        if round(sample)<tick:continue
        p=(x+w*(cx+base[0]-bounds[0])/(bounds[2]-bounds[0]),y+h*(cy+base[1]-bounds[1])/(bounds[3]-bounds[1]))
        a=clamp((sample-tick)/(rate*7))
        if a<1:
            r=16+19*herm(a);line=max(1,round(5*(1-a)))
            f.dot(p,r,None,'#24222A',line+2)
            f.dot(p,r,None,accent,line)
        f.dot(p,9.8+2*(1-a),accent,'#201B1C',3)
        f.dot(p,3.2,WHITE)

def room(f):
    t=f.t
    if t<2.4:
        f.brand();f.title(0,'MY ROOM|HAS PHYSICS.',162,first=True)
        f.sub(.29,'From photos to a robot sim.',size=54)
    elif t<4.8:
        survey_clip(f)
        f.brand('ROOM PHOTO')
        f.title(2.4,'MARK FOUR|CORNERS.',138)
        f.sub(2.56,'Trace the back wall.',size=54)
    elif t<7.2:
        f.title(4.8,'SET THE|ROOM SIZE.',132)
        f.sub(4.95,'Watch the walls go up.',size=51)
    elif t<9.6:
        f.brand('3D ROOM')
        f.title(7.2,[('6 × 6 m',TANGERINE,171)])
        dimension(f,(-2.776,-2.86,.023),(-2.776,2.86,.023),'6 m',7.213)
    elif t<12:
        survey_clip(f,True)
        f.title(9.6,'OUTLINE|THE TABLE.',138)
        f.sub(9.81,'Mark the edges in the photo.',size=51)
    elif t<14.4:
        f.title(12,'FOUR LEGS.|ONE TOP.',142)
        f.sub(12.25,'Five shapes for collisions.',size=51)
    elif t<16.8:
        f.brand('MEASUREMENTS')
        f.title(14.4,[('1.4 × 0.8 m',TANGERINE,150),('TABLETOP',f.ink,86)])
    elif t<19.2:
        f.title(16.8,[('57.4 cm',TANGERINE,159),('HIGH',f.ink,93)])
        f.sub(16.99,'That’s a long lift for Nano.',size=54)
    elif t<21.6:
        f.title(19.2,[('4 cm',TANGERINE,159),('RED CUBE',f.ink,99)])
    elif t<24:
        f.brand('TASK')
        f.title(21.6,'GIVE NANO|A JOB.',135)
        f.console(21.6,24,'TASK INSTRUCTION',['Put the red cube','on the table.'])
    elif t<26.4:
        f.title(24,'RUN THE|SIMULATION.',130)
        f.anchor('cube',(174,-189),'RED CUBE',TANGERINE,swoop(timed(t,24.031)),True,31)
    elif t<28.8:
        f.brand('NEXUS 3D');small_title(f,26.4,'DRIVE TO THE CUBE.',size=104)
    elif t<31.2:
        f.title(28.8,'CAN IT|REACH?',149)
    elif t<36:
        h=clearance(2)[f.i]*1000
        f.brand('FINGERTIP  /  3D')
        f.title(31.2,[(f'{h:.1f} mm',TANGERINE,158),('ABOVE THE FLOOR',f.ink,81)])
        if t>=33.6:
            # Keep the floor contact and both fingertips above the caption fade.
            f.im.paste(f.bg,(0,0,W,H),matte(0,451,600,.933,True))
            f.shadowed.add('bottom')
            f.sub(33.6,'Just enough room to grip.',size=53)
    elif t<38.4:
        f.title(36,'GOT IT.',147)
    elif t<40.8:
        small_title(f,38.4,'TURN THE WRIST.',size=109)
    elif t<43.2:
        f.brand('ANIMATED DEMO');f.title(40.8,'TO THE TABLE.',127)
    elif t<45.6:
        f.title(43.2,'CLEAR|THE EDGE.',139)
    elif t<48:
        small_title(f,45.6,'LOWER IT SLOWLY.',size=105)
    elif t<50.4:
        f.title(48,'LET GO.',154)
    elif t<52.8:
        f.title(50.4,'DID IT|STAY PUT?',145)
    elif t<55.2:
        f.insert(52.8,55.2,'loft',(27,207,480,470),'STUDIO CAPTURE  /  EVIDENCE',(108.45,111.18),1.04,850,929)
        f.brand('REFERENCE RUN');f.title(52.8,[('PASSED.',TANGERINE,163)])
        f.sub(52.95,'6,988 physics ticks.','RECORDED SIMULATION',58)
    elif t<57.6:
        f.title(55.2,'NOW TRY|YOUR ROOM.',142)
        f.sub(55.3,'Start with a photo.',size=53)
    else:
        f.lock(57.6,60,'Build your own sim.','Try Claude Code in Studio.')

def oak_observation(f,which,lo,hi):
    label='HEAD'if which=='head'else 'RIGHT WRIST'
    rect=f.insert(lo,hi,LOW/(which+'.png'),None,'RECORDED RGB  /  TICK 4,780',None,1.046,847,961)
    x,y,w,h=rect
    v=swoop(timed(f.t,lo+.249,.924))
    if f.t>lo+.249:
        for start,stop in ([(0,471)] if which=='head' else [(0,208),(250,472)]):
            end=min(v*480,stop)
            if end<=start:continue
            def edge(u):return 165-u*.0206 if which=='head'else 265-u*.113
            def screen(u):return (x+w*u/480,y+h*edge(u)/360)
            f.line(screen(start),screen(end),LIME,5)
            f.dot(screen(end),7,LIME)
    f.title(lo,[('CAMERA 01' if which=='head'else 'CAMERA 02',WHITE,77),(label,LIME,145)])
    f.sub(lo+.14,'Oak brightness      78 / 255',size=51)

def brightness(f,lo):
    f.soften(.89)
    f.im.paste('#060618',(0,0,W,H),Image.new('L',(W,H),92))
    f.brand('SEED 43')
    f.title(lo,'THE FILTER|MISSED IT.',135)
    start=100;w=798
    ph=swoop(timed(f.t,lo,.76))
    for j,(value,desc,col) in enumerate([(78,'MEASURED',ALERT),(88,'MINIMUM',LIME)]):
        y=738+229*j
        f.label(desc,start,y,38,'mono',WHITE)
        f.label(str(value),start+w,y-17,71,'black',col,align='right')
        f.box((start,y+84,start+w,y+124),'#34364D',5)
        if ph>.001:f.box((start,y+84,start+w*(value/255)*ph,y+124),col,5)
    f.sub(lo+.223,'The table was too dim.','MEDIAN OAK BRIGHTNESS  /  0–255',57)

def night(f):
    t=f.t
    B=60/35
    before=lambda b:f.i<round(30*b*B)
    if before(2):
        f.brand('SEED 43')
        f.title(0,'MY ROBOT|LOST A TABLE.',158,first=True)
        f.sub(.33,'It was right there.','SIMULATION RECONSTRUCTION',58)
    elif before(4):
        f.title(2*B,'THE GRIP|WORKED.',142)
        f.sub(2.16*B,'Nano picked up the red cube.',size=52)
    elif before(6):
        f.title(4*B,'WHERE’S|THE EDGE?',143)
        if not before(5):f.sub(5*B,'Still searching…',size=54)
    elif before(8):
        f.brand('ORIGINAL RUN')
        f.title(6*B,['DOCKING',('TIMEOUT.',ALERT)],146)
        f.sub(6.1*B,'6,678 physics ticks.','NEXUS 3D  /  SEED 43',62)
    elif before(10):
        f.brand('STUDIO AGENT')
        f.title(8*B,'ASK|CLAUDE CODE.',139)
        f.console(8*B,10*B,'EXAMPLE PROMPT',['Why did seed 43','time out after pickup?'])
    elif before(11):
        f.title(10*B,'CHECK BOTH|CAMERAS.',137)
    elif before(12.25):
        oak_observation(f,'head',11*B,12.25*B)
    elif before(13.5):
        oak_observation(f,'right_wrist',12.25*B,13.5*B)
    elif before(15.5):
        brightness(f,13.5*B)
    elif before(18):
        f.title(15.5*B,[('10 LEVELS',WHITE,141),('TOO DARK.',ALERT,139)])
        if not before(16.5):f.sub(16.5*B,'The code ignored the edge.',size=55)
    elif before(19.5):
        f.brand('REVISED CONTROLLER')
        f.title(18*B,'RERUN|SEED 43.',151)
        f.sub(18.12*B,'Same room. Same lighting.',size=54)
    elif before(21.5):
        f.title(19.5*B,'RETRY IN|LOW LIGHT.',144)
        f.sub(19.62*B,'Keep the contrast check.',size=54)
    elif before(23):
        f.title(21.5*B,'MATCH THE EDGE|IN BOTH VIEWS.',116)
        f.sub(21.61*B,'Head camera + right wrist.',size=52)
    elif before(24.5):
        f.brand('STEREO ESTIMATE')
        f.title(23*B,[('54.1 cm',LIME,165),('TABLE HEIGHT',WHITE,84)])
        f.sub(23.13*B,'48.3 cm from the base.',size=54)
    elif before(27.5):
        f.title(24.5*B,'TABLE|FOUND.',153)
        if not before(26):f.sub(26*B,'40 low-light detections.','REVISED RUN  /  SEED 43',51)
    elif before(29):
        small_title(f,27.5*B,'OVER THE EDGE.',LIME,size=112)
    elif before(30.5):
        f.title(29*B,'RELEASE.',151)
    elif before(31.5):
        f.title(30.5*B,[('87.3 mm',LIME,159),('INSIDE THE EDGE',WHITE,79)])
    elif before(33):
        f.brand('NEXUS 3D  /  PASS')
        f.title(31.5*B,'100 / 100|FINAL TICKS.',137)
        f.sub(31.6*B,'The cube stayed in contact.',size=54)
    else:
        f.lock(33*B,60,'Open Evidence.','Try Diagnose & Fix.','DEBUG WITH CLAUDE CODE')

@lru_cache(maxsize=1)
def rgb_result():return json.loads((STUDIO/'media/nano-three-cubes.json').read_text())
def number_chip(f,tag,i,p):
    x,y=f.project(tag)
    if 54<x<987 and 623<y<1377:
        k=back(p);rad=34*max(0,k)
        if rad<1:return
        f.dot((x,y+4),rad+3,'#070F22');f.dot((x,y),rad,ALE[i])
        if k>.911:f.label(str(i+1),x,y-15,39,'ink',NIGHT,align='center')
def scorebar(f,now,round_,done):
    # Start the shade below the pinch so the colour remains visible as the claws close.
    f.im.paste(f.bg,(0,0,W,H),matte(0,504,678,.932,True))
    f.shadowed.add('bottom')
    x=74;y=1374
    f.label('ON THE TABLE',x,y,33,'mono',WHITE)
    f.label(f'{done} / 3',916,y-16,57,'ink',LEMON,align='right')
    for i in range(3):
        start=x+285*i
        color=ALE[i]
        f.box((start,1442,start+264,1469),'#3F495E',3)
        times=(20.803,33.603,46.403)
        if done>i:
            v=swoop(timed(now,times[i],.292))
            f.box((start,1442,start+264*v,1469),color,3)
        elif round_==i:
            z=((now-times[i])/.40)%1.
            f.box((start,1442,start+264,1469),None,3,color,3)
            f.box((start+5,1447,start+22+29*(1-cos(2*pi*z)),1464),color,2)

def arcade(f):
    t=f.t
    if t<3.6:
        f.brand('NANO  /  04')
        f.title(0,'CAN CODEX|GO 3 FOR 3?',162,first=True)
        if t>=1.2:
            f.wash('bottom')
            for k,word in enumerate(['RED.','GREEN.','BLUE.']):
                u=back(timed(t,1.2+.8*k,.154))
                if u>0:f.label(word,[71,296,648][k],1384+(1-u)*31,84,'race',ALE[k],opacity=clamp(u))
    elif t<5.6:
        f.title(3.6,'FLOOR|TO TABLE.',147)
        f.sub(3.71,'In that exact order.',size=57)
        for i,tag in enumerate(('red','green','cobalt')):number_chip(f,tag,i,timed(t,3.68+i*.147,.256))
    elif t<8.8:
        x,y,w,h=f.insert(5.6,8.8,'rgb',(18,173,606,488),'STUDIO CAPTURE  /  TASK',(1.187,2.437),1.075,845,937)
        f.brand('CODEX RUN')
        f.title(5.6,'ASK CODEX.',148)
        if t>5.896:
            f.brackets(x+.399*w,y+.892*h,.098*w,.085*h,ROYAL,swoop(timed(t,5.91,.385)),6)
        f.sub(5.869,'One controller for all three.','NEXUS 3D  /  SIMULATION',54)
    elif t<10.4:
        n=int((f.i-264)//12);tt=8.8+.4*n
        f.brand('BLENDER  /  URDF')
        u=timed(t,tt,.31)
        f.label(['3','2','1','GO!'][n],74,238,222,'race',LEMON,maxw=838,scale=1.31-.31*swoop(u))
    elif t<48.8:
        k=min(2,(f.i-312)//384)
        lo=10.4+12.8*k;dt=round(t-lo,4)
        if k==1 and 4<=dt<6.8:
            f.insert(27.2,30,'rgb',(196,273,796,723),'STUDIO CAPTURE  /  HEAD RGB',(50.31,55.39),1.034,853,917,line=True)
            f.title(lo+4,'NANO’S VIEW.',137)
        elif dt<1.6:
            f.brand('BLENDER  /  URDF')
            f.title(lo,[(f'ROUND 0{k+1}',WHITE,76),(['RED','GREEN','BLUE'][k],ALE[k],163)])
        elif dt<4:
            word=['PINCH.','RIGHT HAND.','LAST ONE.'][k]
            small_title(f,lo+1.6,word,LEMON,size=127)
        elif dt<6.4:
            if k==0:f.title(lo+4,'UP AND|OVER.',145)
            else:f.title(lo+4,'DON’T|DROP IT.',146)
        elif dt<8.8:
            f.title(lo+(6.8 if k==1 else 6.4),['CLEAR THE RIM.','DODGE RED.','FIND A GAP.'][k],127)
        elif dt<10.4:
            small_title(f,lo+8.8,['EASY…','STEADY…','THIS IS TIGHT.'][k],size=108)
        else:
            inside=rgb_result()['cubes'][('red','green','blue')[k]]['nearest_table_edge_m']*1000
            f.title(lo+10.4,[(['ONE DOWN.','TWO DOWN.','THAT’S THREE.'][k],LEMON,131),(f'{inside:.1f} mm INSIDE',WHITE,79)])
        scorebar(f,t,k,k+int(dt>=10.4))
    elif t<51.2:
        f.brand('CODEX RUN')
        f.title(48.8,'ALL THREE|LANDED.',147)
        f.sub(49.01,'Did they stay there?',size=55)
    elif t<54.4:
        f.insert(51.2,54.4,'rgb',(20,218,493,497),'STUDIO CAPTURE  /  EVIDENCE',(113.64,114.52),1.033,858,918)
        f.title(51.2,[('3 / 3',LEMON,163),('PASSED',WHITE,94)])
        f.sub(51.395,'Each cube held table contact|for the final 100 ticks.',size=48)
    elif t<56.8:
        f.brand('NEXUS 3D  /  SIM')
        f.title(54.4,[('33,462',LEMON,171),('PHYSICS TICKS',WHITE,91)])
        f.sub(54.5,'Zero rejected motor writes.',size=55)
    elif t<59.2:
        f.lock(56.8,59.2,'Can Claude Code match it?','Post your run.')
    else:f.brand('NANO  /  04')

def ruler(f,lo):
    # Two independent world-space measurements on the animated 40 mm green cube.
    track=(.62624031305,.0381362891,.58027)
    x,y=f.project(track)
    u=swoop(timed(f.t,lo,.262))
    if u>.25:f.dot((x,y),14*u,None,COBALT,4)
    f.anchor(track,(-205,-191),'CENTRE',COBALT,u,True,31)
    x1,y1=f.project((.6,track[1]-.038,.54041));x2,y2=f.project((.635,track[1]-.038,.54041))
    f.arrow((x1,y1),mix((x1,y1),(x2,y2),u),TANGERINE,5,True)
def support(f,t0):
    # One unsupported tick in case 025. Only the neighbourhood of the event is drawn.
    f.wash('bottom')
    x0=72;x1=921;y=1395
    u=swoop(timed(f.t,t0,.821));n=min(49,round(u*49))
    f.label('1 tick out of 24,304',x0,1282,53,'heavy',f.ink,838,opacity=u)
    for j in range(n):
        x=x0+j*(x1-x0)/48
        if j==24:
            f.line((x-8.94,y),(x-8.94,y+58),TANGERINE,5)
            f.line((x+8.94,y),(x+8.94,y+58),TANGERINE,5)
            f.dot((x,y+58),10,TANGERINE)
        else:f.line((x-9,y),(x+9,y),ROYAL,5)
def seed(f):
    t=f.t
    B=60/32
    before=lambda b:f.i<round(30*b*B)
    if before(2):
        f.brand()
        f.title(0,['FAILED BY',('8.8 mm.',ROYAL,183)],162,first=True)
        f.sub(.375,'All three cubes landed.','NEXUS SIMULATION  /  R3',58)
    elif before(3):
        f.title(2*B,'WOULD YOU|PASS IT?',142)
    elif before(4):
        f.brand('NANO  /  R3')
        f.title(3*B,'ONE|CONTROLLER.',147)
    elif before(5.5):
        f.title(4*B,[('50 FRESH',ROYAL,150),('LAYOUTS',f.ink,111)])
        f.sub(4.12*B,'Same task. New positions.',size=53)
    elif before(6.5):
        f.title(5.5*B,'RUN THE BATCH.',124)
    elif before(7.5):
        f.title(6.5*B,'OPEN EVIDENCE.',124)
    elif before(9.5):
        f.brand('REGISTERED CASES')
        f.title(7.5*B,'COUNT|THE PASSES.',134)
    elif before(11.5):
        f.title(9.5*B,[('46 / 50',ROYAL,169),('PASSED',f.ink,84)])
        f.sub(9.58*B,'Four cases to debug.','VERIFIED R3 RESULTS',52)
    elif before(12.5):
        f.title(11.5*B,[('CASE 022',TANGERINE,137)])
        f.sub(11.576*B,'Watch the green cube.',size=54)
    elif before(14):
        f.insert(12.5*B,14*B,ARCHIVE/'case-evidence-1440.png',(8,4,685,163),'STUDIO CAPTURE  /  EVIDENCE',None,1.037,858,914)
        f.title(12.5*B,'OPEN THE|CASE LOG.',139)
        f.sub(12.618*B,'Inspect the recorded joints.',size=54)
    elif before(15):
        f.brand('CASE 022')
        f.title(14*B,'GREEN IN|THE GRIP.',136)
    elif before(16.5):
        f.title(15*B,'CHECK THE|OTHER WRIST.',124)
        graph(f,15*B,11,'RIGHT SHOULDER  /  PITCH','#94BAFF')
    elif before(18):
        step=20182 if before(17.206)else 20422
        f.insert(16.5*B,18*B,RAW/f'022-{step}-right_wrist.png',None,'RECORDED RGB  /  TICK '+format(step,','),None,1.026,827,940)
        f.title(16.5*B,'RIGHT WRIST.',119)
        f.sub(16.58*B,'Watch the edge of the table.',size=53)
    elif before(19.5):
        f.brand('CASE 022  /  RESULT')
        f.title(18*B,'THE CENTRE|MATTERS.',136)
        tag_cube(f,'green',ROYAL,104)
    elif before(21):
        f.title(19.5*B,[('26.2 mm',ROYAL,164),('INSIDE THE EDGE',f.ink,82)])
        ruler(f,19.5*B)
        f.sub(19.6*B,'It had to clear 35 mm.',size=54)
    elif before(22.5):
        f.title(21*B,[('8.8 mm',TANGERINE,169),('SHORT.',f.ink,109)])
        ruler(f,21*B)
    elif before(23.5):
        f.title(22.5*B,[('CASE 025',TANGERINE,137)])
        f.sub(22.543*B,'All three cubes passed.',size=54)
    elif before(25):
        f.title(23.5*B,['LOST WHEEL',('SUPPORT.',TANGERINE)],138)
        support(f,23.5*B)
    elif before(26.5):
        f.brand('STUDIO AGENT')
        f.title(25*B,'ASK CODEX OR|CLAUDE CODE.',126)
        f.console(25*B,26.5*B,'EXAMPLE PROMPT',['Fix case 022.','Keep all 46 passes.'])
    elif before(28):
        f.title(26.5*B,'RERUN|ALL 50.',153)
    elif before(29.5):
        f.title(28*B,'CAN YOU|BEAT 46?',154)
        f.sub(28.073*B,'Show us your controller.',size=54)
    else:
        f.lock(29.5*B,32*B,'Take the 50-layout challenge.','Share your replay.','NANO  /  SIMULATION')
