#!/usr/bin/env python3
"""Create and verify a portable creator kit. Keep per-user and render directories out of the ZIP."""
import argparse
import hashlib
from pathlib import Path
import zipfile
from nano import ROOT, audit_inputs, require

DIST = ROOT / "dist"
NAME = "nano-marketing"
ZIP = DIST / (NAME + ".zip")
SUMS = "SHA256SUMS.txt"
FILES = ["README.md","SKILL.md","captions.md"]
DIRS = ["agents","assets","inputs","examples","preview","production","references",
        "scenes","scores","scripts","skills","stills"]
SUFFIXES = {".py",".sh",".html",".md",".yaml",".txt",".npz",".json",".jpg",".png",".mp4",
            ".blend",".ttf",".xml",".stl",".urdf",".wav"}
STORED = {".jpg",".mp4",".png",".blend"}

def sha(stream):
    result = hashlib.sha256()
    for chunk in iter(lambda:stream.read(2**20),b""):
        result.update(chunk)
    return result.hexdigest()

def collect():
    files = [ROOT / p for p in FILES]
    for folder in DIRS:
        base = ROOT / folder
        require(base.is_dir() and not base.is_symlink(),f"Missing or linked {base}")
        for path in sorted(base.rglob("*")):
            if any(x.startswith(".") or x=="__pycache__" for x in path.relative_to(ROOT).parts):
                continue
            if path.suffix.lower() in SUFFIXES and path.is_file():
                files.append(path)
    for p in files:
        require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT),f"Check {p}")
    return sorted(files)

def verify(directory=ROOT):
    manifest = directory / SUMS
    require(manifest.exists(),f"Missing {SUMS}. Run the packager once or use the complete extracted ZIP.")
    count = 0
    for entry in manifest.read_text(encoding="utf-8").splitlines():
        expected, name = entry.split("  ",1)
        p = directory/name
        require(p.resolve().is_relative_to(directory) and p.is_file(),f"Missing or invalid path {name}")
        with p.open("rb") as src:
            require(sha(src)==expected, f"Checksum mismatch in {name}")
        count += 1
    require(count>0,"The manifest has no entries.")
    print("Verified",count,"files from",manifest.name)

def create():
    audit_inputs()
    paths = collect()
    digests = {}
    for p in paths:
        with p.open("rb") as source:
            digests[p.relative_to(ROOT).as_posix()] = sha(source)
    manifest = "".join(f"{value}  {name}\n" for name,value in digests.items())
    DIST.mkdir(exist_ok=True)
    temp = DIST/(NAME+".partial.zip")
    with zipfile.ZipFile(temp,"w",allowZip64=True,compression=zipfile.ZIP_DEFLATED,compresslevel=4) as archive:
        for path in paths:
            target = NAME+"/"+path.relative_to(ROOT).as_posix()
            method = zipfile.ZIP_STORED if path.suffix in STORED else zipfile.ZIP_DEFLATED
            archive.write(path,arcname=target,compress_type=method,compresslevel=4)
        archive.writestr(NAME+"/"+SUMS,manifest)
    with zipfile.ZipFile(temp) as archive:
        require(len(archive.infolist())==len(digests)+1,"Unexpected file count.")
        require(archive.read(NAME+"/"+SUMS).decode("utf-8")==manifest,"Manifest differs.")
        for name,value in digests.items():
            with archive.open(NAME+"/"+name) as stream:
                require(sha(stream)==value, f"Archive data differs from {name}.")
    temp.replace(ZIP)
    (ROOT/SUMS).write_text(manifest,encoding="utf-8")
    with ZIP.open("rb") as stream:
        checksum=sha(stream)
    (DIST/(ZIP.name+".sha256")).write_text(f"{checksum}  {ZIP.name}\n",encoding="utf-8")
    print("Verified",ZIP, len(paths),"project files plus manifest",round(ZIP.stat().st_size/1e6,2),"MB")

if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify",action="store_true",help="Verify an extracted folder against its saved SHA-256 list.")
    if parser.parse_args().verify:
        verify()
    else:
        create()
