"""Blender 4.5 scene utilities for the AISLE Studio short films. Distances in metres."""
from pathlib import Path
from math import pi,tau,cos,sin,radians
from mathutils import Matrix,Vector,Euler,Quaternion
from xml.etree import ElementTree as ET
import sys,os,math,random
import numpy as np
import bpy,bmesh
ROOT=Path(__file__).resolve().parent.parent
STUDIO=(ROOT/'inputs')
ASSET=STUDIO/'data/adora_nano'
URDF=ASSET/'adora_nano.urdf'
CACHE=ROOT/'assets/nano'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='AISLE Studio    /    Nano'
s.render.fps=30
s.render.resolution_x=1080
s.render.resolution_y=1920
s.render.resolution_percentage=100
s.frame_start=1;s.frame_end=1800
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=14
s.render.use_persistent_data=True
s.render.engine='CYCLES'
s.render.film_transparent=False
s.cycles.device='GPU'
s.cycles.samples=24
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.05
s.cycles.adaptive_min_samples=8
s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.denoising_use_gpu=True
s.cycles.denoising_prefilter='ACCURATE'
s.cycles.max_bounces=4
s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3
s.cycles.transparent_max_bounces=4
s.cycles.transmission_bounces=2
s.cycles.volume_bounces=0
s.cycles.sample_clamp_indirect=3.0
s.cycles.use_light_tree=True
s.cycles.caustics_reflective=False
s.cycles.caustics_refractive=False
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.35
s.render.threads_mode='FIXED';s.render.threads=12
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=0
s.world=bpy.data.worlds.new('Studio air')
s.world.use_nodes=True
s.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
from devices import configure
configure(s)
def rgb(x):
    if not isinstance(x,str):return tuple(x)
    def l(v):
        v=int(v,16)/255
        return (v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)
    return tuple(l(x[i:i+2]) for i in (0,2,4))
def air(c='ACBFDA',strength=.2):
    bg=s.world.node_tree.nodes['Background']
    bg.inputs[0].default_value=(*rgb(c),1);bg.inputs[1].default_value=strength
air()
def group(name):
    global C
    if name in bpy.data.collections:C=bpy.data.collections[name]
    else:
        C=bpy.data.collections.new(name);s.collection.children.link(C)
    return C
group('00    /    Camera')
def obj(n,data=None,p=(0,0,0),mat=None,parent=None,rot=None):
    ob=bpy.data.objects.new(n,data);C.objects.link(ob);ob.parent=parent
    ob.location=p
    if mat:
        ob.data.materials.append(M[mat] if isinstance(mat,str) else mat)
    if rot is not None:
        if isinstance(rot,Quaternion):ob.rotation_mode='QUATERNION';ob.rotation_quaternion=rot
        else:ob.rotation_euler=rot
    if data is None:ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.024
    return ob
def pointer(p,q,up='Y'):return (Vector(q)-Vector(p)).normalized().to_track_quat('-Z',up)
cam=obj('Director  |  9 × 16',bpy.data.cameras.new('Prime lens'))
s.camera=cam;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36
cam.data.clip_start=.002;cam.data.clip_end=80
cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=7
def camera(pos,look,lens=55,fstop=5.6,roll=0,focus=None):
    cam.location=pos
    cam.rotation_mode='QUATERNION'
    cam.rotation_quaternion=pointer(pos,look)@Quaternion((0,0,1),radians(roll))
    cam.data.lens=lens
    cam.data.dof.aperture_fstop=fstop
    cam.data.dof.focus_distance=(Vector(pos)-Vector(focus if focus is not None else look)).length
def orbit(aim,az,el,wide,lens=55,stop=5.6,bank=0):
    a,b=radians(az),radians(el)
    pos=Vector(aim)+Vector((cos(a)*cos(b),sin(a)*cos(b),sin(b)))*(wide*lens/(36*9/16))
    camera(pos,aim,lens,stop,bank)
