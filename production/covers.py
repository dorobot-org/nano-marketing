"""Compose the five portrait covers from higher-sample dedicated Blender photographs."""
from graphics import *
import argparse
from PIL import ImageCms
# Names follow the selected cameras in poster_camera.py.
TAKES=(None,0,1,0,3,3)
HOOKS=(
    (),
    ('GIVE CODEX','TWO HANDS.'),
    ('MY ROOM','HAS PHYSICS.'),
    ('MY ROBOT','LOST A TABLE.'),
    ('RGB','SPEEDRUN.'),
    ('FAILED BY','8.8 mm.'),
)
NOTES=('','DUAL ARM','ROOM BUILD','LOW LIGHT','CODEX RUN','BATCH EVAL')
SRGB=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
def jpeg(image,target,quality=97):
    target.parent.mkdir(exist_ok=True,parents=True)
    image.save(target,quality=quality,subsampling=0,optimize=True,icc_profile=SRGB)
def photo(n):
    img=ROOT/'.work/proof/hero'/f'p{n}-{TAKES[n]}.png'
    raw=cv2.imread(str(img))
    assert raw is not None and raw.shape[0]>=1920,img
    raw=cv2.resize(raw,(W,H),interpolation=cv2.INTER_AREA)
    f=Frame(n,0,cv2.cvtColor(raw,cv2.COLOR_BGR2RGB))
    top=['',f.bg,f.bg,'#0B0623','#020B24','#042587'][n]
    if n==5:f.fg=WHITE;f.accent='#B6E7FF'
    # A single field across the series, with the hook inside the 3:4 safe crop.
    f.im.paste(top,(0,0,W,H),matte(0,625,774 if n==2 else 870,(.85,.911,.926,.71,.916,.68)[n],False))
    f.im.paste(f.bg,(0,0,W,H),matte(0,136,263 if n==2 else 446,.861,True))
    left=72;right=1002
    k=1.49
    for i in range(3):
        x=left+i*14*k;y=311
        f.poly([(x+9*k,y),(x+17*k,y),(x+8*k,y+28*k),(x,y+28*k)],f.accent)
    f.label('AISLE Studio',left+92,308,55,'ink',f.fg,kern=-1.9)
    f.label('NANO   /   0'+str(n),right,318,36,'mono',f.fg,align='right',kern=-.37)
    y=443
    for k,hook in enumerate(HOOKS[n]):
        c=f.fg if not k else f.accent
        face='italic' if n==4 else ('cond' if n in (2,5)else 'black')
        height=(120,123,118,119,119,128)[n]+(27 if n==5 and k else 0)
        if n==4 and not k:
            x=left
            for j,letter in enumerate(hook):
                w,h=f.label(letter,x,y,210,'race',ALE[j],fitheight=height+8,kern=-3)
                x+=w-7
        else:
            w,h=f.label(hook,left,y,241,face,c,right-left,kern=-4 if face=='black'else -2.5,fitheight=height)
        y+=h+18
    # The lower strip stays quiet on the full-screen cover and crops away in the grid.
    tint=SHELL[n] if BRIGHT[n] else WHITE
    accent=ACCENTS[n]
    f.label('01:00',left,1745,36,'mono',tint,kern=-.5)
    f.line((205,1759),(606,1759),tint,2)
    f.line((205,1759),(205+401*n/5,1759),accent,7)
    f.label(NOTES[n],right,1745,37,'mono',tint,maxw=340,align='right',kern=.2)
    return f.im

def make(target=ROOT):
    results=[]
    for n in range(1,6):
        name=next((ROOT/'scores').glob('0%d-*.wav'%n)).stem
        path=target/'stills'/(name+'.jpg')
        im=photo(n)
        jpeg(im,path)
        results.append(im)
    w=360;h=640
    sheet=Image.new('RGB',(w*5+4*8,h),'#0B0F18')
    for i,im in enumerate(results):
        sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),((w+8)*i,0))
    jpeg(sheet,target/'preview/lineup.jpg',94)
    for ratio in (1,4/3):
        w=215;h=round(w*ratio)
        test=Image.new('RGB',(w*5+4*5,h),'#090F16')
        for j,im in enumerate(results):
            dy=(H-W*ratio)/2
            test.paste(im.crop((0,dy,W,H-dy)).resize((w,h),Image.Resampling.LANCZOS),((w+5)*j,0))
        jpeg(test,ROOT/'.work/proof'/f'grid{round(ratio*10)}.jpg',94)
    print(target/'preview/lineup.jpg')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--target',type=Path,default=ROOT)
    make(p.parse_args().target)
