"""Evaluate mobile safe areas and sample background contrast at the actual glyph positions."""
from preview import *
import json,collections
FAILURES=[];COUNT=0;BOUNDS=[1080,1920,0,0]
GAMMA=np.where(np.arange(256)/255<.04045,np.arange(256)/255/12.92,((np.arange(256)/255+.055)/1.055)**2.4)
Y=np.array([.2126,.7152,.0722])
class Check(Frame):
    def label(self,words,x,y,size,face='heavy',color=None,maxw=None,align='left',opacity=1,scale=1,kern=0,slide=None,fitheight=None):
        global COUNT
        if opacity>=.96 and (slide is None or slide>.976):
            base=ink(str(words),int(size),face,kern)
            if fitheight:sf=scale*fitheight/base.height
            else:sf=scale
            if maxw and sf*base.width>maxw:sf=maxw/base.width
            w,h=max(1,round(base.width*sf)),max(1,round(base.height*sf))
            u=x-(w/2 if align=='center'else w if align=='right'else 0)
            rect=ints((u,y,u+w,y+h));x1,y1,x2,y2=rect
            BOUNDS[0]=min(BOUNDS[0],x1);BOUNDS[1]=min(BOUNDS[1],y1);BOUNDS[2]=max(BOUNDS[2],x2);BOUNDS[3]=max(BOUNDS[3],y2)
            risk=x1<38 or y1<119 or x2>964 or y2>1546
            pixels=np.asarray(self.im.crop(rect))[::3,::3]
            mask=np.asarray(base if base.size==(w,h) else base.resize((w,h)))[::3,::3]>184
            fg=GAMMA[list(rgb(color or self.fg))]@Y
            bg=GAMMA[pixels[mask]]@Y
            if len(bg):
                ratio=(np.maximum(fg,bg)+.05)/(np.minimum(fg,bg)+.05)
                margin=round(float(np.percentile(ratio,10)),2)
                if risk or margin<2.69 or h<19:
                    FAILURES.append((self.ep,self.i,str(words),rect,margin,risk))
                COUNT+=1
        return super().label(words,x,y,size,face,color,maxw,align,opacity,scale,kern,slide,fitheight)
@lru_cache(maxsize=6)
def plate(path):return cv2.cvtColor(cv2.imread(str(path)),cv2.COLOR_BGR2RGB)
def check_ep(ep,step=3,final=False):
    a=assets(ep) if not final else None
    if not final and not a:raise SystemExit(f"Run bash production/stage.sh build {ep} --frames shots first, or use --final on the full set of plates.")
    for i in range(0,1800,step):
        path=ROOT/'.work/frames'/str(ep)/('f%04d.png'%(i+1)) if final else a[min(a,key=lambda j:abs(j-i))]
        im=edit(Check(ep,i,plate(path)))
        assert im.size==(1080,1920)
    print('Checked',ep,'through',i,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('eps',nargs='*',type=int)
    p.add_argument('--step',type=int,default=5)
    p.add_argument('--final',action='store_true')
    ns=p.parse_args()
    for ep in ns.eps or range(1,6):check_ep(ep,ns.step,ns.final)
    fn='checked-'+('final'if ns.final else 'draft')+''.join(map(str,ns.eps))+'.json'
    (ROOT/'.work/logs').mkdir(parents=True,exist_ok=True)
    (ROOT/'.work/logs'/fn).write_text(json.dumps(dict(samples=COUNT,bounds=BOUNDS,flags=FAILURES)))
    print('Labels',COUNT,'union',BOUNDS,'flagged',len(FAILURES))
    groups=collections.defaultdict(list)
    for ep,i,copy,rect,c,risk in FAILURES:groups[ep,copy if not copy[0].isdigit()else copy[-4:]].append((i/30,c,risk))
    for (ep,copy),flags in sorted(groups.items()):
        print(ep,copy[:27],len(flags),'worst',tuple(round(r,3)for r in min(flags,key=lambda x:x[1])))