def area(n,pos,look,w,h,power,color,kind='AREA',angle=5):
    d=bpy.data.lights.new(n,kind);d.energy=power;d.color=rgb(color)
    if kind=='AREA':
        d.shape='RECTANGLE';d.size=w;d.size_y=h
    elif kind=='SUN':d.angle=radians(angle)
    return obj(n,d,pos,rot=pointer(pos,look))
M={}
def mat(n,c,rough=.38,metal=0,coat=0,lit=0,ec=None,noise=None):
    if n in M:return M[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;M[n]=m;m.diffuse_color=(*rgb(c),1)
    nt=m.node_tree;b=nt.nodes['Principled BSDF']
    for k,v in {'Base Color':m.diffuse_color,'Roughness':rough,'Metallic':metal,'Coat Weight':coat,'Coat Roughness':max(.07,rough*.56),'Emission Color':(*rgb(ec or c),1),'Emission Strength':lit}.items():
        b.inputs[k].default_value=v
    if lit:
        m.cycles.emission_sampling='NONE'
    if noise:
        scale,height,weight=noise
        t=nt.nodes.new('ShaderNodeTexNoise');t.location=(-500,-180);t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=2
        o=nt.nodes.new('ShaderNodeTexCoord');o.location=(-740,-180)
        nt.links.new(o.outputs['Object'],t.inputs['Vector'])
        bump=nt.nodes.new('ShaderNodeBump');bump.location=(-230,-180);bump.inputs['Distance'].default_value=height;bump.inputs['Strength'].default_value=weight
        nt.links.new(t.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],b.inputs['Normal'])
    return m
def palette(accent='5FFFDA'):
    mat('snow','E4EAF1',.28,.12,.28)
    mat('carbon','111622',.33,.28)
    mat('graphite','222735',.29,.38,.2)
    mat('iron','394150',.27,.64,.1)
    mat('steel','B2BCC6',.21,.89)
    mat('blue','1054F4',.27,.22,.35)
    mat('orange','FF5908',.255,.22,.42)
    mat('kill','EC320E',.26,.15,.42)
    mat('tyre','1B1B24',.57,.04)
    mat('glass','090F19',.132,.5,.52)
    mat('lcd','091123',.37,.12,.02)
    M['lcd'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.04
    mat('optical','062C53',.105,.72,.62)
    mat('LED',accent,.25,.12,.36,4.5)
    mat('ink',accent,.3,.2,.2,1.2)
    mat('ghost','E4F7FF',.28,.24,.23,2.3)
    mat('signal','FF510B',.3,.12,.12,2)
def quad(n,pts,faces,mat,parent=None,p=(0,0,0)):
    me=bpy.data.meshes.new(n);me.from_pydata(pts,[],faces);me.update()
    return obj(n,me,p,mat,parent)
def edge_finish(o,w,segs=3):
    if w>0:
        b=o.modifiers.new('Precision edge','BEVEL');b.width=w;b.segments=segs;b.limit_method='ANGLE';b.harden_normals=True
        wn=o.modifiers.new('Machined normals','WEIGHTED_NORMAL');wn.keep_sharp=True
    return o
def box(n,p,size,mat,b=0,rot=None,parent=None):
    x,y,z=(v/2 for v in size)
    pts=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    o=quad(n,pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,parent,p)
    if rot is not None:o.rotation_euler=rot
    return edge_finish(o,b)
def cyl(n,p,r,depth,mat,b=0,rot=None,parent=None,N=80,r2=None):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=N,radius1=r,radius2=r if r2 is None else r2,depth=depth)
    me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free()
    for f in me.polygons:f.use_smooth=len(f.vertices)==4
    return edge_finish(obj(n,me,p,mat,parent,rot),b)
def ellipsoid(n,p,size,mat,parent=None,rot=None,N=48):
    me=bpy.data.meshes.new(n);bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=N,v_segments=N//2,radius=1)
    bm.to_mesh(me);bm.free()
    for face in me.polygons:face.use_smooth=True
    o=obj(n,me,p,mat,parent,rot);o.scale=size
    return o
