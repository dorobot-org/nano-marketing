"""Temporal sampling for cuts, camera moves and straight keyframes in the .blend."""
from blocking import *
from cinema import *
import json
from collections import defaultdict
class Animation:
    def __init__(self,robot,shots,episode):
        self.n=robot;self.frames=1800;self.ep=episode
        self.shots=shots
        self.cuts=[round(k[0]*30) for k in shots]+[1800]
        assert self.cuts[0]==0 and all(i<j for i,j in zip(self.cuts,self.cuts[1:]))
        self.keys=defaultdict(list)
        self.prev_quat=None
        self.telemetry=[]
        for i,shot in enumerate(shots):
            s.timeline_markers.new(f'{i+1:02d}   {shot[1]}',frame=1+self.cuts[i])
    def put(self,ob,channel,value):
        if np.isscalar(value):value=(value,)
        self.keys[(ob,channel)].append(tuple(value))
    def loc(self,ob,p):self.put(ob,'location',p)
    def rot(self,ob,p):self.put(ob,'rotation_euler',p)
    def size(self,ob,q):self.put(ob,'scale',(q,q,q) if np.isscalar(q) else q)
    def watt(self,light,power):self.put(light.data,'energy',power)
    def puppet(self,robot,state,wheels):
        x,y,a=state['base'];self.loc(robot.root,(x,y,BASE));self.rot(robot.root,(0,0,a))
        vals=(*wheels,*state['head'],*state['L'][:5],*state['R'][:5],state['L'][5],state['R'][5])
        assert len(vals)==17
        for (n,ob),val in zip(robot.moves.items(),vals):
            lo,hi=robot.limits[n]
            if not lo-1e-5<=val<=hi+1e-5:raise ValueError((self.frame,n,val,lo,hi))
            self.put(ob,'rotation_axis_angle',(val,))
        return vals
    def direct(self,frame,state):
        ix=np.searchsorted(self.cuts,frame,side='right')-1
        a,b=self.cuts[ix:ix+2]
        _,label,anchor,pa,pb,*misc=self.shots[ix]
        # Camera widths are the horizontal field at the focus plane in metres.
        t=frame/30;u=(frame-a)/(b-a)
        tween=misc[0] if misc else flow
        v=tween(u)
        az,el,w,lens,stop,roll,x,y,z=mix(pa,pb,v)
        target=state[anchor] if isinstance(anchor,str) else anchor
        if callable(target):target=target(t,state)
        focus=Vector(target)
        aim=focus+Vector((x,y,z))
        orbit(aim,az,el,w,lens,stop,roll)
        q=cam.rotation_quaternion.copy()
        if self.prev_quat and q.dot(self.prev_quat)<0:q.negate()
        self.prev_quat=q.copy()
        self.projection=[round(x,9) for x in (*q,cam.data.lens)]
        self.loc(cam,cam.location)
        self.put(cam,'rotation_quaternion',q)
        self.put(cam.data,'lens',lens)
        self.put(cam.data,'dof.aperture_fstop',stop)
        fd=-(q.inverted()@(focus-cam.location)).z
        self.put(cam.data,'dof.focus_distance',max(.005,fd))
        world={}
        for k,v in state.items():
            if k.startswith('_') or k in ('base','head','R','L','turn'):continue
            if isinstance(v,(list,tuple,np.ndarray)) and len(v)==3:
                vec=q.inverted()@(Vector(v)-cam.location)
                if vec.z<-.0001:
                    world[k]=[round(540-1920*lens/36*vec.x/vec.z,2),round(960+1920*lens/36*vec.y/vec.z,2)]
        return world
    def bake(self,actor,extras=None,others=()):
        states=[actor(i/30) for i in range(self.frames)]
        wheels=wheel_angles([d['base']for d in states])
        for i,d in enumerate(states):
            self.frame=i
            vals=self.puppet(self.n,d,wheels[i])
            if extras:extras(self,i/30,d)
            world=self.direct(i,d)
            self.telemetry.append(dict(view=self.projection,camera=[round(v,7) for v in cam.location],q=[round(v,6) for v in vals],base=[round(v,6) for v in d['base']],frame=i,screen=world))
        for puppet,actor in others:
            ds=[actor(i/30) for i in range(self.frames)]
            for i,(d,w) in enumerate(zip(ds,wheel_angles([d['base'] for d in ds]))):
                self.frame=i;self.puppet(puppet,d,w)
        for (ob,channel),values in self.keys.items():
            if len(values)!=1800:raise ValueError((ob.name,channel,len(values)))
            for k,vs in enumerate(np.asarray(values).T):
                val=vs[0]
                if channel=='rotation_axis_angle':ob.rotation_axis_angle[0]=val
                elif '.' in channel:setattr(ob.dof,channel.split('.')[1],val)
                elif channel in ('energy','lens'):setattr(ob,channel,val)
                else:getattr(ob,channel)[k]=val
                if np.ptp(vs)<1e-9:continue
                if ob.animation_data is None:ob.animation_data_create()
                act=ob.animation_data.action
                if not act:
                    act=bpy.data.actions.new(ob.name+'  |  cut '+str(self.ep))
                    slot=act.slots.new(id_type=ob.id_type,name=ob.name)
                    ob.animation_data.action=act
                    ob.animation_data.action_slot=slot
                fc=act.fcurves.new(data_path=channel,index=k,action_group=channel.split('.')[-1])
                # Holds on both sides of every cut keep shutter samples within one shot.
                coords=[]
                for i,v in enumerate(vs):
                    if i in self.cuts and i>0:coords.append((i+.70,v))
                    if i not in self.cuts and i+1 not in self.cuts and vs[i-1]==v==vs[i+1]:continue
                    coords.append((i+1,v))
                    if i+1 in self.cuts and i<1799:coords.append((i+1.30,v))
                keys=fc.keyframe_points
                keys.add(len(coords))
                keys.foreach_set('co',np.asarray(coords,'float32').flatten())
                for point in keys:point.interpolation='LINEAR'
                fc.update()
        for f in (2,183,646,1276,1766,1):
            s.frame_set(f)
            for (ob,prop),values in self.keys.items():
                val=ob.path_resolve(prop)
                actual=(val,) if np.isscalar(val) else tuple(val)
                assert np.allclose(actual[:len(values[f-1])],values[f-1],atol=.00004), (f,ob,prop,actual,values[f-1])
        s.frame_set(1)
        info=dict(episode=self.ep,shots=[(a,sh[1])for a,sh in zip(self.cuts,self.shots)],frames=self.telemetry)
        (ROOT/'assets'/f'motion{self.ep}.json').write_text(json.dumps(info,separators=(',',':')))
        print('Baked',self.ep,len(self.keys),'tracks,',len(self.shots),'shots')
