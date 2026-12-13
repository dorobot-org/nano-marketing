from pathlib import Path
import sys,argparse,time,os,importlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import *
parser=argparse.ArgumentParser()
parser.add_argument('episode',type=int)
parser.add_argument('--save',action='store_true')
parser.add_argument('--output-dir',type=Path,default=ROOT/'scenes')
parser.add_argument('--frames',default=None)
parser.add_argument('--percent',default=27,type=int)
parser.add_argument('--samples',default=9,type=int)
parser.add_argument('--blur',action='store_true')
parser.add_argument('--label',default='pre')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
ep=args.episode
module=importlib.import_module(f'ep{ep}')
anim=module.build()
s.name=f'0{ep}    /    '+module.TITLE
s.render.filepath=f'//../.work/frames/{ep}/f'
s.cycles.samples=48;s.cycles.adaptive_threshold=.032;s.cycles.adaptive_min_samples=12
if args.save:
    bpy.ops.file.pack_all()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    name=args.output_dir/f'0{ep}-{module.SLUG}.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(name),compress=True,relative_remap=False)
    print('Saved',name)
if args.frames:
    s.render.resolution_percentage=args.percent
    s.cycles.samples=args.samples;s.cycles.adaptive_min_samples=min(12,args.samples)
    s.render.use_motion_blur=args.blur
    out=ROOT/'.work/proof'/f'{args.label}{ep}'
    out.mkdir(exist_ok=True,parents=True)
    if args.frames=='shots':frames=[(a+b)//2 for a,b in zip(anim.cuts,anim.cuts[1:])]
    elif args.frames=='edges':frames=sorted(set([int(a+(b-a-1)*u) for a,b in zip(anim.cuts,anim.cuts[1:]) for u in (0,.5,1)]))
    else:frames=[round(float(x)*30) for x in args.frames.split(',')]
    for i in frames:
        s.frame_set(i+1);s.render.filepath=str(out/f'f{i:04}.png')
        bpy.ops.render.render(write_still=True)
