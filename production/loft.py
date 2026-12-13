"""A daylight room drawn from the oak-table survey in the Studio walkthrough."""
from sets import *
def timber(name,dark,high,axis='x',scale=1):
    if name in M:return M[name]
    m=mat(name,dark,.43,0,.065)
    nt=m.node_tree;n=nt.nodes;l=nt.links
    out=n.get('Principled BSDF')
    tc=n.new('ShaderNodeTexCoord');tc.location=(-950,0)
    xyz=n.new('ShaderNodeVectorMath');xyz.operation='MULTIPLY';xyz.location=(-750,0)
    v=[57*scale]*3;v['xyz'.index(axis)]=3.1*scale;xyz.inputs[1].default_value=v
    l.new(tc.outputs['Object'],xyz.inputs[0])
    grain=n.new('ShaderNodeTexNoise');grain.location=(-510,0)
    grain.inputs['Scale'].default_value=1.45;grain.inputs['Detail'].default_value=4
    grain.inputs['Distortion'].default_value=.72;grain.inputs['Roughness'].default_value=.59
    l.new(xyz.outputs[0],grain.inputs['Vector'])
    tone=n.new('ShaderNodeValToRGB');tone.location=(-240,0)
    for e,x,c in zip(tone.color_ramp.elements,(.155,.794),(dark,high)):
        e.position=x;e.color=(*rgb(c),1)
    l.new(grain.outputs[0],tone.inputs[0]);l.new(tone.outputs[0],out.inputs[0])
    bump=n.new('ShaderNodeBump');bump.location=(-210,-250);bump.inputs['Strength'].default_value=.2;bump.inputs['Distance'].default_value=.00028
    l.new(grain.outputs[0],bump.inputs['Height']);l.new(bump.outputs[0],out.inputs['Normal'])
    return m
def room_finishes():
    mat('Bone','ECE3D9',.78)
    mat('Gesso','FFFAF2',.71)
    mat('Rug','D3BEAB',.96,noise=(178,.0009,.54))
    mat('Sky','D0E3ED',.4,lit=1.65)
    mat('Veil','FAF3DD',.64,lit=.26)
    mat('Felt','877B73',.81,noise=(315,.0014,.6))
    mat('Linen','B59C87',.89,noise=(154,.001,.5))
    mat('Cushion','C7633B',.75,noise=(318,.0009,.49))
    mat('Leaf','4E7133',.39)
    mat('Moss','2B553A',.42)
    mat('Olive','739139',.43)
    mat('Earth','412820',.87)
    mat('Ceramic','D9CEC0',.31,.06,.27)
    mat('Clay','A75438',.65)
    mat('Harvest','FFC26B',.6)
    mat('Mural','153939',.53)
    mat('Skirt','E7E3D8',.49)
    mat('Cord','8D846E',.73)
    mat('Survey','48DDFF',.24,.16,.05,1.9)
    timber('Floor A','AE7853','EDD4A5',axis='y',scale=.57)
    timber('Floor B','AD754E','E5C399',axis='y',scale=.55)
    timber('Floor C','9E6F51','EBC696',axis='y',scale=.58)
    timber('Top grain','92552E','DFAD70',axis='y',scale=1.36)
    timber('Leg grain','975734','DCA666',axis='z',scale=1.22)
    timber('Edge grain','8D532D','EABD81',scale=1.27)
    timber('Walnut','603420','AC6A40',axis='z')
def oak_table(center=(1.13,0),height=.574,width=1.40,depth=.80,dx=.08,dy=.08,segments=True):
    group('22    /    Oak table')
    root=obj('Coffee table  |  1400 × 800',p=(*center,0))
    leaf=.035
    top=box('Tabletop', (0,0,height-leaf/2),(depth,width,leaf),'Top grain',.005,parent=root)
    legs=[]
    for sx in (-1,1):
        for sy in (-1,1):
            legs.append(box('Table leg '+str(len(legs)+1),(sx*(depth/2-dx/2-.008),sy*(width/2-dy/2-.008),(height-leaf)/2),(dx,dy,height-leaf),'Leg grain',.004,parent=root))
        box('Oak apron',(sx*(depth/2-.036),0,-.043),(.036,width-.175,.056),'Top grain',.003,parent=top)
        box('Oak stretcher',(0,sx*(width/2-.036),-.043),(depth-.175,.036,.056),'Edge grain',.003,parent=top)
    return root,top,legs