def pose_state(L,R,head,base=(0.,0.,0.),**marks):
    pan,tilt=head
    p=.01250+.0213*cos(tilt)+.0405*sin(tilt)
    face=(.075+cos(pan)*p,sin(pan)*p,BASE+.4011-.0213*sin(tilt)+.0405*cos(tilt))
    def arm(q,sign):
        a,b,c,d,e,g=q;pitch=b+c+d
        x=.041400-.1364994*cos(.2426688+b)+.1571*cos(b+c)+.0504*cos(pitch)
        z=BASE+.3377+.1364994*sin(.2426688+b)-.1571*sin(b+c)-.0504*sin(pitch)
        return (.1111+cos(a)*x-sin(a)*.00003,sign*(.23+sin(a)*x+cos(a)*.00003),z)
    return dict(base=base,head=head,L=L,R=R,eye=toworld(face,base),left=toworld(arm(L,1),base),right=toworld(arm(R,-1),base),
            body=toworld((.11,0,.313),base),deck=toworld((-.095,0,.371),base),name=toworld((.1866,0,.1733),base),**marks)
def lens(az,el,width,mm=55,f=6,roll=0,z=0,x=0,y=0):
    return (az,el,width,mm,f,roll,x,y,z)
def clean(a):return clamp(a)
def snap(u):return 1-(1-u)**3.5
