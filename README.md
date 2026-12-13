# ADORA Nano · Blender creator kit

Make a one-minute robotics promo for developers who use Codex or Claude Code. The kit includes five editable 3D scenes, the Nano URDF and CAD, original music, recorded Studio examples, shot lists, captions, cover artwork and reproducible production code.

![Five episode covers](preview/lineup.jpg)

**Brand placement** — The black print on the robot reads **ADORA**. Its top screen reads **ADORA** with **NANO** beneath it. Use **AISLE Studio** on software screens, in captions and on the end card. Compare the [front and deck reference](preview/ADORA.jpg).

## Start in Blender

Extract the complete kit to a writable folder. For a one-second practice edit, open [examples/grip-edit.blend](examples/grip-edit.blend). Select the title on channel 3 and change **LEFT CLOSES.** Then press Space. For the actual 3D scene, follow these steps.

1. Use Blender 4.5 LTS for the closest match. The reference version is 4.5.3.
2. Open [01-codex-got-hands.blend](scenes/01-codex-got-hands.blend). Save a working copy in a separate folder. Press Space to hear the score. Choose **View → Cameras → Active Camera** if the camera view is hidden.
3. Enter frame **1471** in the current-frame box and choose **Render → Render Image**. Compare [the test frame](preview/frame-1471.png). Try **391** for the top screen and **766–795** for the left gripper.
4. Read [the illustrated Blender walkthrough](references/blender.md) to change a joint, light, shot or camera. Use [the timed screenplay](references/storyboard.md) to follow the edit and [the 144 camera cues](references/shots.md) to find individual cuts.
5. Choose [the finishing method](references/finish.md). The supplied 3D files render clean pictures. The automated edit adds moving labels, measurements and recorded inserts. The editable Blender timeline gives you simpler titles and the same music.

The clean 3D scene opens with its geometry, lettering and score packed inside the file. The automatic edit uses the rest of this folder. The kit includes a [one-second example with music](preview/grip-test.mp4). Full-length social MP4s are generated when you render the episodes.

## Choose a story

| Episode and editable scene | Developer challenge | Score | Cover |
| --- | --- | --- | --- |
| [01 · Codex Got Hands](scenes/01-codex-got-hands.blend) | Coordinate two grippers and two cubes | Two Hands · 120 BPM | [01](stills/01-codex-got-hands.jpg) |
| [02 · My Room Has Physics](scenes/02-my-room-has-physics.blend) | Turn a room photo into a simulation | Sun Patch · 100 BPM | [02](stills/02-my-room-has-physics.jpg) |
| [03 · The Invisible Table](scenes/03-the-invisible-table.blend) | Debug a dim table edge with two camera views | Night Vision · 140 BPM | [03](stills/03-the-invisible-table.jpg) |
| [04 · RGB Speedrun](scenes/04-rgb-speedrun.blend) | Place red, green and blue in order | Quarter Drop · 150 BPM | [04](stills/04-rgb-speedrun.jpg) |
| [05 · Works on My Seed](scenes/05-works-on-my-seed.blend) | Find the 8.8 mm failure in a 50-layout evaluation | One Tick · 128 BPM | [05](stills/05-works-on-my-seed.jpg) |

Each episode runs 1,800 frames at 30 fps, 1080 × 1920, with a 48 kHz stereo score. [Social captions](captions.md) match the numbered covers. See [the evidence notes](production/references.md) before describing a result. Episode 01 is an animated challenge. Episodes 02–05 combine choreography with archived simulation evidence.

## Reproduce the edit from a terminal

Follow [setup and commands](references/scripts.md) to configure Python 3.12, Blender, FFmpeg and ffprobe. From the extracted `nano-marketing` folder, try this first.

```bash
python scripts/nano.py doctor --tools
python scripts/nano.py check 1
python scripts/nano.py preview 1 --start 766 --end 795 --percent 15 --samples 3
```

The included MP4 example uses the portable Roboto fonts. To match its lettering on macOS, run `export NANO_FONTS=portable` before the preview. Open `.work/proof/01-0766-0795.mp4`. The left jaw should close on the mint cube while the displayed angle climbs. Preview frames are intentionally inexpensive. To produce the full 60-second automatic edit, run `python scripts/nano.py master 1`. Review `masters/01-codex-got-hands.mp4` and the [delivery checks](references/finish.md).

To regenerate everything from the URDF and raw visual meshes, use `python scripts/rebuild.py 1 --name first-take --from-stl`. It creates a separate project under `variants/first-take/`. Run the preview from that folder to see the rebuilt take.

## Work with an agent

Give Codex or Claude Code the whole project. Ask it to read [SKILL.md](SKILL.md) and the relevant specialist guide. The skills are local Markdown files. They require no changes to an agent’s global settings.

| Skill | Use it for |
| --- | --- |
| [nano-marketing](SKILL.md) | Choosing and coordinating the full workflow |
| [nano-storyboard](skills/nano-storyboard/SKILL.md) | Hooks, simulated results, shot timing and calls to action |
| [nano-blender](skills/nano-blender/SKILL.md) | URDF, rig, posing, lighting and Cycles rendering |
| [nano-music](skills/nano-music/SKILL.md) | Score generation, servo effects and synchronization |
| [nano-finish](skills/nano-finish/SKILL.md) | Tracked graphics, editable Blender titles and MP4 checks |

Example request for another creator to copy

> Read nano-marketing/SKILL.md and the Blender and finishing guides. Work in a copy of episode 01. Keep ADORA on the robot and AISLE Studio on the end card. Change the opening caption to “CAN TWO GRIPPERS SYNC?” and make a two-second preview of frames 1–60 with the original music. Show me the output path and the checks you ran. Leave the full render for later.

## Hand off a project

Keep `assets/`, `inputs/`, `production/`, `scripts/`, `scenes/` and `scores/` together with the documentation. For a checked ZIP of this teaching kit run `python scripts/package.py`. It omits working folders, private environments, generated variants and masters. Share a named take separately if you want collaborators to continue your custom edit. [The script guide](references/scripts.md) explains which files to keep.

The [model provenance](inputs/data/adora_nano/provenance.json) identifies the CAD revision. The [font license](production/licenses/Roboto-OFL.txt) accompanies the Roboto files. Keep source credits with any shared copy and confirm permissions for your intended distribution.