def tube(n,points,diam,mat,loop=False,parent=None,res=2):
    curve=bpy.data.curves.new(n,'CURVE');curve.dimensions='3D';curve.bevel_depth=diam/2;curve.bevel_resolution=res;curve.resolution_u=1
    a=curve.splines.new('POLY');a.points.add(len(points)-1)
    a.points.foreach_set('co',np.asarray([(*p,1) for p in points],dtype=np.float32).ravel());a.use_cyclic_u=loop
    return obj(n,curve,mat=mat,parent=parent)
def ring(n,p,r,w,mat,parent=None,rot=None,start=0,stop=360,N=160):
    loop=abs(stop-start-360)<.001
    pts=[(r*cos(t),r*sin(t),0)for t in np.linspace(radians(start),radians(stop),N,endpoint=not loop)]
    o=tube(n,pts,w,mat,loop,parent)
    o.location=p
    if rot:o.rotation_euler=rot
    return o
def text3(n,words,p,height,mat,rot=(0,0,0),parent=None,align='CENTER',mono=False,extrude=.00003,space=1):
    fontpath=str(CACHE/('RobotoMono-Regular.ttf' if mono else 'Roboto-Bold.ttf'))
    font=bpy.data.fonts.load(fontpath,check_existing=True)
    cr=bpy.data.curves.new(n,'FONT');cr.font=font;cr.body=words;cr.align_x=align;cr.align_y='CENTER';cr.extrude=extrude/(height*1.78);cr.size=1.;cr.space_character=space;cr.resolution_u=10
    text_ob=obj(n,cr,p,mat,parent,rot)
    text_ob.scale=(height*1.78,)*3
    return text_ob
def xmlvec(el,tag):return tuple(float(x) for x in el.get(tag,'0 0 0').split())
def link_mesh(name,attach):
    basename='Adora.CAD.'+name
    if basename not in bpy.data.meshes:
        me=bpy.data.meshes.new(basename)
        with np.load(CACHE/(name+'.npz')) as file:
            v=file['vertices'];tri=file['tri']
            me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
            me.loops.add(tri.size);me.loops.foreach_set('vertex_index',tri.ravel())
            me.polygons.add(len(tri));me.polygons.foreach_set('loop_start',np.arange(0,tri.size,3,dtype='int32'))
            for label in file['names']:me.materials.append(M['lcd' if name=='screen_surface' else label])
            me.polygons.foreach_set('material_index',file['mat'])
            me.polygons.foreach_set('use_smooth',np.ones(len(tri),dtype=bool))
            me.update(calc_edges=True)
            me.set_sharp_from_angle(angle=radians(31))
    else:me=bpy.data.meshes[basename]
    return obj(name+'  |  STL',me,parent=attach)
