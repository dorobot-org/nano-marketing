"""Blender 4.5. Assemble a separate, editable Sequencer project from clean PNGs and the Markdown titles."""
from pathlib import Path
import argparse
import sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"production"))
from cues import read_cues

def create(ep, first, last, plates, destination):
    if destination.exists():
        raise FileExistsError(destination)
    files = [plates/f"f{i:04d}.png" for i in range(first,last+1)]
    for f in files:
        if not f.is_file():
            raise FileNotFoundError(f)
    wav, = (ROOT/"scores").glob(f"{ep:02d}-*.wav")
    fontpath = ROOT/"inputs/fonts/Roboto-Bold.ttf"
    scene = bpy.context.scene
    scene.name = f"{ep:02d}  /  ADORA Nano  /  Editable edit"
    scene.frame_start = first
    scene.frame_end = last
    scene.sync_mode = "AUDIO_SYNC"
    scene.use_audio = True
    scene.audio_volume = 1
    render = scene.render
    render.use_sequencer = True
    render.fps,render.fps_base = 30,1.0
    render.resolution_x,render.resolution_y,render.resolution_percentage = 1080,1920,100
    render.pixel_aspect_x = render.pixel_aspect_y = 1
    render.image_settings.file_format = "FFMPEG"
    render.ffmpeg.format,render.ffmpeg.codec = "MPEG4","H264"
    render.ffmpeg.constant_rate_factor = "HIGH"
    render.ffmpeg.audio_codec,render.ffmpeg.audio_mixrate = "AAC",48000
    render.ffmpeg.audio_channels,render.ffmpeg.audio_bitrate = "STEREO",256
    render.filepath = "//"+destination.stem+"-"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure,scene.view_settings.gamma = 0.0,1.0
    scene.sequencer_colorspace_settings.name = "sRGB"
    ed = scene.sequence_editor_create()
    if len(ed.strips):
        raise ValueError("Open the factory Video Editing template before running the script.")
    footage = ed.strips.new_image("Clean Cycles pictures",str(files[0]),channel=1,frame_start=first,fit_method="FIT")
    for f in files[1:]:
        footage.elements.append(f.name)
    footage.frame_final_duration = len(files)
    music = ed.strips.new_sound("Score  /  "+wav.stem,str(wav),channel=2,frame_start=1)
    music.show_waveform = True
    music.volume = 1.0
    if music.frame_final_duration!=1800:
        raise RuntimeError("Expected a 60-second WAV.")
    font = bpy.data.fonts.load(str(fontpath))
    count = 0
    for start, end, content in read_cues(ep):
        if end<first or start>last:
            continue
        t = ed.strips.new_effect(f"{start:04d}  "+content.replace("\n"," "),"TEXT",channel=3,
                                  frame_start=max(start,first),frame_end=min(end,last)+1)
        t.text = content
        t.font = font
        t.font_size = min(89,round(815/(.79*max(map(len,content.splitlines())))))
        t.location = (.464,.836)
        t.anchor_x,t.anchor_y,t.alignment_x = "CENTER","CENTER","CENTER"
        t.wrap_width = .817
        t.color = (1,1,1,1)
        t.use_box = True
        t.box_color = (.0022,.0075,.014,.91)
        t.box_margin = .018
        t.blend_type = "ALPHA_OVER"
        count += 1
    for marker,label,_ in read_cues(ep):
        if not first<=marker<=last:continue
        scene.timeline_markers.new(f"Title {marker}–{label}",frame=marker)
    scene.frame_set(first)
    def relative(filename):
        return bpy.path.relpath(str(filename),start=str(destination.parent))
    footage.directory = relative(plates)+"/"
    music.sound.filepath = relative(wav)
    font.filepath = relative(fontpath)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(destination),relative_remap=False,compress=True)
    # The strip holds its own path in addition to the Sound datablock.
    # Blender needs a saved project before it can convert the strip path.
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(filepath=str(destination),relative_remap=False,compress=True)
    for p in bpy.utils.blend_paths(absolute=False,packed=False):
        if not p.startswith("//") or not Path(bpy.path.abspath(p)).is_file():
            raise RuntimeError(f"Check the external strip path {p}")
    print("TIMELINE",destination, len(files),"pictures",count,"editable titles",flush=True)

if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("episode",type=int)
    p.add_argument("first",type=int)
    p.add_argument("last",type=int)
    p.add_argument("plates",type=Path)
    p.add_argument("destination",type=Path)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    create(args.episode,args.first,args.last,args.plates,args.destination)
