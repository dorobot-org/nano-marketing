"""Use Blender's Python to add the original score and a camera workspace to a baked scene."""
from pathlib import Path
from xml.etree import ElementTree as ET
import sys,json,argparse,hashlib,math
import bpy
ROOT=Path(__file__).resolve().parents[1]
STUDIO=ROOT/'inputs'
URDF=STUDIO/'data/adora_nano/adora_nano.urdf'
LOG=ROOT/'.work/logs'
PATH=Path(bpy.data.filepath)
s=bpy.context.scene
ep=int(s.name[:2])
data=json.loads((ROOT/'assets'/('motion%d.json'%ep)).read_text())
score=ROOT/'scores'/(PATH.stem+'.wav')
songs=('','Two Hands','Sun Patch','Night Vision','Quarter Drop','One Tick')
bpm=(0,120,100,140,150,128)
def text_block(name,content):
    tex=bpy.data.texts.get(name) or bpy.data.texts.new(name)
    tex.clear();tex.write(content);tex.use_fake_user=True;tex.current_line_index=0
    return tex
def package(dest):
    dest.mkdir(exist_ok=True,parents=True)
    bpy.context.preferences.filepaths.save_version=0
    s.frame_set(1)
    s.render.use_sequencer=False
    s.render.filepath=f'//../.work/frames/{ep}/f'
    s.sync_mode='AUDIO_SYNC'
    s.use_audio=True;s.use_audio_scrub=False
    s.audio_volume=1.
    timeline=s.sequence_editor_create()
    for strip in list(timeline.strips):
        if strip.type=='SOUND':timeline.strips.remove(strip)
    wav=timeline.strips.new_sound('Nano   /   '+songs[ep],bpy.path.relpath(str(score)),channel=1,frame_start=1)
    wav.show_waveform=True
    wav.volume=1.
    assert wav.frame_final_duration==1800,wav.frame_final_duration
    bpy.ops.file.pack_all()
    assert wav.sound.packed_file
    wav.sound.filepath='//../scores/'+score.name
    for f in bpy.data.fonts:
        if f.packed_file:
            f.filepath='//../assets/nano/'+Path(f.filepath).name
    s.camera.data.passepartout_alpha=1.
    s.camera.data.show_passepartout=True
    s['Production']='AISLE Studio · Nano'
    s['Screen print']='ADORA'
    s['Episode']=ep
    s['Score']=songs[ep]
    s['BPM']=bpm[ep]
    s['Frames']=s.frame_end
    s['Rig']='Adora Nano · 28 CAD meshes · 17 movable joints per robot'
    s['Source URDF SHA-256']=hashlib.sha256(URDF.read_bytes()).hexdigest()
    s['Companion master']='../masters/'+PATH.stem+'.mp4'
    note=text_block('00   READ ME',f"""AISLE STUDIO     /     NANO     /     0{ep}
{s.name.split('/')[-1].strip()}

This file contains the 3D scene, camera animation, light cues and music.
Use the Layout workspace and press Space to play the timeline. Each marker
names one camera shot. The soundtrack is on channel 1 in the Video Sequencer.
The sequence editor is disabled for rendering so Cycles outputs a clean plate.
Scrub the timeline or press F12 for an individual frame.

The robot uses the Adora Nano URDF supplied in AISLE Studio. Each animated
joint is an axis-angle transform below a fixed origin. Select an empty in
the URDF collection and open the Graph Editor to adjust an angle.
All lengths are in metres. Blender choreography illustrates the task.

Frames 1–1800     /     30 fps     /     1080 × 1920     /     60 seconds
Original stereo score     /     {songs[ep]}     /     {bpm[ep]} BPM

The final video layers typography, measurements and any recorded material
over the camera render. Those layers are in production/titles.py.
After export, open masters/{PATH.stem}.mp4.

See the text blocks for the shot list, original robot description and
lettering license. CAD meshes, lettering and the stereo score are packed.
""")
    cues=[]
    for i,(frame,label) in enumerate(data['shots'],1):
        cues.append(f'{i:02d}    {frame+1:04d}    {frame//30:02d}s + {frame%30:02d}f     {label}')
    text_block('01   Shot list','Shot   Frame   Time          Name\n\n'+'\n'.join(cues)+'\n')
    text_block('02   adora_nano.urdf',URDF.read_text())
    text_block('03   Lettering · OFL',(ROOT/'production/licenses/Roboto-OFL.txt').read_text())
    for screen in bpy.data.screens:
        for a in screen.areas:
            v=a.spaces.active
            if a.type=='VIEW_3D' and screen.name.startswith(('Layout','Animation','Modeling')):
                v.clip_start=.002;v.clip_end=100
                v.overlay.show_overlays=False;v.show_gizmo=False
                v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.shading.light='STUDIO'
                v.shading.show_specular_highlight=True;v.shading.show_cavity=True;v.shading.cavity_type='SCREEN'
                v.region_3d.view_perspective='CAMERA'
                v.region_3d.view_camera_zoom=-2.
                v.region_3d.view_camera_offset=(0.,0.)
            if a.type=='TEXT_EDITOR':v.text=note
    print('PACKED',wav.frame_final_duration,wav.sound.packed_file.size,len(s.timeline_markers),flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/PATH.name),compress=True,relative_remap=False)