def rubber_plant(n,p,seed=4,size=1):
    root=obj(n,p=p);root.scale=(size,)*3
    rng=random.Random(seed)
    cyl('Stoneware',(0,0,.175),.12,.35,'Ceramic',.016,parent=root,N=56,r2=.164)
    ring('Stoneware rim',(0,0,.346),.158,.013,'Ceramic',parent=root,N=80)
    cyl('Soil',(0,0,.352),.144,.006,'Earth',parent=root,N=40)
    for j in range(10):
        a=j*tau/10+rng.uniform(-.2,.2);span=rng.uniform(.08,.31)
        h=rng.uniform(.82,1.22)-.8*(span-.25)
        d=Vector((cos(a),sin(a),0))
        def path(t):return d*(.035+span*t*t)+Vector((0,0,.341+(h-.341)*t))
        tube('Stem',[path(t) for t in np.linspace(0,1,8)],rng.uniform(.005,.012),'Moss',parent=root)
        for k in range(9):
            start=path(.4+.59*k/8);b=a+(1 if k%2 else -1)*rng.uniform(.4,1.43)
            if k==8:b=a
            length=rng.uniform(.128,.25)
            along=Vector((cos(b),sin(b),0));cross=Vector((-sin(b),cos(b),0))
            verts=[];faces=[];slope=rng.uniform(-.44,.67)
            for i in range(11):
                u=i*.1;w=length*.20*pow(max(0,sin(pi*u)),.76)
                mid=start+length*u*along+Vector((0,0,length*(.24*sin(pi*u)+slope*u)))
                for offset in [-1,0,1]:
                    verts.append(tuple(mid+w*offset*cross+Vector((0,0,.29*w*abs(offset)))))
                if i:
                    for f in [0,1]:
                        a0=3*(i-1)+f;faces.append((a0,a0+3,a0+4,a0+1))
            leaf=quad('Rubber plant  /  leaf',verts,faces,rng.choice(['Moss','Leaf','Leaf','Olive']),root)
            for face in leaf.data.polygons:face.use_smooth=True
    return root
def armchair(p):
    root=obj('Reading chair',p=p,rot=(0,0,.31))
    for i in (-1,1):
        for j in (-1,1):
            box('Chair  /  dowel',(i*.275,j*.306,.29),(.039,.04,.58),'Walnut',.008,(j*.073,-i*.13,0),root)
        box('Chair  /  arm',(-.02,i*.306,.595),(.656,.06,.039),'Edge grain',.012,(0,-.095,0),root)
        box('Chair  /  brace',(.286,i*.303,.64),(.047,.037,.58),'Walnut',.007,(0,.129,0),root)
    box('Chair  /  slats',(0,0,.309),(.576,.621,.069),'Walnut',.012,parent=root)
    box('Chair  /  seat',(-.038,0,.403),(.599,.561,.144),'Linen',.06,parent=root)
    box('Chair  /  back',(.231,0,.655),(.128,.55,.49),'Linen',.063,(0,.174,0),root)
    box('Chair  /  cushion',(.079,.115,.6),(.205,.327,.297),'Cushion',.097,(.1,.23,.22),root)
    return root
