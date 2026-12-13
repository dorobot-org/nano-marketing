#!/usr/bin/env python3
"""Portable entry point for the ADORA Nano Blender project. All frame arguments are 1-based, inclusive."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import wave
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PROD = ROOT / "production"
WORK = ROOT / ".work"
sys.path.insert(0, str(PROD))
from publish import COPY
from cues import read_cues

def require(condition, message):
    if not condition:
        raise SystemExit(message)

def single(folder, episode, extension):
    found = sorted((ROOT / folder).glob(f"{episode:02d}-*.{extension}"))
    require(len(found) == 1, f"Expected one {episode:02d}-*.{extension} in {folder}, found {len(found)}.")
    return found[0]

def episode_ids():
    variant = ROOT/"variant.json"
    if variant.is_file():
        return [int(json.loads(variant.read_bytes())["episode"])]
    return list(range(1,6))

def metadata(episode):
    return json.loads((ROOT / "assets" / f"motion{episode}.json").read_bytes())

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(2**20), b""):
            h.update(block)
    return h.hexdigest()

def blender():
    override = os.environ.get("BLENDER")
    options = [override] if override else [
        shutil.which("blender"),
        "/Applications/Blender.app/Contents/MacOS/Blender",
        ROOT / ".work/tools/Blender.app/Contents/MacOS/Blender",
    ]
    for candidate in options:
        if candidate and Path(candidate).expanduser().is_file():
            return str(Path(candidate).expanduser().resolve())
    raise SystemExit("Set BLENDER to the full path of Blender 4.5 LTS, including the executable.")

def environment():
    env = dict(os.environ)
    for name, child in (("BLENDER_USER_CONFIG","config"), ("BLENDER_USER_SCRIPTS","scripts"),
                        ("TMPDIR","tmp"), ("TEMP","tmp"), ("TMP","tmp")):
        path = WORK / child
        path.mkdir(parents=True, exist_ok=True)
        env[name] = str(path)
    for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
        env.setdefault(key, "1")
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1")
    for child in ("logs", "proof", "frames"):
        (WORK / child).mkdir(exist_ok=True)
    return env

def run(command):
    print("+", " ".join(map(str, command)), flush=True)
    subprocess.run(list(map(str, command)), check=True, cwd=ROOT, env=environment())

def python_job(name, *args):
    run([sys.executable, PROD / f"{name}.py", *args])

def blender_job(episode, name, *args):
    scene = single("scenes", episode, "blend")
    source = ["--app-template","Video_Editing"] if name=="timeline" else [str(scene)]
    cmd = [blender(), "-b", "--factory-startup", *source,
           "--python-exit-code", "1", "--python", str(PROD / f"{name}.py"), "--", *map(str,args)]
    env = environment()
    log = WORK / "logs" / f"{name}-{episode}.log"
    print(f"Blender {name} on {scene.name}. Follow {log.relative_to(ROOT)}", flush=True)
    with log.open("w", encoding="utf-8") as out:
        p = subprocess.run(cmd, stdout=out, stderr=subprocess.STDOUT, cwd=ROOT, env=env)
    lines = log.read_text(encoding="utf-8",errors="replace").splitlines()
    if p.returncode:
        raise SystemExit("\n".join(lines[-30:]) + f"\nBlender exited with {p.returncode}. See {log}")
    for line in lines:
        if line.startswith(("VERIFIED", "Cycles ", "Rendering ", "TIMELINE")):
            print(line, flush=True)

def audit_inputs():
    model = ROOT / "inputs/data/adora_nano/adora_nano.urdf"
    doc = ET.parse(model)
    files = {model.parent / x.attrib["filename"] for x in doc.findall(".//mesh")}
    for m in sorted(files):
        require(m.is_file(), f"Missing URDF mesh {m}")
    visible = [x.attrib["name"] for x in doc.findall("link") if x.find("visual") is not None]
    joints = [j for j in doc.findall("joint") if j.attrib["type"] != "fixed"]
    require((len(visible),len(joints))==(28,17), "Unexpected Nano assembly.")
    for name in visible:
        require((ROOT/"assets/nano"/f"{name}.npz").is_file(), f"Missing prepared link {name}.")
    for extra in ("assets/nano/Roboto-Bold.ttf","assets/nano/RobotoMono-Regular.ttf","assets/recordings/022.npz",
                  "inputs/media/beginner-walkthrough.mp4","inputs/media/nano-three-cubes-3x.mp4",
                  "inputs/fonts/Roboto-Bold.ttf","inputs/fonts/RobotoMono-Regular.ttf","inputs/fonts/Roboto-Regular.ttf"):
        require((ROOT/extra).is_file(),f"Missing {extra}.")
    print(f"Nano has {len(visible)} visual links, {len(joints)} moving joints and {len(files)} referenced mesh files.")
    print("URDF SHA-256",digest(model))
    total = 0
    for n in episode_ids():
        scene = single("scenes", n, "blend")
        wav = single("scores", n, "wav")
        require(scene.stem==wav.stem,f"Mismatched episode {n} scene and score.")
        if len(episode_ids())>1:
            require(scene.stem==single("stills", n,"jpg").stem, f"Mismatched episode {n} cover.")
        with wave.open(str(wav), "rb") as w:
            require((w.getframerate(),w.getsampwidth(),w.getnchannels(),w.getnframes()) ==
                    (48000,3,2,2880000), f"Expected 60 s 24-bit stereo at 48 kHz in {wav}.")
        data = metadata(n)
        cuts = [i for i,_ in data["shots"]]
        require(data["episode"]==n and len(data["frames"])==1800 and cuts and cuts[0]==0
                and cuts[-1]<1800 and cuts==sorted(set(cuts)), f"Inconsistent timing for episode {n}.")
        require(all(len(r["q"])==17 and len(r["camera"])==3 for r in data["frames"]), f"Invalid pose in {n}.")
        require((ROOT/"assets"/f"clearance{n}.npz").is_file(), f"Missing clearances for {n}.")
        read_cues(n)
        total += len(cuts)
        print(f"{n:02d}  {len(cuts):2d} shots   1,800 frames   60 s   {scene.name}")
    print(f"{total} shots in this project. Use check to inspect scene contents in Blender.")

def tools():
    from importlib import metadata as packages
    require(sys.version_info >= (3,11), "Use Python 3.12 for the finishing scripts.")
    for line in (PROD/"requirements.txt").read_text().splitlines():
        name, target = line.split("==")
        try:
            current = packages.version(name)
        except packages.PackageNotFoundError:
            raise SystemExit(f"Missing {name}. Run python -m pip install -r production/requirements.txt")
        print(name, current, "" if current==target else f"(reference version {target})")
    for exe in ("ffmpeg", "ffprobe"):
        path = shutil.which(exe)
        require(path,f"Put {exe} on PATH.")
        print(subprocess.check_output([path,"-version"],text=True).splitlines()[0])
    encoders = subprocess.check_output(["ffmpeg","-hide_banner","-encoders"],text=True)
    require("libx264" in encoders and " aac " in encoders, "FFmpeg needs both libx264 and AAC encoding.")
    print(subprocess.check_output([blender(),"--version"],text=True,env=environment()).splitlines()[0])
    import graphics, scipy, soundfile, pyloudnorm, fontTools, pathops
    for face in graphics.FACES:
        graphics.font(face,36)
    print("Title font",graphics.font("bold",36).path)

def shots():
    lines = ["# Nano camera shot list", "",
             "Blender frames start at 1. Both endpoints are included. Timecode uses minutes, seconds and frames at 30 fps.",
             "The table comes from the baked camera markers. Regenerate it after rebuilding the motion data with `python scripts/nano.py shots`.", ""]
    for n in episode_ids():
        details = COPY[n-1]
        cuts = metadata(n)["shots"]
        lines += [f"## {n:02d} · {details['title']}", "",
                  f"{len(cuts)} shots · {details['song']} · {details['bpm']} BPM", "",
                  "| Shot | Start MM:SS:FF | Blender frames | Camera cue |",
                  "| ---: | :--- | ---: | :--- |"]
        for i, ((start, label),(end,_)) in enumerate(zip(cuts,cuts[1:]+[[1800,""]]), 1):
            label = label.replace("|", r"\|")
            lines.append(f"| {i:02d} | 00:{start//30:02d}:{start%30:02d} | {start+1}–{end} | {label} |")
        lines.append("")
    path = ROOT / "references/shots.md"
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text("\n".join(lines),encoding="utf-8")
    print(path)

def preview(n, first, last, percent, samples, still):
    require(1 <= first <= last <= 1800, "Use frames 1 through 1800, inclusive.")
    require(1 <= percent <= 100 and samples>0, "Percent must be 1–100 and samples must be positive.")
    if not still:
        require(shutil.which("ffmpeg") and shutil.which("ffprobe"),"Put ffmpeg and ffprobe on PATH.")
    slug = f"{n:02d}-{first:04d}-{last:04d}"
    target = WORK / "proof" / slug
    args = ["--from-frame", first, "--through", last, "--percent", percent, "--samples", samples,
            "--folder", target, "--force"]
    if still:
        args.append("--still")
    blender_job(n, "render", *args)
    if still:
        image = target / f"f{first:04d}.png"
        require(image.is_file(),f"Missing {image}")
        print(image)
        return
    output = target.with_suffix(".mp4")
    python_job("export",n,"--first",first-1,"--last",last,"--preview","--plates",target,"--output",output)
    streams = json.loads(subprocess.check_output(["ffprobe","-v","error","-count_frames","-show_streams",
                         "-of","json",str(output)]))["streams"]
    tracks = {s["codec_type"]:s for s in streams}
    v, a = tracks["video"],tracks["audio"]
    require((v["codec_name"],v["width"],v["height"],int(v["nb_read_frames"]),v["avg_frame_rate"])==
            ("h264",720,1280,last-first+1,"30/1"),"Preview video mismatch.")
    require((a["codec_name"],int(a["sample_rate"]),a["channels"])==("aac",48000,2), "Preview audio mismatch.")
    print("Preview checked",output)

def timeline(n,first,last,plates):
    require(1 <= first <= last <= 1800, "Use frames 1 through 1800, inclusive.")
    prefix = f"{n:02d}-{first:04d}-{last:04d}"
    folder = plates.resolve() if plates else WORK/"frames"/str(n)
    require(folder.is_dir(),f"Missing {folder}. Supply the directory of clean f0001.png style plates.")
    destination = ROOT/"edits"/(prefix+".blend")
    destination.parent.mkdir(exist_ok=True)
    counter=1
    while destination.exists():
        counter+=1
        destination = ROOT/"edits"/(prefix+f"-v{counter}.blend")
    blender_job(n,"timeline",n,first,last,folder,destination)
    require(destination.is_file(), "Blender did not save the edit.")

def master(n, resume):
    scene = single("scenes", n, "blend")
    directory = WORK / "frames" / str(n)
    directory.mkdir(parents=True,exist_ok=True)
    stamp = directory / "source.sha256"
    identity = digest(scene)
    if any(directory.glob("f*.png")):
        require(resume, "Plates exist. Use --resume for this scene or move the frame directory aside.")
        require(stamp.is_file() and stamp.read_text().strip()==identity, "The scene or render source changed. Use a fresh frame directory.")
    stamp.write_text(identity+"\n")
    blender_job(n,"render","--percent",100,"--samples",48)
    require(all((directory/f"f{i:04d}.png").is_file() for i in range(1,1801)), "Missing full-resolution frames.")
    python_job("check_type",n,"--final","--step",1)
    report = json.loads((WORK/"logs"/f"checked-final{n}.json").read_bytes())
    if report["flags"]:
        print(f"Review {len(report['flags'])} text flags in .work/logs/checked-final{n}.json before posting.")
    python_job("export",n)
    python_job("verify",n)

def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    sub = cmd.add_subparsers(dest="task",required=True)
    doctor = sub.add_parser("doctor",help="Check the bundled files with standard Python.")
    doctor.add_argument("--tools",action="store_true",help="Also check Blender, the finishing packages and FFmpeg.")
    sub.add_parser("shots",help="Refresh the Markdown camera list.")
    edit = sub.add_parser("timeline",help="Create an editable Blender Video Sequencer project from PNGs and the Markdown screenplay.")
    edit.add_argument("episode",type=int,choices=range(1,6))
    edit.add_argument("--start",type=int,default=1)
    edit.add_argument("--end",type=int,default=1800)
    edit.add_argument("--plates",type=Path)
    check = sub.add_parser("check",help="Open packed scenes in Blender and verify the rig, lens, screen print and WAV.")
    check.add_argument("episode",nargs="?",type=int,choices=range(1,6))
    for mode, description in (("still","Render one clean PNG."),("preview","Render a titled excerpt with audio."),
                               ("master","Render, finish and verify one complete episode.")):
        q = sub.add_parser(mode,help=description)
        q.add_argument("episode",type=int,choices=range(1,6))
        if mode=="master":
            q.add_argument("--resume",action="store_true",help="Reuse matching frames generated by master.")
            continue
        q.add_argument("--percent",type=int,default=35 if mode=="still" else 20)
        q.add_argument("--samples",type=int,default=8 if mode=="still" else 4)
        if mode=="still":
            q.add_argument("--frame",type=int,default=1471)
        else:
            q.add_argument("--start",type=int,default=1)
            q.add_argument("--end",type=int,default=30)
    args = cmd.parse_args()
    if args.task=="doctor":
        audit_inputs()
        if args.tools:tools()
    elif args.task=="shots":
        shots()
    elif args.task=="check":
        for n in ([args.episode] if args.episode else episode_ids()):
            blender_job(n,"package_scene","--check")
    elif args.task=="still":
        preview(args.episode,args.frame,args.frame,args.percent,args.samples,True)
    elif args.task=="preview":
        preview(args.episode,args.start,args.end,args.percent,args.samples,False)
    elif args.task=="timeline":
        timeline(args.episode,args.start,args.end,args.plates)
    elif args.task=="master":
        tools()
        master(args.episode,args.resume)

if __name__ == "__main__":
    main()
