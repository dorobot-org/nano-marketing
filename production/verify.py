"""Audit finished media on disk. Decode every picture and every audio packet, then make a shot sheet."""
from pathlib import Path
import json, re, hashlib, math, shutil, subprocess as sp, sys, argparse, struct
from fractions import Fraction
import numpy as np
import soundfile as sf
from PIL import Image, ImageFont, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
LOG=ROOT/'.work/logs'
PROOF=ROOT/'.work/proof'
FF=shutil.which('ffmpeg') or str(ROOT/'.work/tools/ffmpeg')
FP=shutil.which('ffprobe') or str(ROOT/'.work/tools/ffprobe')
def require(ok,*msg):
    if not ok:raise RuntimeError(' '.join(map(str,msg)))
def box_names(filename):
    end=filename.stat().st_size
    with filename.open('rb')as f:
        while f.tell()<end:
            start=f.tell()
            n,k=struct.unpack('>I4s',f.read(8))
            if n==1:n=struct.unpack('>Q',f.read(8))[0]
            if n==0:n=end-start
            require(8<=n<=end-start,'Invalid MP4 box',k)
            yield k.decode('ascii')
            f.seek(start+n)
def info(filename,frames,w):
    boxes=list(box_names(filename))
    require(boxes.index('moov')<boxes.index('mdat'),'moov location')
    details=json.loads(sp.check_output([FP,'-v','error','-show_format','-show_streams','-of','json',str(filename)]))
    v,a=details['streams']
    def expect(data,**kwargs):
        for k,t in kwargs.items():
            require(str(data.get(k))==str(t),'Expected',k,t,'received',data.get(k))
    expect(v,codec_name='h264',profile='High',width=w,height=w*16//9,pix_fmt='yuv420p',
           avg_frame_rate='30/1',r_frame_rate='30/1',sample_aspect_ratio='1:1',nb_frames=frames,
           color_range='tv',color_space='bt709',color_transfer='bt709',color_primaries='bt709')
    expect(a,codec_name='aac',profile='LC',channels=2,channel_layout='stereo',sample_rate=48000)
    for obj in (v,a,details['format']):
        require(abs(float(obj['duration'])-frames/30)<.0001 and float(obj['start_time'])==0,'Unexpected stream timing',obj.get('duration'),obj.get('start_time'))
    pts=json.loads(sp.check_output([FP,'-v','error','-select_streams','v:0','-show_entries','packet=pts,duration,flags','-of','json',str(filename)]))['packets']
    unit=Fraction(v['time_base'])*30
    require(sorted(Fraction(x['pts'])*unit for x in pts)==list(range(frames)),'PTS discontinuity')
    require(all(Fraction(x['duration'])*unit==1 for x in pts),'Variable frame durations')
    keys=[int(x['pts']*unit)for x in pts if 'K'in x['flags']]
    rate=[round(float(i['bit_rate'])/1000) for i in (v,a)]
    return dict(codec='H.264 High',pixels=[v['width'],v['height']],chroma=v['pix_fmt'],color='BT.709',fps=30,
                pts_contiguous=True,faststart=True,audio='AAC-LC stereo 48 kHz',kbps=rate,duration=round(frames/30,6)),keys
