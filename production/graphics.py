"""Phone-safe kinetic type, camera projections, screen-recording inserts and a light finishing pass."""
import json,os,sys,math
from pathlib import Path
from functools import lru_cache
from math import tau,sin,pi,cos,atan2,hypot
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from blocking import mix,clamp,herm,ease,ramp
cv2.setNumThreads(2)
ROOT=Path(__file__).resolve().parents[1]
STUDIO=(ROOT/'inputs')
ENV=STUDIO/'docs/product/aisle-studio/environment'
ARCHIVE=ENV/'skill-qualification/nano/release-3'
LOW=ENV/'experiment-verification/nano-dim-oak'
RAW=ROOT/'assets/recordings'
FPS=30;W=1080;H=1920
WHITE='#FBFCFF'
NIGHT='#07151F'
PAPER='#FFF8ED'
GREY='#CAD4E0'
ALERT='#FF6748'
MINT='#63FFD3'
TANGERINE='#A52A07'
LIME='#D0FF55'
LEMON='#FFE742'
ROYAL='#1642DA'
COBALT='#1437B4'
ACCENTS=('',MINT,TANGERINE,LIME,LEMON,ROYAL)
ACCENT_DARK=('',MINT,'#FF9457',LIME,LEMON,'#8FCFFF')
WASH=('', '#061320','#FFF2DE','#09091D','#071025','#F6F9FF')
SHELL=('',NIGHT,'#1E1917','#100F23','#0E1727','#081942')
BRIGHT=(0,0,1,0,0,1)
ALE=('#FF5263','#46ED98','#639CFF')
FONTS=Path('/System/Library/Fonts')
FACES={
'black':('HelveticaNeue',9),'bold':('HelveticaNeue',1),'oblique':('HelveticaNeue',3),
'cond':('Avenir Next Condensed',8),'italic':('Avenir Next Condensed',9),
'ink':('Avenir Next',8),'heavy':('Avenir Next',0),'demi':('Avenir Next',2),'race':('Avenir Next',9),
'mono':('Menlo',1),'code':('Menlo',0),'light':('HelveticaNeue',10)}
@lru_cache(maxsize=80)
def font(face,size):
    fam,index=FACES[face]
    system=FONTS/(fam+'.ttc')
    mode=os.environ.get('NANO_FONTS','auto').lower()
    if mode not in ('auto','portable','mac'):
        raise ValueError('NANO_FONTS must be auto, portable or mac')
    if mode=='mac' or (mode=='auto' and system.is_file()):
        return ImageFont.truetype(str(system),int(size),index=index)
    # Keep fonts local. Original macOS font collections stay on the host system.
    fallback=('RobotoMono-Regular.ttf' if face in ('mono','code')
              else 'Roboto-Regular.ttf' if face=='light' else 'Roboto-Bold.ttf')
    return ImageFont.truetype(str(ROOT/'inputs/fonts'/fallback),int(size))