def decor(walls):
    group('21    /    Interior')
    timber('Walnut panel','744026','AD6D46',axis='x')
    mat('Mocha','674E41',.6)
    mat('Sage','8B9B82',.53)
    mat('Enamel','1A5147',.19,.07,.43)
    mat('Plaster','BDB199',.7)
    # A low credenza opposite the casements. Its feet cast long shadows under the doors.
    base=obj('Sideboard  |  timber',p=(.35,.272,-1.3),parent=walls[1])
    for x in (-.87,.87):
        for y in (-.165,.165):
            cyl('Sideboard  /  foot',(x,y,.072),.023,.144,'Walnut',.003,parent=base,N=20,r2=.038)
    box('Sideboard  /  carcass',(0,0,.395),(1.96,.43,.517),'Walnut panel',.009,parent=base)
    box('Sideboard  /  shadow',(0,.215,.395),(1.91,.012,.455),'Earth',.002,parent=base)
    for i in range(4):
        x=(i-1.5)*.473
        box('Sideboard  /  sliding door',(x,.221,.394),(.465,.029,.447),'Walnut panel',.005,parent=base)
        for j in range(15):
            if i==0 or i==3:box('Fluted oak',(x+(j-7)*.03,.237,.395),(.021,.014,.446),'Leg grain',.004,parent=base)
        cyl('Handle',(x+.177*(-1 if i in (0,2) else 1),.262,.43),.014,.042,'Ceramic',.003,(pi/2,0,0),base,N=28)
    def books(parent,p):
        bk=obj('Monographs',p=p,parent=parent)
        for i,m in enumerate(('Sage','Gesso','Mural','Cushion')):
            box('Monograph',(.025*sin(i*2),0,.017+.034*i),(.292-.014*i,.201,.032),m,.003,(0,0,.081*i),bk)
    books(base,(.487,0,.654))
    def vase(parent,name,p,h,r,c):
        # Four closed, stacked surfaces of revolution, with a rolled lip.
        v=obj(name,p=p,parent=parent)
        cyl(name+' / foot',(0,0,h*.07),r*.65,h*.14,c,.007,parent=v,N=56,r2=r*.885)
        ellipsoid(name+' / body',(0,0,h*.365),(r,r,h*.358),c,parent=v)
        cyl(name+' / neck',(0,0,h*.742),r*.495,h*.51,c,.008,parent=v,N=56,r2=r*.34)
        ring(name+' / lip',(0,0,h),r*.35,.012,c,v,N=60)
        cyl(name+' / mouth',(0,0,h+.00012),r*.287,.001,'Earth',parent=v,N=36)
    vase(base,'Oil glaze',(-.61,-.06,.654),.453,.102,'Enamel')
    vase(base,'White slip',(-.395,.067,.654),.238,.087,'Ceramic')
    vase(base,'Balance',(-.796,.056,.654),.153,.084,'Clay')
    for i in (0,1):
        art=obj('Print  |  Tidal',(None),(.14+.627*i,.067,.317),parent=walls[1],rot=(pi/2,0,pi))
        box('Frame',(0,0,0),(.575,.825,.043),'Walnut',.004,parent=art)
        box('Mount',(0,0,.022),(.542,.792,.004),'Gesso',parent=art)
        box('Paper',(0,0,.026),(.431,.639,.001),'Sage' if i else 'Rug',parent=art)
        for j in range(4):
            cyl('Arc',(.0,.107-.074*j,.027+.0012*j),.162,.0008,['Enamel','Mural','Plaster','Harvest'][(j+i*2)%4],parent=art)
    # The fourth wall can be removed for overhead views of the measured room.
    west=obj('Removable wall',p=(-3.04,0,0))
    box('End wall',(0,0,1.3),(.08,6.14,2.6),'Plaster',.005,parent=west)
    box('Baseboard',(.05,0,.053),(.027,6,.106),'Skirt',.003,parent=west)
    for i in range(42):
        box('Slat',(.053,-2.87+i*.053,1.3),(.034,.033,2.6),'Walnut',.004,parent=west)
    wall_unit=obj('Open shelves',p=(.203,.522,0),rot=(0,0,-pi/2),parent=west)
    for z in (.15,.55,.95,1.35,1.75):
        box('Floating shelf',(0,0,z),(2.06,.282,.045),'Walnut panel',.004,parent=wall_unit)
    for x in (-.977,.977,.02):
        box('Shelf cheek',(x,0,.895),(.044,.28,1.76),'Walnut',.003,parent=wall_unit)
    books(wall_unit,(.61,.003,.572));books(wall_unit,(-.41,.005,.172));books(wall_unit,(-.277,0,1.372))
    for x,z,h,finish in [(-.65,.573,.324,'Ceramic'),(-.75,1.373,.276,'Clay'),(-.397,.573,.223,'Enamel'),(.283,.973,.282,'Clay'),(.552,1.373,.218,'Ceramic'),(.642,.173,.248,'Sage')]:
        vase(wall_unit,'Stoneware',(x,0,z),h,h*.33,finish)
    rng=random.Random(847)
    for x,z,n in [(-.852,.973,12),(.18,.173,5),(.547,.973,7),(-.583,.973,6)]:
        for j in range(n):
            h=rng.uniform(.194,.32)
            box('Spine',(x+.039*j,0,z+.5*h),(.035,.18,h),rng.choice(('Sage','Gesso','Felt','Mural','Mocha','Clay')),.003,parent=wall_unit)
    r=rubber_plant('Ficus  |  entry',(.47,-.976,0),seed=43,size=1.35);r.parent=west
    return west

