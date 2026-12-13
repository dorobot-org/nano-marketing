"""Curves for metric pick-and-place in the supplied mirrored Nano assembly."""
import math
from math import sin,cos,tau,pi,atan2,hypot,acos,radians
import numpy as np
BASE=.03429
FINGERTIP=.110
GRIP=.310
OPEN=-.205
FLOOR=.02
def clamp(v,a=0,b=1):return max(a,min(v,b))
def herm(u):
    u=clamp(u)
    return u*u*(3-2*u)
def ease(u):
    u=clamp(u)
    return u*u*u*(10+u*(6*u-15))
def ramp(t,a,b):return ease((t-a)/(b-a))
def flow(u):return .43*u+.57*herm(u)
def mix(a,b,u):
    if isinstance(a,(tuple,list,np.ndarray)):
        return tuple(x+(y-x)*u for x,y in zip(a,b))
    return a+(b-a)*u
def curve(t,keys,f=herm):
    if t<=keys[0][0]:return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t<=b:return mix(x,y,f((t-a)/(b-a)))
    return keys[-1][1]
def ik(yaw,reach,z,g=OPEN,tilt=pi/2,roll=0):
    """The two pitch links form a planar triangle. Set the final pitch independently."""
    dx=reach-.041400-(.0504+FINGERTIP)*cos(tilt)-.000955*sin(tilt)
    dz=z-(.3377+BASE)+(.0504+FINGERTIP)*sin(tilt)-.000955*cos(tilt)
    A,B=.1364994,.1571
    ca=(dx*dx+dz*dz-A*A-B*B)/(2*A*B)
    if abs(ca)>1.000001:raise ValueError(f'IK out of reach: {yaw,reach,z,tilt,ca}')
    ang=acos(clamp(ca,-1,1))
    gamma=atan2(dz,dx)+atan2(B*sin(ang),A+B*cos(ang))
    b=pi-.2426688-gamma
    c=ang-pi+.2426688
    d=tilt-b-c
    if max(abs(b),abs(c),abs(d))>2.617994:raise ValueError(f'Joint limit: {yaw,reach,z,tilt,b,c,d}')
    return (yaw,b,c,d,roll,g)
def pos(yaw,reach,z,side=1):
    skew=.00929
    return (.1111+reach*cos(yaw)-skew*sin(yaw),side*(.23+reach*sin(yaw)+skew*cos(yaw)),z)
def toworld(pt,base):
    x,y,z=pt;u,v,a=base
    return (u+x*cos(a)-y*sin(a),v+x*sin(a)+y*cos(a),z)
def solve(point,base=(0,0,0),side=1):
    u,v,a=base
    x,y,z=point
    X=(x-u)*cos(a)+(y-v)*sin(a)-.1111
    Y=side*((y-v)*cos(a)-(x-u)*sin(a))-.23
    r=math.sqrt(X**2+Y**2-.00929**2)
    return atan2(Y,X)-atan2(.00929,r),r,z
def wheel_angles(bases):
    """Integrate the rolling component at each 120-degree radial axle. Radius from visual STL."""
    out=[(0.,0.,0.)]
    for (x,y,a),(u,v,b) in zip(bases,bases[1:]):
        out.append(tuple(prev+((u-x)*sin(theta+(a+b)/2)-(v-y)*cos(theta+(a+b)/2)-.16322*(b-a))/.051
                     for prev,theta in zip(out[-1],(pi,pi/3,-pi/3))))
    return out
def approach(p,h):return (p[0],p[1],p[2]+h)
IDLE=(.06,.78,-.28,.36,-.03,.21)
STOW=(.14,1.12,-.30,.32,.02,.39)
WAVE=(.12,1.25,-1.71,.15,.01,-.12)
OFFER=(-.04,1.62,-1.54,.26,0,.06)
def look(t,keys,scale=1):
    a,b=curve(t,keys)
    return (a+scale*.021*sin(t*2.53),b+scale*.018*sin(t*2.27+.37))
def play(t,start,stop,keys,rest=IDLE):
    if t<start or t>stop:return rest
    return curve(t,keys)
def floor_ik(yaw,reach,z,g=OPEN):
    # Alternate elbow branch used by the Studio floor approach.
    dx=reach-.042355;dz=z-(.3377+BASE-.0504-FINGERTIP)
    A,B=.1364994,.1571
    ca=(dx*dx+dz*dz-A*A-B*B)/(2*A*B)
    if abs(ca)>1.000001:raise ValueError(('low arm',yaw,reach,z,ca))
    delta=acos(clamp(ca,-1,1))
    gamma=atan2(dz,dx)-atan2(B*sin(delta),A+B*cos(delta))
    b=pi-.2426688-gamma-tau;c=pi+.2426688-delta;d=pi/2-b-c
    return (yaw,b,c,d,0,g)
def carried(q,side=1):
    """Centre of a 40 mm payload between the Nano's two fingers, zero roll."""
    a,b,c,d,e,g=q
    p=b+c+d
    assert abs(e)<1e-4
    reach=.0414-.1364994*cos(b+.2426688)+.1571*cos(b+c)+(.0504+FINGERTIP)*cos(p)+.000955*sin(p)
    z=.3377+BASE+.1364994*sin(b+.2426688)-.1571*sin(b+c)-(.0504+FINGERTIP)*sin(p)+.000955*cos(p)
    return pos(a,reach,z,side)
def drop(t,dist,scale=1):
    # One short restitution followed by rest. The shot may be overcranked.
    t=max(0,t)/scale
    hit=math.sqrt(2*dist/9.81)
    if t<=hit:return dist-.5*9.81*t*t
    t-=hit
    v=.19*9.81*hit
    return max(0,v*t-4.905*t*t)
def liftpath(u,q1,q2):
    """Rotate the cube through a quarter turn while bringing the elbow over the deck."""
    return mix(q1,q2,ease(u))

def wrist_optic(q,side=1):
    """Optical centre of the wrist trim transformed by yaw and three pitch links."""
    a,b,c,d,e,_=q
    assert abs(e)<1e-5
    p=b+c+d
    x0=.1111+.0414-.1364994*cos(.2426688)+.1571+.0504
    z0=.3377+.1364994*sin(.2426688)
    dx=.29422-x0;dz=.44325-z0
    h=.0414-.1364994*cos(.2426688+b)+.1571*cos(b+c)+(.0504+dx)*cos(p)+dz*sin(p)
    z=.3377+BASE+.1364994*sin(.2426688+b)-.1571*sin(b+c)-(.0504+dx)*sin(p)+dz*cos(p)
    return (.1111+cos(a)*h+sin(a)*.01494,side*(.23+sin(a)*h-cos(a)*.01494),z)

def barcuts(bars,shots):
    return [(round(1800*b/bars)/30,*rest) for b,*rest in shots]
