"""Store clean Cycles plates losslessly and check SHA-256 on all decoded RGB samples."""
import argparse,hashlib,json,shutil,subprocess as sp,os,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FF=shutil.which('ffmpeg') or str(ROOT/'.work/tools/ffmpeg')
BIN=[FF,'-v','error','-xerror','-nostdin','-y','-filter_threads','2']
RGB=['-map','0:v:0','-c:v','rawvideo','-threads','2','-pix_fmt','rgb24','-f','framehash','-hash','SHA256']
def require(ok,message):
    if not ok:raise RuntimeError(message)
def hashes(path,frames):
    rows=[s.split(',')for s in path.read_text().splitlines() if s.startswith('0,')]
    require(len(rows)==frames,'Truncated frame checksum table')
    require(all(int(v[4])==6220800 and len(v[5].strip())==64 for v in rows),'Unexpected RGB format')
    return [a[5].strip()for a in rows]
def digest(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def name(ep):
    return ROOT/'.work/plates'/(next((ROOT/'scores').glob(f'{ep:02d}-*.wav')).stem+'.mkv')
def frameset(ep):return ROOT/'.work/frames'/str(ep)
def audit(archive,reference,frames):
    with tempfile.TemporaryDirectory(dir=archive.parent)as tmp:
        test=Path(tmp)/'decoded.txt'
        sp.run(BIN+['-threads','4','-i',str(archive),*RGB,str(test)],check=True)
        require(hashes(reference,frames)==hashes(test,frames),'RGB mismatch in archive')
    return digest(archive)
def pack(ep):
    dst=name(ep);dst.parent.mkdir(exist_ok=True,parents=True)
    src=frameset(ep)
    files=[src/f'f{n:04d}.png'for n in range(1,1801)]
    require(all(p.is_file()and p.stat().st_size>0 for p in files),'Complete the 1,800 frames before packing')
    before=[(p.stat().st_size,p.stat().st_mtime_ns)for p in files]
    size=sum(v[0]for v in before)
    with tempfile.TemporaryDirectory(dir=dst.parent)as tmp:
        stage=Path(tmp)/dst.name
        ref=stage.with_suffix('.framehash')
        print('Encoding 1,800 RGB plates for',dst.stem,flush=True)
        sp.run(BIN+['-threads','3','-start_number','1','-framerate','30','-i',str(src/'f%04d.png'),
               '-map','0:v:0','-frames:v','1800','-c:v','libx264rgb','-preset','veryfast','-crf','0',
               '-pix_fmt','rgb24','-threads','5','-g','30','-colorspace','rgb','-color_range','pc',
               '-an','-metadata','title=Clean Cycles pass / '+dst.stem,str(stage),*RGB,'-frames:v','1800',str(ref)],check=True)
        print('Comparing the decoded RGB pixel hashes',flush=True)
        sha=audit(stage,ref,1800)
        require(before==[(p.stat().st_size,p.stat().st_mtime_ns)for p in files],'Source plates changed during packing')
        report=dict(episode=ep,format='H.264 lossless RGB',sha256=sha,framehash_sha256=digest(ref),frames=1800,
                    matched=1800,bytes=stage.stat().st_size,source_bytes=size,source_files=before)
        rec=stage.with_suffix('.json')
        rec.write_text(json.dumps(report)+'\n')
        stage.replace(dst)
        ref.replace(dst.with_suffix('.framehash'));rec.replace(dst.with_suffix('.json'))
        print('Matched all 1,800 frames.',round(size/1e9,3),'GB to',round(dst.stat().st_size/1e9,3),'GB',flush=True)
def verify(ep):
    movie=name(ep)
    ref=movie.with_suffix('.framehash')
    doc=json.loads(movie.with_suffix('.json').read_text())
    require(doc['framehash_sha256']==digest(ref),'Damaged source checksum table')
    require(doc['sha256']==audit(movie,ref,1800),'File changed since initial check')
    print('Verified',movie)
def restore(ep,first,last,target):
    require(1<=first<=last<=1800,'Frame range must be between 1 and 1,800')
    movie=name(ep)
    ref=movie.with_suffix('.framehash')
    out=target or frameset(ep)
    out.mkdir(exist_ok=True,parents=True)
    require(not any((out/f'f{x:04}.png').exists()for x in range(first,last+1)),'Select an empty output range')
    expected=hashes(ref,1800)[first-1:last]
    with tempfile.TemporaryDirectory(dir=out)as d:
        temp=Path(d);pattern=temp/'f%04d.png'
        sp.run(BIN+['-threads','4','-i',str(movie),'-map','0:v:0','-vf',f'trim=start_frame={first-1}:end_frame={last},setpts=PTS-STARTPTS',
                 '-frames:v',str(len(expected)),'-start_number',str(first),'-pix_fmt','rgb24','-c:v','png',
                 '-compression_level','1','-threads','4',str(pattern)],check=True)
        test=temp/'restore.txt'
        sp.run(BIN+['-threads','4','-framerate','30','-start_number',str(first),'-i',str(pattern),*RGB,str(test)],check=True)
        require(hashes(test,len(expected))==expected,'Restored pixels differ')
        for p in temp.glob('*.png'):p.replace(out/p.name)
    print('Restored',len(expected),'verified RGB plates to',out)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('operation',choices=['pack','verify','restore'])
    p.add_argument('episode',type=int,choices=range(1,6))
    p.add_argument('--first',type=int,default=1);p.add_argument('--last',type=int,default=1800)
    p.add_argument('--target',type=Path)
    a=p.parse_args()
    if a.operation=='pack':pack(a.episode)
    elif a.operation=='verify':verify(a.episode)
    else:restore(a.episode,a.first,a.last,a.target)
