#!/usr/bin/env python3
"""Build one new, isolated Nano project using the kit's current production scripts."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from nano import ROOT, blender, require

def rebuild(n, label, raw):
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{0,47}", label), "Use lowercase letters, digits and hyphens in --name.")
    dest = ROOT / "variants" / label
    require(not dest.exists(), f"{dest} already exists. Choose a fresh --name to keep previous edits intact.")
    binary = blender()
    dest.mkdir(parents=True)
    for part in ("production","inputs","assets/recordings") + (() if raw else ("assets/nano",)):
        shutil.copytree(ROOT / part,dest / part,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.bak", ".DS_Store"))
    for part in ("scripts", "scenes", "scores", ".work/logs", ".work/config", ".work/scripts",
                 ".work/tmp", ".work/proof", ".work/raw", ".work/delivery/scenes"):
        (dest / part).mkdir(exist_ok=True,parents=True)
    shutil.copy2(ROOT/"scripts/nano.py",dest/"scripts/nano.py")
    (dest/"references").mkdir(exist_ok=True)
    shutil.copy2(ROOT/"references/storyboard.md",dest/"references/storyboard.md")
    (dest/"variant.json").write_text(json.dumps(dict(episode=n,from_stl=raw),indent=2)+"\n")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1",
               VECLIB_MAXIMUM_THREADS="1", BLENDER_USER_CONFIG=str(dest/".work/config"),
               BLENDER_USER_SCRIPTS=str(dest/".work/scripts"), BLENDER=binary)
    env.update({var:str(dest/".work/tmp") for var in ("TMPDIR","TEMP","TMP")})
    def run(key, *args):
        logfile = dest / ".work/logs" / (key + ".log")
        print(f"{key}  {logfile.relative_to(ROOT)}", flush=True)
        with logfile.open("w",encoding="utf-8") as log:
            p = subprocess.run(list(map(str,args)),cwd=dest,env=env,stdout=log,stderr=subprocess.STDOUT)
        if p.returncode:
            tail = logfile.read_text(encoding="utf-8",errors="replace").splitlines()[-26:]
            raise SystemExit("\n".join(tail)+f"\n{key} failed. Check {logfile}.")
    def py(module, *args):
        run(module,sys.executable,"production/"+module+".py",*args)
    def blend(key, source, script, *args):
        inputs = () if source is None else (source,)
        run(key,binary,"-b","--factory-startup",*inputs,"--python-exit-code","1",
            "--python","production/"+script+".py","--",*args)
    if raw:
        py("prepare_mesh")
        py("decal_type")
    # Blender derives the VSE strip path from the open file. Keep the source
    # one level below this take so it records //../scores even when packed.
    blend("build",None,"build",n,"--save","--output-dir","scenes")
    raw_scene, = (dest/"scenes").glob("*.blend")
    py("validate",n)
    py("camera_clearance",n)
    py("telemetry",n)
    py("score",n)
    blend("pack",raw_scene,"package_scene")
    packed = dest/".work/delivery/scenes"/raw_scene.name
    blend("check-mix",packed,"package_scene","--check","--mixdown")
    py("mixcheck",n)
    final = dest/"scenes"/packed.name
    raw_scene.replace(dest/".work/raw"/raw_scene.name)
    packed.replace(final)
    run("doctor",sys.executable,"scripts/nano.py","doctor")
    run("shots",sys.executable,"scripts/nano.py","shots")
    print("Packed and checked", final)
    print("For this take run the preview and master commands from",dest)

if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("episode",type=int,choices=range(1,6))
    p.add_argument("--name",required=True,help="New folder name inside variants.")
    p.add_argument("--from-stl",action="store_true",help="Regenerate prepared CAD and lettering from the supplied original files.")
    args=p.parse_args()
    rebuild(args.episode,args.name,args.from_stl)