def sound(filename,master,frames):
    cm=[FF,'-v','error','-nostdin','-xerror','-i',str(filename),'-vn','-map','0:a:0','-ac','2','-ar','48000','-f','f32le','-']
    dec=np.frombuffer(sp.check_output(cm),dtype='<f4').reshape(-1,2).astype('float64')
    secs=frames/30
    N=frames*1600
    require(N<=len(dec)<=N+1024,'Unexpected decoded audio samples',len(dec),N)
    ref,rate=sf.read(master,frames=N,always_2d=True)
    require(rate==48000 and len(ref)==N,'Incorrect score')
    x=dec[:N]
    require(np.isfinite(x).all() and abs(x).max()<1,'Audio clipping')
    corr=(x*ref).sum(0)/np.sqrt((x*x).sum(0)*(ref*ref).sum(0))
    require(corr.min()>.971,'Score mismatch or sample offset',corr)
    chunks=(x[:len(x)//24000*24000]**2).reshape(-1,48000)
    floor=10*np.log10(chunks.mean(1).min()+1e-16)
    require(floor>-66,'Possible loss of signal',floor)
    report=sp.run([FF,'-nostdin','-hide_banner','-nostats','-xerror','-i',str(filename),'-vn','-af','ebur128=peak=true','-f','null','-'],check=True,stderr=sp.PIPE,text=True).stderr.rsplit('Summary:',1)[-1]
    def field(label):return float(re.search(r'\b'+label+r':\s*(-?[\d.]+)',report)[1])
    lufs=field('I');peak=field('Peak')
    require(-16<=lufs<=-12 and peak<=-1,'Loudness outside target',lufs,peak)
    return dict(samples=N,wav_correlation=np.round(corr,6).tolist(),quietest_500ms_dbfs=round(float(floor),2),integrated_lufs=lufs,true_peak_dbtp=peak)
def chunks(ix):
    groups=[]
    for k in ix:
        if not groups or k!=groups[-1][-1]+1:groups.append([int(k)])
        else:groups[-1].append(int(k))
    return [(g[0],g[-1])for g in groups]
def pictures(filename,shots,frames,stem):
    W=216;H=384;columns=6
    end=shots[1:]+[[frames,'end']]
    centers={int((a+b)/2):j for j,((a,_),(b,_)) in enumerate(zip(shots,end))}
    proof=Image.new('RGB',((W+4)*min(columns,len(centers)),(H+22)*math.ceil(len(centers)/columns)),'#0E1521')
    pen=ImageDraw.Draw(proof)
    fontpath=Path('/System/Library/Fonts/Menlo.ttc')
    font=ImageFont.truetype(str(fontpath),12,index=0) if fontpath.is_file()else ImageFont.load_default()
    cmd=[FF,'-nostdin','-v','error','-xerror','-threads','4','-i',str(filename),'-map','0:v:0','-an','-filter_threads','2',
         '-vf',f'scale={W}:{H}:flags=area+accurate_rnd:in_color_matrix=bt709:out_range=full,format=rgb24',
         '-fps_mode','passthrough','-f','rawvideo','-']
    luma=[];spread=[];delta=[];motion=[];i=0;prev=None
    with sp.Popen(cmd,stdout=sp.PIPE)as p:
        while True:
            chunk=p.stdout.read(W*H*3)
            if not chunk:break
            require(len(chunk)==W*H*3,'Truncated picture',i+1)
            picture=np.frombuffer(chunk,dtype=np.uint8).reshape(H,W,3)
            if i in centers:
                j=centers[i];ox=j%columns*(W+4);oy=j//columns*(H+22)
                proof.paste(Image.fromarray(picture),(ox,oy))
                pen.text((ox+3,oy+H+3),'%05.2fs  %s'%(i/30,shots[j][1][:18]),fill='#DCECF3',font=font)
            g=picture.astype('float32')
            y=.2126*g[:,:,0]+.7152*g[:,:,1]+.0722*g[:,:,2]
            luma.append(float(y.mean()))
            spread.append(float(y[103:248,8:202].std()))
            d=abs(y-prev)if prev is not None else np.zeros_like(y)
            delta.append(float(d.mean()))
            motion.append(float(d[104:250,2:205].mean()))
            prev=y;i+=1
        require(p.wait()==0,'Video decoder error')
    require(i==frames,'Unexpected video length',i,frames)
    proof.save(PROOF/(stem+'.jpg'),quality=94,subsampling=0)
    cut=set(a for a,n in shots)
    runs=chunks(np.flatnonzero(np.array(delta)<.12))
    longest=max([v-u+1 for u,v in runs]or[0])
    review=[(a,b) for a,b in runs if b-a>=11]
    unusual=[(i,round(d,1))for i,d in enumerate(delta)if d>36 and i not in cut]
    metrics=dict(luma=luma,spread=spread,delta=delta,center_delta=motion)
    (LOG/(stem+'-frames.json')).write_text(json.dumps({k:np.round(v,3).tolist()for k,v in metrics.items()}))
    require(min(luma)>4 and max(luma)<250,'Black or white frame',min(luma),max(luma))
    require(min(spread)>1.25,'Flat picture in centre',int(np.argmin(spread)),min(spread))
    if review:print('Review static holds',review)
    if unusual:print('Review large changes outside cuts',unusual[:18])
    return dict(decoded_frames=i,shot_count=len(shots),luma_range=[round(min(luma),2),round(max(luma),2)],longest_near_still_frames=longest,
                holds=review,changes_outside_camera_cuts=unusual,median_frame_delta=round(float(np.median(delta)),3))
def check(ep,excerpt=None,frames=1800,width=1080):
    master=next((ROOT/'scores').glob(f'0{ep}*.wav'))
    file=ROOT/'masters'/(master.stem+'.mp4') if excerpt is None else Path(excerpt)
    stem=('final' if not excerpt else 'test')+str(ep)
    shotpath=ROOT/'assets'/f'motion{ep}.json'
    shots=[x for x in json.loads(shotpath.read_text())['shots'] if x[0]<frames]
    LOG.mkdir(parents=True,exist_ok=True);PROOF.mkdir(parents=True,exist_ok=True)
    with file.open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    meta,keys=info(file,frames,width)
    missing=[i for i,n in shots if i not in keys]
    require(not missing,'Missing keyframes at cuts',missing)
    data=dict(name=file.name,bytes=file.stat().st_size,sha256=sha,**meta,
              **sound(file,master,frames),**pictures(file,shots,frames,stem))
    report=LOG/(stem+'.json')
    report.write_text(json.dumps(data,indent=2)+'\n')
    print(file.name,frames,'pictures,',len(shots),'cuts,',data['integrated_lufs'],'LUFS,',data['true_peak_dbtp'],'dBTP, longest hold',data['longest_near_still_frames'],'frames. Report in',report)
    return data
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('episodes',nargs='+',type=int,choices=range(1,6))
    p.add_argument('--excerpt')
    p.add_argument('--frames',type=int,default=1800)
    p.add_argument('--width',type=int,default=1080)
    ns=p.parse_args()
    if not ns.excerpt:require(ns.frames==1800 and ns.width==1080,'Masters must be 1800 frames at 1080 x 1920')
    for ep in ns.episodes:check(ep,ns.excerpt,ns.frames,ns.width)
