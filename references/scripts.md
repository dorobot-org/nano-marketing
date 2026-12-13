# Run the Nano kit from a terminal

The numbered `.blend` projects and [practice edit](../examples/grip-edit.blend) can be opened directly in Blender. The steps below add the programmatic rebuild, tracked overlays, synthetic music and verification. The production code runs locally. No agent account, Studio checkout, simulation service or Blender URDF add-on is needed for the included episodes.

## 1. Prepare a workstation

Use Blender 4.5 LTS, Python 3.12, FFmpeg with libx264 and AAC, and ffprobe. The reference host used Blender 4.5.3 and Python 3.12.13 on macOS. Obtain Blender from [Blender releases](https://www.blender.org/releases/) and FFmpeg from [FFmpeg downloads](https://ffmpeg.org/download.html). The kit contains the model, music, media and code. The applications run from your own installation.

Extract the whole folder first. The examples assume a terminal opened in `nano-marketing`. Use ordinary Python for the wrapper and finishing scripts. Only Blender’s embedded Python can import `bpy`.

**macOS or Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r production/requirements.txt
python scripts/nano.py doctor --tools
```

The launcher looks for `blender` on PATH and for the usual macOS application. To specify a different executable, set the variable in your current shell before running the doctor.

```bash
export BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
$env:BLENDER = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
.\.venv\Scripts\python.exe -m pip install -r production\requirements.txt
.\.venv\Scripts\python.exe scripts\nano.py doctor --tools
```

Use the installed path on your computer. Put `ffmpeg` and `ffprobe` on PATH. Substitute `.\.venv\Scripts\python.exe` for `python` in the examples when using an inactive PowerShell environment. The main Python commands do not require Bash. The optional `production/stage.sh` commands are intended for a Bash shell.

**What the first check means**

- `python scripts/nano.py doctor` checks the local model, mesh references, prepared arrays, screenplay frame ranges, shot timing, WAV headers and matching episode names with standard Python.
- `python scripts/nano.py doctor --tools` also imports the finishing packages, finds the encoders, opens every title font family and reports installed versions. The pinned reference dependencies are in [requirements.txt](../production/requirements.txt).
- `python scripts/nano.py check` launches Blender once per packed scene. It checks frame count, camera curves, the primary joint curves, all robot print objects, embedded audio hashes and marker positions. Pass a number such as `check 1` for a single scene. The reference scene check writes `.work/logs/scene1.json`. The isolated mix check during rebuild writes a separate `.work/logs/packed1.json`.

For a low-load CPU test, set `NANO_DEVICE=CPU` and `NANO_THREADS=2` in the current shell. The default tries Metal, OptiX, CUDA, HIP or oneAPI when available and falls back to CPU. An explicitly selected unavailable backend reports an error. Use `NANO_FONTS=portable` to force the bundled Roboto fonts on any host. The default uses supported system font collections on Mac and falls back to Roboto elsewhere. Recheck text fit on a new host.

## 2. Inspect one episode, then a short section

```bash
python scripts/nano.py check 1
python scripts/nano.py still 1 --frame 1471
python scripts/nano.py still 1 --frame 391
python scripts/nano.py preview 1 --start 766 --end 795 --percent 15 --samples 3
```

The stills live under `.work/proof/01-1471-1471/` and `.work/proof/01-0391-0391/`. A preview rerenders the requested section into its own folder, then writes `.work/proof/01-0766-0795.mp4`. Its source is the actual animated Blender scene. The final scale of the test MP4 is 720 × 1280. A preview uses fewer samples and scales the pictures. It is for timing and readability.

To try the timeline builder on the supplied 30 PNGs immediately, run this command.

```bash
python scripts/nano.py timeline 1 --start 766 --end 795 --plates examples/grip
```

Open `edits/01-0766-0795.blend`. The score starts at frame 1 and the visible edit covers 766–795. See [the finishing lesson](finish.md). To preview both closing motions and the lift, choose `--start 766 --end 900` for a 4.5-second run.

## 3. Change the pose and rebuild in isolation

The project has two editing paths. For a hand edit save a new .blend and render its PNGs from Blender. For tracked labels and synchronized motor effects, edit [the episode source](../production/ep1.py) in your working copy and generate a new take.

```bash
python scripts/rebuild.py 1 --name take-01 --from-stl
cd variants/take-01
python scripts/nano.py check 1
python scripts/nano.py preview 1 --start 766 --end 795
```

The name must be new, lowercase and use letters, digits or hyphens. Existing take directories are preserved. A take includes its own production code, inputs, prepared geometry, motion data, WAV, packed scene, script and matching cue sheet. Run preview and master commands inside the take to use its edited motion. Keep the original project for work on other episodes.

For another experiment return to the kit root, edit the relevant source and run `python scripts/rebuild.py 1 --name take-02`. Omitting `--from-stl` uses the supplied prepared CAD and lettering. Include it whenever changing the source meshes or lettering. The importer expects this Nano revision’s visual mesh scale, origins and link names. A different robot needs a new motion and material mapping.

| Rebuild step | File or result | When to change it |
| --- | --- | --- |
| CAD and type | `production/prepare_mesh.py`, `decal_type.py` → `assets/nano/` | Geometry, CAD surface groups, 3D lettering |
| Scene setup | `cinema.py`, `sets.py`, `loft.py` | Markings, materials, room layout, optics and lighting |
| Motion | `blocking.py`, `motion.py`, `ep1.py` through `ep5.py` | Joint motion, payload handoff, camera targets and cuts |
| Validation | `validate.py`, `camera_clearance.py`, `telemetry.py` | Joint limits, camera bounds, fingertip clearance |
| Timing data | `assets/motionN.json`, `assets/clearanceN.npz` | Regenerate after a programmed motion change |
| Music | `music.py`, `synth.py`, `score.py` | Instrument patterns, arrangement, joint sound windows |
| Packed audio | `package_scene.py`, `mixcheck.py` | Embed and compare the new score |
| Editable video | `production/timeline.py`, `cues.py`, `references/storyboard.md` | Editable static text strips in Blender |
| Automatic edit | `graphics.py`, `titles.py`, `export.py` | Tracked captions, recordings, graphics and H.264 |
| Review and social copy | `check_type.py`, `verify.py`, `poster_camera.py`, `covers.py`, `publish.py` | Legibility, encoding, covers and local player |

The raw pre-pack file is kept in the take’s `.work/raw/`. The user-facing scene is in `scenes/`. Each run logs its stages in `.work/logs/`. If a take stops, inspect the named log and correct the cause before generating a fresh take. Keep custom code changes in the project used as the source for the next build.

## 4. Render a full episode

Use the current project or the chosen take. A 1080 × 1920 RGB stream at 1,800 frames has about 11.2 GB of uncompressed pixel data. PNG sizes vary. Reserve space for the pictures, your working copies and the final movie. Test a few representative frames on your own machine to estimate render time.

```bash
python scripts/nano.py master 1
```

The command uses Cycles at 48 samples and 100% resolution. It renders clean PNGs to `.work/frames/1/f0001.png` through `f1800.png`, checks every frame’s labels, encodes the edit and verifies the movie. It writes the numbered MP4 under `masters/`. Review any text or motion warnings even if export succeeded. A later run replaces the numbered MP4.

If interrupted, run `python scripts/nano.py master 1 --resume`. The launcher checks its saved scene digest before reusing pictures. Move the old frame directory aside before rendering a changed scene, a different lighting setup or a new resolution. If only a caption changed, re-run the finishing commands on the existing PNGs. For all five episodes in the original project, change the last argument from 1 to 2, 3, 4 and 5.

For a manual render sequence you can finish an existing folder directly.

```bash
python production/export.py 1 --plates my-frames
python production/verify.py 1
```

The full compositor expects 1080 × 1920 PNGs named `f0001.png` to `f1800.png` and matching motion. For the editable title version run `python scripts/nano.py timeline 1 --plates my-frames` and render from its Blender project. More details are in [finishing](finish.md).

## 5. Advanced operations

These commands are optional. Run the low-level builds in an editable copy. `build` rewrites the episode motion file, `--save` also writes a new scene, and `score.py` rewrites the WAV. Repacking is necessary if the embedded music changed.

```bash
bash production/stage.sh build 1 --frames shots --percent 20 --samples 4
python production/preview.py 1 shots --draft
python production/validate.py 1
python production/camera_clearance.py 1
python production/telemetry.py 1
python scripts/nano.py shots
```

The draft contact sheet in `.work/proof/cut1.jpg` uses one representative sample per shot. The camera report measures the closest camera-centre distance to the modelled floor and table bounds. Inspect flagged frames in Blender. It is a limited geometric check.

| Tool | Numbering |
| --- | --- |
| Blender, `nano.py` and `stage.sh render` | One-based, both endpoints included. Frame 766 is 25.5 s. |
| `production/export.py` | Zero-based, last endpoint excluded. `--first 765 --last 795` exports 30 frames. |
| `motionN.json` and internal proof stills from `build --frames` | Zero-based indices. A shot beginning at 765 starts at Blender frame 766. |
| `build --frames 13,49` | Times in seconds. These are Blender frames 391 and 1471. |

For lossless storage of a full set of PNGs, `python production/plate_cache.py pack 1` writes a verified cache under `.work/plates/`. Use `verify 1` to recheck it and `restore 1 --first 766 --last 795 --target restored` to recover a range. Keep its companion hashes and JSON.

The optional [archive audit](../production/evidence.py) requires the complete upstream Studio evidence archive. Set `AISLE_STUDIO_SOURCE` to that full checkout for this audit alone. The kit has the two recorded videos, selected images and reports, and the precomputed wrist observations needed to recreate the given edits. The imported CAD’s [upstream notes](../inputs/data/adora_nano/README.md) also describe Studio development tools outside this kit. None of those extra tools are used in the film rebuild.

## 6. Move the kit to a second computer

```bash
python scripts/package.py
```

The ZIP is `dist/nano-marketing.zip`. A SHA-256 file sits beside it. The archive contains the standard teaching project, reference material, examples, all skills and production code. It excludes `.work/`, `.venv/`, `variants/`, `edits/`, `masters/` and the archive itself. Inspect any custom files you have added to the included source folders before sharing.

On the receiving computer extract the ZIP and run the following before making edits.

```bash
python scripts/package.py --verify
python scripts/nano.py doctor
```

For a customized take transfer that take’s complete folder. If it includes an editable Sequencer project, also copy its referenced image sequence. In Blender use **File → External Data → Report Missing Files** to check relocated media. A packed 3D scene alone is sufficient for camera playback, but the tracked compositor needs the matching assets, score and code.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `No module named bpy` | Run the launcher from normal Python. It invokes Blender for the Blender-only steps. |
| No Blender executable | Set `BLENDER` to the executable, including the filename. |
| Preview goes black or a referenced file is missing | Extract the full project. Check relative paths, frame names and whether the image strip covers the current frame. |
| No labels on the camera render | A clean camera PNG is expected. Open the timeline edit or run the compositor. |
| A label points beside the cube | The camera and motion file came from different edits. Rebuild them together or use a hand-positioned text strip. |
| Audio sounds doubled or late | Keep one WAV and align sample zero with frame 1. Confirm the preview range convention. |
| Old pictures reappear | Use a new plate directory after scene changes. The low-level renderer skips existing files unless explicitly forced. |
| Font lengths differ between systems | Use `NANO_FONTS=portable` consistently, then review the text report and a phone-sized preview. |
| Command stopped | Read the matching file under `.work/logs/`. The last lines usually identify the missing input or operator. |
