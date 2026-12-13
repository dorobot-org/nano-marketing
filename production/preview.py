"""Build a phone-scale contact sheet from the edited footage or a set of preview renders."""
from graphics import *
from titles import edit
import argparse
from functools import lru_cache
@lru_cache(maxsize=5)
def assets(ep):
    folder=ROOT/'.work/proof'/f'pre{ep}'
    return {int(f.stem[1:]):f for f in sorted(folder.glob('f[0-9][0-9][0-9][0-9].png'))}
def frame(ep,i,accurate=True):
    path=ROOT/'.work/frames'/str(ep)/('f%04d.png'%(i+1))
    if not accurate or not path.exists():
        m=assets(ep)
        if accurate or not m:
            raise FileNotFoundError(f"Missing {path}. Render it or build --frames shots and pass --draft.")
        path=m[min(m,key=lambda t:abs(i-t))]
    im=cv2.imread(str(path))
    if im is None:raise ValueError(path)
    return edit(Frame(ep,i,cv2.cvtColor(im,cv2.COLOR_BGR2RGB)))
def shots(ep):
    a=[i for i,n in json.loads((ROOT/'assets'/f'motion{ep}.json').read_text())['shots']]+[1800]
    return [(i+j)//2 for i,j in zip(a,a[1:])]
def sheet(ep,items,stem,cols=6,w=192,accuracy=True,save=False):
    h=round(w*H/W)
    im=Image.new('RGB',((w+3)*cols,(h+21)*math.ceil(len(items)/cols)), '#0B1824')
    draw=ImageDraw.Draw(im)
    for j,i in enumerate(items):
        p=frame(ep,i,accuracy)
        if save:
            folder=ROOT/'.work/proof'/stem
            folder.mkdir(exist_ok=True,parents=True);p.save(folder/f'f{i:04d}.jpg',quality=95)
        x=(j%cols)*(w+3);y=(j//cols)*(h+21)
        im.paste(p.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+4,y+h+2),'%05.2f'%(i/30),font=font('mono',13),fill=WHITE)
    path=ROOT/'.work/proof'/f'{stem}.jpg'
    path.parent.mkdir(exist_ok=True,parents=True)
    im.save(path,quality=94)
    print('Rendered',len(items),'frames in',path)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('ep',type=int);a.add_argument('times',nargs='?',default='shots')
    a.add_argument('--cols',type=int,default=6);a.add_argument('--width',type=int,default=192)
    a.add_argument('--save',action='store_true');a.add_argument('--label',default='cut');a.add_argument('--draft',action='store_true')
    args=a.parse_args()
    items=shots(args.ep) if args.times=='shots'else[round(float(t)*30)for t in args.times.split(',')]
    sheet(args.ep,items,args.label+str(args.ep),args.cols,args.width,not args.draft,args.save)
