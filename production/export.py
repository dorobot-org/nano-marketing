"""Finish a minute-long episode from a Blender sequence and original stereo score."""
from graphics import *
from titles import edit
from concurrent.futures import ThreadPoolExecutor
import argparse,subprocess,shutil,time
TITLES=['','Codex Got Hands','My Room Has Physics','The Invisible Table','RGB Speedrun','Works on My Seed']
def export(ep,first=0,last=1800,output=None,preview=False,plates=None):
    assert 0<=first<last<=1800
    if not output and (first!=0 or last!=1800 or preview):raise ValueError('Select a separate output path for an excerpt')
    song=next((ROOT/'scores').glob(f'{ep:02d}-*.wav'))
    out=Path(output).resolve() if output else ROOT/'masters'/(song.stem+'.mp4')
    out.parent.mkdir(exist_ok=True,parents=True)
    stage=out.with_suffix('.partial.mp4')
    source=Path(plates)if plates else ROOT/'.work/frames'/str(ep)
    exe=shutil.which('ffmpeg')or str(ROOT/'.work/tools/ffmpeg')
    cuts=json.loads((ROOT/'assets'/f'motion{ep}.json').read_text())['shots']
    force=','.join('%.7f'%((i-first)/FPS)for i,n in cuts if first<i<last)
    size='720:1280' if preview else '1080:1920'
    dur=(last-first)/FPS
    cmd=[exe,'-nostdin','-hide_banner','-loglevel','warning','-y','-f','rawvideo','-s','1080x1920','-pixel_format','rgb24','-framerate','30','-i','pipe:0',
        '-ss',str(first/FPS),'-i',str(song),'-map','0:v','-map','1:a','-t',f'{dur:.8f}',
        '-filter_threads','2','-vf','scale='+size+':flags=lanczos+accurate_rnd+full_chroma_int:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-c:v','libx264','-threads','7','-profile:v','high','-level','4.1','-preset','medium'if preview else 'slow',
        '-g','60','-keyint_min','12','-crf','17.5'if preview else '16','-maxrate','10M'if preview else '20M','-bufsize','28M'if preview else '40M',
        '-x264-params','aq-mode=3:aq-strength=0.81:ref=4:deblock=-1,-1:colorprim=bt709:transfer=bt709:colormatrix=bt709','-c:a','aac','-b:a','256k','-ar','48000','-ac','2',
        '-metadata','title=AISLE Studio  /  '+TITLES[ep],'-metadata','artist=AISLE Studio','-metadata:s:a:0','language=eng',
        '-movflags','+faststart']
    if force:cmd+=['-force_key_frames',force]
    proc=subprocess.Popen(cmd+[str(stage)],stdin=subprocess.PIPE,bufsize=1024*1024*8)
    def read_plate(i):
        filename=source/f'f{i+1:04}.png'
        raw=cv2.imread(str(filename),cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
        if raw is None:raise RuntimeError(f'Cannot decode {filename}')
        if not preview and raw.shape!=(H,W,3):raise RuntimeError(('Invalid plate dimensions',filename,raw.shape))
        return cv2.cvtColor(raw,cv2.COLOR_BGR2RGB)
    start=time.time()
    try:
        with ThreadPoolExecutor(max_workers=2)as pool:
            ss={i:pool.submit(read_plate,i) for i in range(first,min(first+5,last))}
            for i in range(first,last):
                r=ss.pop(i).result()
                if i+5<last:ss[i+5]=pool.submit(read_plate,i+5)
                im=edit(Frame(ep,i,r))
                proc.stdin.write(im.tobytes())
                if (i-first+1)%150==0:print('Cut',ep, i+1,'/',last,round((i-first+1)/(time.time()-start),2),'fps',flush=True)
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('FFmpeg encoding failed')
    except BaseException:
        if proc.poll()is None:proc.kill();proc.wait()
        raise
    stage.replace(out)
    print('Done',out,round(out.stat().st_size/1e6,2),'MB')
    return out
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('episode',type=int,choices=range(1,6))
    parser.add_argument('--first',default=0,type=int)
    parser.add_argument('--last',default=1800,type=int)
    parser.add_argument('--output');parser.add_argument('--preview',action='store_true')
    parser.add_argument('--plates')
    p=parser.parse_args()
    export(p.episode,p.first,p.last,p.output,p.preview,p.plates)