class Nano:
    """Assembly is kept as a chain of rest transforms and independently animated joints."""
    def __init__(self,n='Adora Nano',decals=True):
        group(n+'    /    URDF')
        self.root=obj(n+'  |  chassis',p=(0,0,.03429))
        self.links={'base_link':self.root};self.axes={};self.moves={};self.origins={}
        self.rest={'base_link':Matrix.Identity(4)};self.limits={};self.pref=n
        r=ET.parse(URDF)
        for j in r.findall('joint'):
            name=j.get('name');link=j.find('child').get('link');parent=j.find('parent').get('link');org=j.find('origin')
            loc=xmlvec(org,'xyz');rot=Euler(xmlvec(org,'rpy'),'XYZ')
            self.rest[link]=self.rest[parent]@Matrix.Translation(loc)@rot.to_matrix().to_4x4()
            self.origins[link]=base=obj(name+'  /  origin',p=loc,parent=self.links[parent],rot=rot)
            if j.get('type')!='fixed':
                pole=Vector(xmlvec(j.find('axis'),'xyz')).normalized()
                joint=obj(name,parent=base);joint.rotation_mode='AXIS_ANGLE';joint.rotation_axis_angle=(0,*pole)
                self.moves[name]=joint;self.axes[name]=pole
                self.links[link]=joint
                lim=j.find('limit')
                self.limits[name]=(float(lim.get('lower','-inf')),float(lim.get('upper','inf')))
            else:self.links[link]=base
        self.geos={}
        for link in r.findall('link'):
            name=link.get('name')
            if link.find('visual') is not None:self.geos[name]=link_mesh(name,self.links[name])
        if decals:self.trim()
    def local(self,link,title,zero):
        anchor=obj(title,parent=self.links[link])
        anchor.matrix_basis=self.rest[link].inverted()@Matrix.Translation(zero)
        return anchor
    def trim(self):
        group(self.pref+'    /    Optics & lettering')
        eye=self.local('head_tilt','Camera  |  optical axis',(.10876,0,.4416))
        self.eye=eye
        for nm,x,rad,d,ma in [('housing',0,.0096,.001,'carbon'),('outer collar',.00058,.00835,.0005,'steel'),('inner collar',.0009,.008,.0005,'iron'),('iris',.00124,.00685,.0005,'carbon'),('glass',.00155,.0056,.0005,'optical')]:
            cyl('Head  /  '+nm,(x,0,0),rad,d,ma,.00012,(0,pi/2,0),eye)
        ring('Head  /  aperture',(.0015,0,0),.0069,.0006,'LED',eye,(0,pi/2,0),N=96)
        ring('Head  /  aperture inner',(.00185,0,0),.0033,.00016,'blue',eye,(0,pi/2,0),N=64)
        ellipsoid('Lens  /  crown',(.00178,0,0),(.00115,.00325,.00325),'glass',eye)
        for i in range(3):
            cyl('Sensor  /  indicator',(.00012,-.033+.0032*i,0),.00078,.00032,'LED' if i==0 else 'iron',.00006,(0,pi/2,0),eye,N=24)
        self.visor=text3('Sensor  /  ID','NANO',(.00022,.030,0),.00285,'snow',(pi/2,0,pi/2),eye,space=1.2)
        front=self.local('base_link','Chassis  /  launch livery',(.18671,0,.139))
        front.rotation_euler=(pi/2-.02618,0,pi/2)
        # The manufacturer is printed on the chassis. Studio's brand stays in the edit.
        text3('Livery  /  wordmark','ADORA',(0,0,0),.0211,'graphite',parent=front,extrude=.000013,space=1.23)
        screen=self.local('screen_surface','Screen  |  monogram',(-.095,0,.33658))
        text3('Screen  /  title','ADORA',(0,0,0),.0211,'ghost',(0,0,pi/2),screen,space=1.23)
        text3('Screen  /  caption','N A N O',(.030,0,0),.0054,'ink',(0,0,pi/2),screen,mono=True)
        for y in [-1,1]:
            box('Screen  /  accent',(.000,.110*y,0),(.108,.00078,.0001),'ink',parent=screen)
        for i,side in enumerate(('left','right')):
            mult=1 if i==0 else -1
            wrist=self.local(side+'_wrist_cam','Wrist  /  axis',(.29422, .21506*mult, .44325))
            wrist.rotation_euler.rotate_axis('Y',.5585)
            for x,rad,ma in [(0,.0095,'steel'),(.00086,.0088,'carbon'),(.00132,.0057,'optical')]:
                cyl('Wrist  /  lens',(x,0,0),rad,.001,ma,.0002,(0,pi/2,0),wrist)
            ring('Wrist  /  telltale',(.00177,0,0),.0065,.00048,'LED',wrist,(0,pi/2,0),N=64)
    def pose(self,L,R,head=(0,0),wheel=(0,0,0)):
        vals=(*wheel,*head,*L[:5],*R[:5],L[5],R[5])
        assert len(vals)==len(self.moves)==17
        for (n,ob),a in zip(self.moves.items(),vals):
            lo,hi=self.limits[n];assert lo-.0001<=a<=hi+.0001,(n,a)
            ob.rotation_axis_angle=(float(a),*self.axes[n])