def check(mixdown=False):
    assert s.frame_start==1 and s.frame_end==1800 and s.render.fps==30 and s.render.fps_base==1.
    assert s.render.resolution_x==1080 and s.render.resolution_y==1920 and s.render.resolution_percentage==100
    assert s.render.engine=='CYCLES' and s.camera.data.dof.use_dof and s.render.use_motion_blur
    assert s.render.use_sequencer==False and s.use_audio and s.sync_mode=='AUDIO_SYNC'
    assert len(s.sequence_editor.strips)==1
    strip=s.sequence_editor.strips[0]
    assert strip.frame_final_start==1 and strip.frame_final_duration==1800 and strip.type=='SOUND' and not strip.mute
    assert strip.sound.packed_file is not None
    raw=strip.sound.packed_file.data
    digest=hashlib.sha256(raw).hexdigest()
    assert digest==hashlib.sha256(score.read_bytes()).hexdigest()
    deps=[a for a in bpy.utils.blend_paths(absolute=False,packed=False)if a and a!='<builtin>']
    # VSE retains a relative strip filename even for a packed Sound ID.
    assert all(a=='//../scores/'+score.name for a in deps),deps
    assert strip.sound.filepath=='//../scores/'+score.name
    strip_references=deps
    if mixdown:
        # Deliberately check in an isolated folder with no neighbouring WAV.
        assert not Path(bpy.path.abspath(strip.sound.filepath)).exists()
        result=ROOT/'.work/proof'/f'embedded{ep}.wav'
        result.parent.mkdir(parents=True,exist_ok=True)
        status=bpy.ops.sound.mixdown(filepath=str(result),container='WAV',codec='PCM',format='S24')
        assert 'FINISHED' in status

    markers=sorted(x.frame for x in s.timeline_markers)
    assert markers==[1+f for f,_ in data['shots']]
    num=3 if ep==5 else 1
    CAD=[o for o in bpy.data.meshes if o.name.startswith('Adora.CAD.')]
    assert len(CAD)==28
    for key in ('Livery  /  wordmark','Screen  /  title'):
        words=[o.data.body for o in s.objects if o.name.split('.')[0]==key]
        assert words==['ADORA']*num,(key,words)
    assert not [o for o in s.objects if o.type=='FONT' and 'aisle' in o.data.body.lower()]
    assert s['Screen print']=='ADORA'
    assert sum(1 for o in s.objects if o.data in CAD)==28*num
    model=ET.fromstring(bpy.data.texts['02   adora_nano.urdf'].as_string())
    joints=[node.attrib['name'] for node in model.findall('joint') if node.attrib['type']!='fixed']
    assert len(joints)==17
    movers=[o for o in s.objects if o.rotation_mode=='AXIS_ANGLE' and o.name.split('.')[0]in joints]
    assert len(movers)==17*num
    targets=[bpy.data.objects[j] for j in joints]
    # Check all camera and robot curves directly at integer frame positions.
    def evaluate(block,attribute,k):
        fc=block.animation_data.action.fcurves.find(attribute,index=k) if block.animation_data else None
        return fc.evaluate if fc else lambda f:getattr(block,attribute)[k]
    location=[evaluate(s.camera,'location',k) for k in range(3)]
    rotation=[evaluate(s.camera,'rotation_quaternion',k)for k in range(4)]
    angles=[evaluate(ob,'rotation_axis_angle',0)for ob in targets]
    lens=s.camera.data.animation_data.action.fcurves.find('lens')
    err=[0.,0.,0.]
    for i,row in enumerate(data['frames'],1):
        err[0]=max([err[0]]+[abs(a(i)-v) for a,v in zip(location,row['camera'])])
        err[1]=max([err[1],abs(lens.evaluate(i)-row['view'][-1])]+[abs(a(i)-v)for a,v in zip(rotation,row['view'])])
        err[2]=max([err[2]]+[abs(a(i)-v)for a,v in zip(angles,row['q'])])
    assert max(err)<.0001,err
    assert all(f.packed_file for f in bpy.data.fonts if f.filepath!='<builtin>')
    assert bpy.context.screen.name.startswith('Layout')
    assert all(a.spaces.active.region_3d.view_perspective=='CAMERA' for a in bpy.context.screen.areas if a.type=='VIEW_3D')
    result=dict(episode=ep,robots=num,silkscreen="ADORA",unique_cad_meshes=len(CAD),triangles_per_robot=sum(len(x.polygons)for x in CAD),
                driven_joints=len(movers),packed_audio_sha256=digest,shot_markers=len(markers),frames_checked=1800,
                max_errors=err,packed_strip_paths=strip_references)
    LOG.mkdir(parents=True,exist_ok=True)
    # Preserve the isolated mixdown report across later scene-only checks.
    report_name = f'packed{ep}.json' if mixdown else f'scene{ep}.json'
    (LOG/report_name).write_text(json.dumps(result,indent=2)+'\n')
    print('VERIFIED',result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--check',action='store_true')
    p.add_argument('--dest',type=Path,default=ROOT/'.work/delivery/scenes')
    p.add_argument('--mixdown',action='store_true')
    x=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if x.check:check(x.mixdown)
    else:package(x.dest)
