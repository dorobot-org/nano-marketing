"""Check camera centres against the tables in metres, including moving parts."""
import json,sys
from pathlib import Path
import numpy as np
from blocking import ramp
ROOT=Path(__file__).resolve().parent.parent
def clearance(ep):
    m=json.loads((ROOT/f'assets/motion{ep}.json').read_text())
    P=np.array([r['camera'] for r in m['frames']])
    x,y,z=P.T
    t=np.arange(len(P))/30.
    # Distance outside a conservative axis-aligned box. A negative value indicates a crossing.
    margins={}
    def cuboid(name,cx,cy,cz,dx,dy,dz):
        d=np.stack([abs(v-a)-b/2 for v,a,b in zip((x,y,z),(cx,cy,cz),(dx,dy,dz))],axis=-1)
        margins[name]=np.linalg.norm(np.maximum(d,0.),axis=1)+np.minimum(0,d.max(axis=1))
    def leg(name,cx,cy,h,r):
        margins[name]=np.maximum(np.hypot(x-cx,y-cy)-r,z-h)
    margins['floor']=z
    if ep in (2,3):
        X=1.13 if ep==2 else .88281935
        height=.574 if ep==2 else .54
        off=np.array([0. if s<4.8 or ep==3 else -1 if s<12 else .55*(1-ramp(s,13.04,14.39)) for s in t])
        Z=height-.035/2+off
        cuboid('top',X,0,Z,.80,1.40,.035)
        i=0
        for sx in (-1,1):
            for sy in (-1,1):
                h=height-.035
                a=np.array([0 if s<4.8 or ep==3 else .6*(1-ramp(s,11.87+.19*i,12.81+.19*i))for s in t])
                cuboid('leg'+str(i),X+sx*.352,sy*.652,h/2-a,.08,.08,h)
                i+=1
            cuboid('apron'+str(sx),X+.364*sx,0,Z-.043,.036,1.225,.056)
            cuboid('stretcher'+str(sx),X,.664*sx,Z-.043,.625,.036,.056)
    if ep==4:
        cuboid('finish',1,0,.514,.8,1.4,.052)
        cuboid('fascia',1,0,.474,.795,1.382,.057)
        cuboid('frame',1,0,.431,.734,1.315,.038)
        for u in (-1,1):
            for v in (-1,1):leg(f'foot{u}.{v}',1+.281*u,.563*v,.421,.094)
    if ep==5:
        for j in (-1,0,1):
            Y=1.949*j
            cuboid(f'top{j}',1,Y,.527,.8,1.4,.026)
            cuboid(f'skirt{j}',1,Y,.488,.776,1.39,.061)
            for u in (-1,1):
                for v in (-1,1):leg(f'post{j}.{u}.{v}',1+.31*u,Y+.602*v,.463,.081)
    shot=m['shots'];measure=np.array(list(margins.values()))
    mins=measure.min(axis=0)
    print('Episode',ep,'smallest distance',round(mins.min()*1000,2),'mm at frame',mins.argmin()+1)
    for (a,label),(b,_) in zip(shot,shot[1:]+[[1800,'']]):
        for k,d in margins.items():
            issues=np.flatnonzero(d[a:b]<.004)
            if len(issues):
                print(label,k,issues[0]+a+1,'to',issues[-1]+a+1,'minimum',round(d[a:b].min()*1000,2),'mm')
    return mins.min()
if __name__=='__main__':
    for ep in list(map(int,sys.argv[1:]))or range(1,6):clearance(ep)
