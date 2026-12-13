"""Dedicated portrait photography in the fully animated sets. Requires Blender's Python."""
from pathlib import Path
import sys,math,bpy,argparse
from mathutils import Vector,Quaternion
from math import sin,cos,radians
ROOT=Path(__file__).resolve().parents[1]
# Seconds, point of interest, camera longitude and latitude, horizontal field at subject, lens, stop, bank.
TAKES={
1:[
 (29.71,(.23,.0,.442),8,19,.776,42,11,-3),
 (32.02,(.185,.012,.391),12,21,.847,43,11,-4),
 (2.17,(.18,-.004,.422),-17,17,.867,41,13,0),
 (29.54,(.194,.008,.404),3,6,.75,40,12,-1)],
2:[
 (34.91,(.0,-.015,.357),51,8,.589,37,17,1),
 (34.97,(.014,-.016,.363),47,9,.605,35,17,-3),
 (34.74,(.0,-.015,.285),49,8,.553,40,17,1),
 (34.80,(-.044,-.027,.362),49,8,.624,36,17,1)],
3:[
 (10.131,(.214,.017,.598),29,22,.401,47,16,-3),
 (10.384,(.216,.017,.538),26,35,.401,51,13,-5),
 (10.381,(.103,-.106,.491),17,13,.212,56,10,-5),
 (10.28,(.219,.012,.583),56,23,.404,50,13,-5)],
4:[
 (46.056,(.662,.082,.608),39,28,.408,42,16,-7),
 (46.23,(.628,.069,.642),26,24,.431,45,15,-4),
 (46.25,(.641,.056,.628),11,38,.409,45,17,3),
 (46.17,(.641,.078,.647),20,35,.446,42,15,-7)],
5:[
 (37.74,(.644,.021,.569),113,64,.165,59,14,-9),
 (39.61,(.641,.016,.567),143,44,.164,52,14,-7),
 (22.73,(-1.937,.003,1.427),18,5,.626,62,6,-6),
 (27.412,(.559,.102,.688),36,16,.269,53,15,-6)],
}
DEFAULT={1:0,2:1,3:0,4:3,5:3}
def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('--which',default=-1,type=int)
    parser.add_argument('--samples',default=12,type=int)
    parser.add_argument('--percent',default=31,type=int)
    parser.add_argument('--out',default='.work/proof/posters')
    parser.add_argument('--label',default='')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    s=bpy.context.scene
    ep=int(s.name[:2])
    c=s.camera
    c.animation_data_clear();c.data.animation_data_clear()
    s.render.use_motion_blur=False;s.render.use_overwrite=True;s.render.use_sequencer=False
    s.render.resolution_percentage=args.percent;s.render.image_settings.file_format='PNG'
    s.cycles.samples=args.samples;s.cycles.adaptive_min_samples=min(24,args.samples);s.cycles.adaptive_threshold=.018
    sys.path.insert(0,str(ROOT/'production'))
    from devices import configure
    configure(s)
    dest=ROOT/args.out;dest.mkdir(exist_ok=True,parents=True)
    for j,(sec,target,a,b,width,mm,stop,roll) in enumerate(TAKES[ep]):
        if args.which>=0 and j!=args.which:continue
        if args.which==-2 and j!=DEFAULT[ep]:continue
        s.frame_set(round(sec*30)+1)
        p=Vector(target);a=radians(a);b=radians(b)
        c.data.lens=mm;c.data.dof.aperture_fstop=stop
        c.data.dof.focus_distance=width*mm/20.25
        c.location=p+Vector((cos(a)*cos(b),sin(a)*cos(b),sin(b)))*c.data.dof.focus_distance
        c.rotation_quaternion=(p-c.location).to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(roll))
        s.render.filepath=str(dest/f'p{ep}-{j}{args.label}.png')
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':run()
