"""Offline checks for the cinematic rig. These are numerical checks on animation, not motor commands."""
import json,sys
from pathlib import Path
from xml.etree import ElementTree as E
import numpy as np
from scipy.spatial.transform import Rotation as R
ROOT=Path(__file__).resolve().parents[1]
STUDIO=ROOT/'inputs'
model=STUDIO/'data/adora_nano/adora_nano.urdf'
doc=E.parse(model)
def num(el,k):return np.array(el.get(k,'0 0 0').split(),float)
def poses(a):
    joints=iter(a.T)
    p={'base_link':np.broadcast_to(np.eye(4),(len(a),4,4))}
    for j in doc.findall('joint'):
        o=j.find('origin')
        x=np.eye(4);x[:3,3]=num(o,'xyz');x[:3,:3]=R.from_euler('xyz',num(o,'rpy')).as_matrix()
        t=p[j.find('parent').get('link')]@x
        if j.get('type')!='fixed':
            axis=num(j.find('axis'),'xyz')
            q=next(joints)
            lim=j.find('limit')
            lo,hi=float(lim.get('lower','-inf')),float(lim.get('upper','inf'))
            assert np.all((q>=lo-.0001)&(q<=hi+.0001)),(j.get('name'),q.min(),q.max())
            t[:,:3,:3]=t[:,:3,:3]@R.from_rotvec(q[:,None]*axis).as_matrix()
        p[j.find('child').get('link')]=t
    return p
def audit(ep):
    info=json.loads((ROOT/'assets'/f'motion{ep}.json').read_text())
    q=np.array([x['q']for x in info['frames']])
    assert q.shape==(1800,17)
    transforms=poses(q)
    velocity=abs(np.diff(q,axis=0)*30)
    for start,shot in info['shots'][1:]:
        if np.any(velocity[start-1]>np.asarray([5.45]*15+[2.]*2)):
            print('Editorial time cut',start/30,shot)
        velocity[start-1]=0 # An editorial cut does not interpolate between takes.
    print('Episode',ep, '  |  shots',len(info['shots']),' |  URDF angles OK',len(q), 'frames')
    print('max rad/s',velocity.max(0).round(3))
    print('velocity peaks s',np.round(velocity.argmax(0)/30,2))
    for side in ('left','right'):
        for n in ('finger_a','finger_b','wrist_cam'):
            name=side+'_'+n
            t=transforms[name]
            v=np.load(ROOT/'assets/nano'/f'{name}.npz')['vertices']
            height=(t[:,2,:3]@v.T).min(1)+t[:,2,3]+.03429
            print(name,'min z',round(height.min(),5),'at',height.argmin()/30)
    if ep==1:
        # Compare closed jaw centre from XML-driven forward kinematics against the storyboard.
        from blocking import pos
        for sgn,side,t0 in [(1,'left',26.4),(-1,'right',27.9)]:
            f=int(t0*30)
            grip=transforms[side+'_wrist_housing'][f]
            p=(grip@np.array([.009224,.00125,-.11,1]))[:3]+[0,0,.03429]
            if sgn<0:
                p=(grip@np.array([.009224,-.00125,-.11,1]))[:3]+[0,0,.03429]
            print(side,'payload offset mm',((p-pos(-.48,.249,.202,sgn))*1000).round(4))
if __name__=='__main__':
    for i in sys.argv[1:]:audit(int(i))