@lru_cache(maxsize=680)
def ink(text,size,face,kern=0):
    # Return an ink-tight mask. Draw at double resolution so that small text survives 4:2:0 delivery.
    q=2 if size<112 else 1
    f=font(face,round(size*q));pad=round(size*q*.5)
    if kern==0:
        b=f.getbbox(text);w=max(1,b[2]-b[0]);h=max(1,b[3]-b[1])
        mask=Image.new('L',(w+6,h+6))
        ImageDraw.Draw(mask).text((3-b[0],3-b[1]),text,font=f,fill=255)
    else:
        mask=Image.new('L',(round(f.getlength(text)+2*pad+q*len(text)*max(0,kern)),4*pad+8))
        d=ImageDraw.Draw(mask);x=pad
        for ch in text:
            d.text((round(x),pad//3),ch,font=f,fill=255)
            x+=f.getlength(ch)+q*kern
    bbox=mask.getbbox()
    if not bbox:return Image.new('L',(1,1))
    mask=mask.crop(bbox)
    if q>1:mask=mask.resize((max(1,round(mask.width/q)),max(1,round(mask.height/q))),Image.Resampling.LANCZOS)
    return mask
def textsize(t,size,face='heavy',kern=0):return ink(str(t),size,face,kern).size
def timed(t,start,d=.27):return clamp((t-start)/d)
def swoop(x):return 1-(1-clamp(x))**3.5
def back(x):
    x=clamp(x)-1
    return 1+(2.311*x+1.311)*x*x
def rgb(v):return tuple(int(v[i:i+2],16) for i in (1,3,5))
def ratio_color(a,b,t):return tuple(round(x) for x in mix(rgb(a),rgb(b),t))
def ints(p):return tuple(round(float(x)) for x in p)
@lru_cache(maxsize=18)
def matte(start,stay,fade,alpha,reverse):
    y=np.arange(H,dtype='float32')
    v=np.clip((fade-y)/(fade-stay),0,1)
    v=v*v*(3-2*v)*alpha
    if reverse:v=v[::-1]
    return Image.fromarray(np.uint8(v[:,None]*255)).resize((W,H),Image.Resampling.NEAREST)
@lru_cache(maxsize=30)
def corner(size,r):
    a=Image.new('L',size)
    ImageDraw.Draw(a).rounded_rectangle((0,0,size[0]-1,size[1]-1),radius=r,fill=255)
    return a
@lru_cache(maxsize=7)
def table(ep):
    x=np.arange(256,dtype='float32')/255
    h=(0,.264,.315,.319,.305,.255)[ep]
    y=(x+h*(2*x-1)*x*(1-x))
    y=np.array(y)[:,None]
    color=[[1.,1.,1.],[.997,1.0,1.004],[1.004,.995,.991],[.999,.994,1.008],[1.003,1.,1.005],[.998,1.,1.002]][ep]
    y=y*np.array(color)[None,:]
    return np.clip(np.rint(255*y),0,255).astype('uint8')[None,:,:]
def finish(ep,rgb8):
    # Mild contrast in display space. Keep the photographed and recorded sources ungraded.
    if rgb8.shape[:2]!=(H,W):rgb8=cv2.resize(rgb8,(W,H),interpolation=cv2.INTER_CUBIC)
    x=cv2.LUT(rgb8,table(ep))
    sat=(0,1.09,1.055,1.118,1.122,1.098)[ep]
    gray=cv2.cvtColor(cv2.cvtColor(x,cv2.COLOR_RGB2GRAY),cv2.COLOR_GRAY2RGB)
    x=cv2.addWeighted(x,sat,gray,1.-sat,0)
    if ep in (1,3,4):
        small=cv2.resize(x,(W//6,H//6),interpolation=cv2.INTER_AREA)
        glow=cv2.GaussianBlur(cv2.subtract(small,(184.,184.,184.,0.)),(21,21),5.44)
        x=cv2.addWeighted(x,1.,cv2.resize(glow,(W,H)),.267 if ep!=3 else .363,0)
    return Image.fromarray(x)

@lru_cache(maxsize=5)
def data(ep):return json.loads((ROOT/'assets'/f'motion{ep}.json').read_text())['frames']
@lru_cache(maxsize=20)
def source(path):
    with Image.open(path) as im:return im.convert('RGB')
class Capture:
    """Seek in the local Makepad captures by source frame, caching sequential requests."""
    def __init__(self,name):
        files={'loft':'beginner-walkthrough.mp4','rgb':'nano-three-cubes-3x.mp4'}
        self.video=cv2.VideoCapture(str(STUDIO/'media'/files[name]));self.current=-1;self.cache=None
        assert self.video.isOpened() and self.video.get(cv2.CAP_PROP_FPS)==24
    def sample(self,time):
        f=round(24*time)
        if self.current!=f:
            if f<self.current or f-self.current>11:
                self.video.set(cv2.CAP_PROP_POS_FRAMES,f)
            else:
                for i in range(self.current+1,f):self.video.grab()
            good,x=self.video.read()
            if not good:raise RuntimeError(('source frame',f))
            self.cache=Image.fromarray(cv2.cvtColor(x[:800],cv2.COLOR_BGR2RGB));self.current=f
        return self.cache
@lru_cache(maxsize=3)
def footage(name):return Capture(name)
def get_picture(name,t=None):
    if name in ('loft','rgb'):return footage(name).sample(t)
    return source(str(name))
def physical(r,point):
    # The exported Blender camera uses a 36 mm vertical sensor and a WXYZ quaternion.
    a,b,c,d,mm=r['view']
    x,y,z=np.subtract(point,r['camera'])
    h=(1-2*(c*c+d*d))*x+2*(b*c+d*a)*y+2*(b*d-c*a)*z
    v=2*(b*c-d*a)*x+(1-2*(b*b+d*d))*y+2*(c*d+b*a)*z
    depth=2*(b*d+c*a)*x+2*(c*d-b*a)*y+(1-2*(b*b+c*c))*z
    if depth>=0:return (-200,-200)
    k=1920*mm/(-36*depth)
    return (540+h*k,960-v*k)
class Frame:
    def __init__(self,ep,i,plate):
        self.i=i;self.t=i/30;self.ep=ep;self.fg=SHELL[ep] if BRIGHT[ep]else WHITE
        self.accent=ACCENTS[ep];self.light=BRIGHT[ep];self.bg=WASH[ep];self.ink=SHELL[ep]
        self.plate=finish(ep,plate);self.im=self.plate.copy();self.draw=ImageDraw.Draw(self.im)
        self.state=data(ep)[i]
        self.shadowed=set()
    def span(self,lo,hi):return round(lo*30)<=self.i<round(hi*30)
    def relative(self,lo,hi):return clamp((self.i-round(lo*30))/max(1,round(hi*30)-round(lo*30)-1))
    def project(self,tag):return self.state['screen'][tag]if isinstance(tag,str)else physical(self.state,tag)
    def box(self,xy,col,r=0,stroke=None,w=1):
        p=ints(xy)
        if p[2]<p[0]or p[3]<p[1]:return
        if r:self.draw.rounded_rectangle(p,round(r),fill=col,outline=stroke,width=w)
        else:self.draw.rectangle(p,fill=col,outline=stroke,width=w)
    def line(self,a,b,color,w=3):self.draw.line((*ints(a),*ints(b)),fill=color,width=max(1,round(w)))
    def dot(self,p,r,color,stroke=None,w=1):
        x,y=p;self.draw.ellipse(ints((x-r,y-r,x+r,y+r)),fill=color,outline=stroke,width=w)
    def poly(self,points,fill):self.draw.polygon([ints(p)for p in points],fill)
    def label(self,words,x,y,size,face='heavy',color=None,maxw=None,align='left',opacity=1,scale=1,kern=0,slide=None,fitheight=None):
        mask=ink(str(words),int(size),face,kern)
        w,h=mask.size
        if fitheight:scale*=fitheight/h
        if maxw and scale*w>maxw:scale=maxw/w
        if abs(scale-1)>.0001:
            w,h=max(1,round(w*scale)),max(1,round(h*scale))
            mask=mask.resize((w,h),Image.Resampling.LANCZOS)
        if align=='center':x-=w/2
        elif align=='right':x-=w
        if slide is not None:
            a=round(clamp(slide)*h)
            if a<1:return (w,h)
            mask=mask.crop((0,0,w,a));y+=h-a
        if opacity<1:mask=mask.point(lambda p:round(p*opacity))
        self.im.paste(color or self.fg,ints((x,y,x+mask.width,y+mask.height)),mask)
        return w,h
    def wash(self,which='top',light=None,power=None,entry=1):
        if which in self.shadowed:return
        self.shadowed.add(which);rev=which!='top'
        on=self.light if light is None else light
        color=self.bg if on==self.light else ('#F7F7F0' if on else '#050A14')
        if not rev:
            hold=319 if on else 281;fade=692 if on else 756
        else:hold=514 if on else 495;fade=796 if on else 821
        if power is None:power=(.943 if on else .847) if not rev else (.958 if on else .87)
        self.im.paste(color,(0,0,W,H),matte(0,hold,fade,power*entry,rev))
    def brand(self,style=None):
        self.wash()
        col=self.accent
        for i in range(3):
            x=73+i*14;y=157
            self.poly([(x+9,y),(x+17,y),(x+8,y+28),(x,y+28)],col)
        self.label('AISLE Studio',134,154,38,'heavy',kern=-.65)
        self.label(style or f'NANO   /   0{self.ep}',935,161,28,'mono',self.fg,align='right',opacity=.91)
    def title(self,start,words,size=144,y=246,accent=None,face=None,first=False,width=859,slant=False):
        self.wash()
        if isinstance(words,str):words=words.split('|')
        f=face or ['','black','cond','black','italic','cond'][self.ep]
        abc=accent or self.accent
        origin=y
        for k,entry in enumerate(words):
            value,col,sz=(entry,None,size)if isinstance(entry,str)else (*entry,size)[:3]
            col=col or (abc if k==len(words)-1 and len(words)>1 else self.fg)
            face=f if not slant or k==0 else 'italic'
            elapsed=self.t-start-k*.059
            u=timed(elapsed,0,.24)
            if first:u=clamp(.734+u*.389)
            if u>0:
                scale=.96+.04*back(u)
                slide=swoop(u)
                self.label(value,72+(-13 if k%2 else 16)*(1-slide),y,sz,face,col,width,opacity=clamp(4*u),scale=scale,kern=-1 if face in ('black','cond') else 0,slide=slide)
            w,h=textsize(value,sz,face,-1 if face in ('black','cond') else 0)
            y+=round(h*min(1,width/w))+max(10,round(sz*.079))
        return y
    def sub(self,start,words,note='',size=56,y=None,tagcolor=None,light=None):
        if light is None:light=self.light
        self.wash('bottom',light,entry=herm(timed(self.t,start-.185,.208)) if start<.5 else 1)
        if isinstance(words,str):words=words.split('|')
        col=self.ink if light else WHITE
        acc=tagcolor or (self.accent if light==self.light else ACCENT_DARK[self.ep])
        heights=[textsize(row,size,'heavy',-.4)for row in words]
        if y is None:y=1476-sum(round(h*min(1,851/w))for w,h in heights)-12*(len(words)-1)
        intro=swoop(timed(self.t,start,.22))
        if note:
            y0=y-61+(1-intro)*9
            self.box((72,y0,72+5*intro,y0+27),acc)
            self.label(note,92,y0,31,'mono',acc,maxw=818,opacity=intro)
        for j,line in enumerate(words):
            if not line:continue
            u=swoop(timed(self.t,start+j*.059,.217))
            w,h=self.label(line,72,y+17*(1-u),size,'heavy',col,851,opacity=u,kern=-.4)
            y+=h+12
    def caption(self,start,words,sub='',size=105):
        self.title(start,words,size)
        if sub:self.sub(start+.11,sub,size=54)
    def lock(self,start,end,line1,line2='',stamp=''):
        self.wash()
        # The three slashes echo Nano's physical chassis decal.
        for i in range(3):
            u=swoop(timed(self.t,start+i*.041,.24))
            x=72+i*45-82*(1-u);y=257
            if u>.006:
                h=round(97*u)
                self.poly([(x+32,y),(x+61,y),(x+61-h*.33,y+h),(x+32-h*.33,y+h)],self.accent)
        u=swoop(timed(self.t,start+.088,.28))
        if u>.01:self.label('AISLE Studio',251-27*(1-u),258,119,'ink',self.fg,684,kern=-2.87,slide=u,fitheight=95)
        v=swoop(timed(self.t,start+.172,.27))
        self.label('ROBOTICS SIMULATION',76,400,34,'mono',self.fg,664,kern=2.41,opacity=v)
        self.label(f'0{self.ep} / 05',934,400,34,'mono',self.fg,align='right',opacity=v)
        self.sub(start+.076,[w for w in (line1,line2)if w],note=stamp,size=56)
    def console(self,start,stop,title,lines,at=1296):
        u=swoop(timed(self.t,start,.25));opacity=u
        self.wash('bottom',False,power=.964)
        if u<=.001:return
        titlecol=ACCENT_DARK[self.ep];y=at+(1-u)*24
        self.label(title,72,y,31,'mono',titlecol,845,opacity=opacity)
        y+=62
        total=sum(len(row)for row in lines)
        upto=math.floor(total*clamp((self.t-start-.113)/min((stop-start)*.547,1.537)))
        for ix,txt in enumerate(lines):
            k=round(clamp(upto,0,len(txt)))
            size=52
            fullw,_=textsize(txt,size,'mono')
            sf=min(1,833/fullw)
            w=0
            if k:w=self.label(txt[:k],72,y,size,'mono',WHITE,scale=sf,opacity=opacity)[0]+5
            if (upto<=len(txt) and upto>=0 or (ix==len(lines)-1 and upto>=0))and int(self.t*3.9)%2==0:
                self.box((76+w,y+1,88+w,y+38),titlecol)
            y+=61;upto-=len(txt)
            if upto<0:break
    def brackets(self,x,y,rx,ry,col,amount=1,weight=4):
        arm=max(9,round(min(rx,ry)*.24))
        for sx in (-1,1):
            for sy in (-1,1):
                ax=x+sx*rx;ay=y+sy*ry
                self.line((ax-sx*arm*amount,ay),(ax,ay),col,weight)
                self.line((ax,ay),(ax,ay-sy*arm*amount),col,weight)
    def anchor(self,p,offset,words,col=None,u=1,light=False,size=32):
        if u<.004:return
        x,y=self.project(p);dx,dy=offset
        c=col or self.accent
        tx=x+dx;ty=y+dy;sgn=1 if dx>=0 else -1
        if not(12<x<1060 and 183<y<1540):return
        w,h=textsize(words,size,'mono')
        tx=clamp(tx,w/2+64,936-w/2)
        ty=clamp(ty,233,1456)
        a=mix((x,y),(tx,ty),u)
        self.line((x,y),a,self.ink,6);self.line((x,y),a,c,3)
        self.dot((x,y),9,c,self.ink,3)
        if u>.959:
            self.box((tx-w/2-17,ty-h/2-12,tx+w/2+17,ty+h/2+12),c,6)
            self.label(words,tx,ty-h/2,size,'mono',WHITE if light else self.ink,align='center')
    def arrow(self,a,b,c,width=4,both=False):
        x,y=a;u,v=b;alpha=atan2(v-y,u-x)
        self.line(a,b,c,width)
        for q,ang in [(b,alpha)]+([(a,alpha+pi)]if both else []):
            r=3.72*width
            xx,yy=q
            self.poly([q,(xx-r*cos(ang+.47),yy-r*sin(ang+.47)),(xx-r*cos(ang-.47),yy-r*sin(ang-.47))],c)
    def picture(self,im,crop=None,center=(507,936),width=870,height=None,r=12,enter=1,stroke=0,accent=None):
        if crop:im=im.crop(ints(crop))
        w=round(width);h=round(height or w*im.height/im.width)
        if not 0<enter:return
        im=im.resize((w,h),Image.Resampling.LANCZOS)
        x,y=ints((center[0]-w*.5,center[1]-h*.5+(1-enter)*49))
        if enter<1:
            im=im.crop((0,0,w,max(1,round(h*enter))))
            h=im.height
        if stroke:self.box((x-stroke,y-stroke,x+w+stroke-1,y+h+stroke-1),accent or self.accent,r+stroke)
        self.im.paste(im,(x,y),corner((w,h),r)if r else None)
        return x,y,w,h
    def soften(self,amount=.69):
        small=self.im.resize((68,120),Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(1.414))
        small=Image.blend(small,Image.new('RGB',small.size,self.bg),.458)
        self.im=Image.blend(self.im,small.resize((W,H),Image.Resampling.BICUBIC),amount)
        self.draw=ImageDraw.Draw(self.im)
    def insert(self,start,end,name,crop,tag,source_time=None,zoom=1.029,w=868,y=952,line=False):
        u=self.relative(start,end);enter=swoop(timed(self.t+1/30,start,.198))
        q=get_picture(name,mix(*source_time,u)if source_time else None)
        region=crop or (0,0,q.width,q.height)
        self.soften(.847)
        width=w*(1+(zoom-1)*herm(u))
        h=width*(region[3]-region[1])/(region[2]-region[0])
        top=y-h/2
        labelco=self.fg
        self.box((72,top-61,92,top-41),self.accent)
        self.label(tag,110,top-64,30,'mono',labelco,maxw=802,opacity=enter)
        x,y,w,h=self.picture(q,region,(507,y),width,r=7,enter=enter,stroke=3,accent=self.fg)
        if line and enter>.98:self.box((x,y+h-5,x+u*w,y+h),self.accent)
        return x,y,w,h