def loft():
    room_finishes()
    group('20    /    Photo survey')
    mat('Backdrop','CCBDAF',.77)
    box('Cyclorama',(0,0,-.136),(190,190,.062),'Backdrop')
    floor=obj('Floor  |  6 m square')
    box('Shadow line',(0,0,-.055),(6.018,6.018,.085),'Walnut',.012,parent=floor)
    rng=random.Random(12)
    for i in range(34):
        x=-3+(i+.5)*6/34
        ends=sorted(set([-3,3]+[float(np.clip(-3+2*j+(i%3)*.659,-3,3))for j in range(0,3)]))
        for start,end in zip(ends,ends[1:]):
            box('Board',(x,(start+end)*.5,-.012),(6/34-.0008,end-start-.0007,.024),rng.choice(('Floor A','Floor B','Floor C')),.0008,parent=floor)
    walls=[]
    for n,p,sz in [('Rear wall',(3.04,0,1.3),(.08,6.17,2.6)),('Right wall',(0,-3.04,1.3),(6,.08,2.6))]:
        wall=box(n,p,sz,'Bone',.006)
        if n=='Rear wall':box('Baseboard',(-.052,0,-1.244),(.026,6,.112),'Skirt',.004,parent=wall)
        else:box('Baseboard',(0,.052,-1.244),(6,.026,.112),'Skirt',.004,parent=wall)
        walls.append(wall)
    win=obj('Left wall  |  two casements',p=(0,3.04,1.3))
    walls.append(win)
    for z,h in [(1.19,.22),(-.976,.648)]:box('Window  /  header',(0,0,z),(6,.08,h),'Bone',.004,parent=win)
    for x,dx in [(-2.67,.66),(0,1.10),(2.67,.66)]:
        box('Window  /  reveal',(x,0,.214),(dx,.08,1.732),'Bone',.003,parent=win)
    box('Baseboard',(0,-.05,-1.244),(6,.026,.112),'Skirt',.004,parent=win)
    for x in (-1.445,1.445):
        for i in (-1,0,1):
            box('Mullion',(x+i*.87,0,.214),(.049,.107,1.732),'Gesso',.004,parent=win)
        box('Sill',(x,-.029,-.643),(1.866,.195,.045),'Gesso',.004,parent=win)
        box('Beam',(x,0,1.061),(1.778,.096,.062),'Gesso',.003,parent=win)
        sky=box('Overexposed garden',(x,.08,.214),(1.80,.025,1.73),'Sky',parent=win)
        sky.visible_shadow=False;sky.visible_diffuse=False
        for i in range(7):
            box('Linen blind',(x,-.081,1.021-i*.043),(1.782,.046,.013),'Veil',.004,(.38,0,0),win)
        for i in (-.67,.67):tube('Drawcord',[(x+i,-.085,.742),(x+i,-.085,1.04)],.002,'Cord',parent=win)
    # A geometric print on the surveyed back wall.
    group('21    /    Interior')
    art=obj('Print  |  Rising',(None),(-.065,.14,.318),parent=walls[0],rot=(pi/2,0,-pi/2))
    box('Frame',(0,0,0),(.80,1.045,.054),'Top grain',.014,parent=art)
    box('Mount',(0,0,.029),(.751,.996,.009),'Gesso',parent=art)
    box('Paper',(0,0,.034),(.60,.84,.001),'Rug',parent=art)
    cyl('Sun',(.071,.137,.035),.168,.001,'Clay',parent=art)
    for i in range(8):
        box('Horizon',(0,-.061-.044*i,.036),(.6,.03,.001),'Mural' if i<5 else 'Harvest',parent=art)
    rubber_plant('Indoor ficus',(2.49,-2.23,0))
    armchair((2.23,-1.23,0))
    for i in (-1,1):
        for j in (-1,1):cyl('Ottoman  /  glide',(2.19+i*.22,1.45+j*.22,.047),.021,.094,'Walnut',.004,N=24)
    box('Ottoman  /  felt',(2.19,1.45,.269),(.623,.63,.409),'Felt',.054)
    box('Ottoman  /  pad',(2.19,1.45,.468),(.639,.639,.082),'Felt',.04)
    west=decor(walls)
    group('10    /    Daylight')
    air('CBDEFF',.19)
    lights=[area('Sun  /  window',(2.59,5.7,2.84),(-.35,-.48,0),1,1,6.3,'FFDFBA','SUN',2.1),
            area('Main  /  skylight',(-.8,2.81,1.74),(.16,-.086,.1),3.45,1.83,87,'DAEDFF'),
            area('Book light',(.35,-2.69,1.8),(.3,0,.29),2.65,1.8,24,'FFE8D9'),
            area('Kick',(-1.87,-.5,1.6),(.07,-.14,.3),.54,1.78,25,'FFF3E3')]
    s.view_settings.look='AgX - Medium High Contrast'
    s.cycles.max_bounces=5
    s.view_settings.exposure=-.29
    return walls,lights,west
