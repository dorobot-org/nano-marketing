"""Load an editable episode in Blender and render a resumable plate sequence."""
from pathlib import Path
import bpy,sys,argparse,os,time
p=argparse.ArgumentParser()
p.add_argument('--from-frame',type=int,default=1)
p.add_argument('--through',type=int,default=1800)
p.add_argument('--samples',type=int)
p.add_argument('--percent',type=int)
p.add_argument('--folder')
p.add_argument('--force',action='store_true')
p.add_argument('--still',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
root=Path(__file__).resolve().parent.parent
scene=bpy.context.scene
ep=int(scene.name[:2])
out=root/'.work/frames'/str(ep) if not args.folder else Path(args.folder).resolve()
out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'production'))
from devices import configure
configure(scene)
if not 1 <= args.from_frame <= args.through <= 1800:
    raise ValueError('Use Blender frames 1 through 1800, inclusive.')
if args.samples is not None and args.samples < 1:raise ValueError('Samples must be positive.')
if args.percent is not None and not 1 <= args.percent <= 100:raise ValueError('Use 1 to 100 percent.')
scene.frame_start=args.from_frame
scene.frame_end=args.through
if args.samples:
    scene.cycles.samples=args.samples
    scene.cycles.adaptive_min_samples=min(scene.cycles.adaptive_min_samples,args.samples)
if args.percent:scene.render.resolution_percentage=args.percent
if args.still:scene.render.use_motion_blur=False
scene.render.use_overwrite=args.force
scene.render.filepath=str(out/'f')
scene.render.use_persistent_data=True
scene.render.use_placeholder=False
scene.render.image_settings.compression=10
print('Rendering',ep,scene.frame_start,scene.frame_end,scene.cycles.samples,scene.render.resolution_percentage,'%',out)
bpy.ops.render.render(animation=True)
