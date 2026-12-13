# Music, captions and delivery

Use the same saved camera frames for either edit. The [practice project](../examples/grip-edit.blend) uses frames 766–795 and keeps the music at its original position. The [short MP4](../preview/grip-test.mp4) shows the automatic edit on those frames.

| Desired result | Method | Where to change the words |
| --- | --- | --- |
| Animated numbers, tracked labels and the original Studio recordings | Python compositor and FFmpeg | [production/titles.py](../production/titles.py) |
| A fully editable Blender title track and original music | Blender timeline builder | [storyboard.md](storyboard.md) or the generated Text strips |
| A new design from a manually changed rig | Blender Video Sequencer | New text strips, title timing and evidence layers |

## 1. Score the action

The [scores](../scores) folder contains five original PCM 24-bit stereo WAVs. Each has 2,880,000 samples per channel at 48 kHz. The same music is embedded in its numbered 3D project. A clean PNG sequence carries no audio, so add one matching WAV in the final edit. Using both the scene sound and a second WAV will double the music.

| Episode | Track | BPM | Frames per beat at 30 fps |
| --- | --- | ---: | ---: |
| 01 | Two Hands | 120 | 15 |
| 02 | Sun Patch | 100 | 18 |
| 03 | Night Vision | 140 | 12.8571 |
| 04 | Quarter Drop | 150 | 12 |
| 05 | One Tick | 128 | 14.0625 |

A beat at index `b` starts on Blender frame `1 + round(b × 1800 / BPM)`. Count the first beat as zero. At 140 or 128 BPM, calculate each beat from its absolute index to avoid accumulated rounding errors. A frame spans exactly 1,600 audio samples per channel. For frame 766, the sample offset is `765 × 1600 = 1,224,000`, or 25.5 seconds.

**Exercise** — Loop frames 751–855 in episode 01. Listen for the separate left and right closures at frames 766 and 811. The 45-frame delay equals three beats. Keep the contact cues on the visible finger movement even if a musical accent lands earlier.

The arrangement lives in [music.py](../production/music.py), with MIDI pitches, sixteenth-note patterns, percussion and transition cues. [synth.py](../production/synth.py) generates the sound, mixes the tracks and limits peaks. [score.py](../production/score.py) uses the rate of change of the 17 joint angles to shape servo effects. Each `MOVES` entry gives start seconds, end seconds and the zero-based index of a joint.

| Motion data index | Joint |
| --- | --- |
| 0–2 | Wheels |
| 3–4 | Head pan and tilt |
| 5–9, 10–14 | Left arm joints 1–5, then right arm joints 1–5 |
| 15, 16 | Left and right grippers |

To adjust a motor cue, change its time window in `MOVES`. For instance, the first left close uses `(25.44, 26.42, 15)`. Allow a short lead-in before the jaws touch. Change the arrangement function for your episode and run `python scripts/rebuild.py 1 --name mix-02`. Inspect `variants/mix-02/.work/logs/audio1.json` and `packed1.json`. The latter includes the maximum difference between the WAV and a Blender mixdown made without a neighbouring WAV.

If you replace a track, keep it exactly 60 seconds, confirm its usage permissions, align sample zero with frame 1 and update the packaging and mix checks. The supplied tracks have no narration. The final validator expects the numbered score.

## 2. Build an editable Blender timeline

Try the included practice images without doing any new rendering.

```bash
python scripts/nano.py timeline 1 --start 766 --end 795 --plates examples/grip
```

Open `edits/01-0766-0795.blend`. Repeating the command creates a versioned file so earlier edits remain available. The title **LEFT CLOSES.** comes from the 766–810 row in [storyboard.md](storyboard.md). You can change that column and rebuild the timeline, or select a strip in Blender and edit the text directly. A newly generated timeline reads Markdown again. Changes made inside an earlier .blend stay in that file.

For the full film, first render the clean sequence as described in [the Blender guide](blender.md). With the standard folder layout, run `python scripts/nano.py timeline 1`. For a custom folder use `--plates my-frames`. The folder needs `f0001.png` through `f1800.png`. The resulting project references those pictures. Keep its image folder, `inputs/fonts/` and `scores/` together when transferring it.

**To assemble the edit by hand in Blender**

1. Choose **File → New → Video Editing**. Set 1080 × 1920, 100%, square pixels, 30 fps and frames 1–1800 before importing media. Set the view transform to **Standard**, look **None**, exposure 0 and gamma 1. The rendered PNGs already include the 3D scene’s AgX look.
2. At frame 1, over the Sequencer, choose **Add → Image/Sequence**. Select only the numbered PNGs, in order, and add them as one sequence on channel 1. Verify the last image is visible at 1800.
3. Add the [sound strip](https://docs.blender.org/manual/en/latest/video_editing/edit/montage/strips/sound.html) on channel 2 at frame 1. Select the matching WAV. Set volume to 1 and enable the waveform. A 60-second sound finishes at the exclusive boundary 1801.
4. Add a [Text strip](https://docs.blender.org/manual/en/4.5/video_editing/edit/montage/strips/text.html) on channel 3. For the first card set start 1 and duration 120. Enter **GIVE CODEX** on line one and **TWO HANDS.** on line two. Choose the included Roboto Bold font, start near size 80, centre the title at X 0.464 and Y 0.836 and add a dark box. Duplicate the strip and follow the remaining script rows. The duration is `last − first + 1`.
5. To show evidence, place the original recorded picture or movie on a separate channel above the render. Keep the title channel above that insert. For seed 43, compare the recorded head and wrist images at tick 4,780. Show the observation label next to the crop. For case 022, use the wrist files in [assets/recordings](../assets/recordings).
6. Enable **Post Processing → Sequencer** in this editing scene. Under **Output** choose **FFmpeg Video**, container **MPEG-4**, video **H.264**, audio **AAC**, stereo, 48 kHz, 256 kb/s. Set a writable output prefix and choose **Render → Render Animation**. See [Blender’s video formats](https://docs.blender.org/manual/en/4.5/files/media/video_formats.html).
7. If producing an excerpt, keep the full WAV at 1. Place the first image at its original frame and restrict the render start and end to that range. This preserves sample alignment.

The Blender route produces a straightforward title track. The recorded crops, effects, scales and measurements in the richer edit are implemented in Python.

## 3. Reproduce the automatic edit

From the kit root, `python scripts/nano.py master 1` renders clean frames, checks text, composites the edit and verifies the resulting file. For a completed set of full-size plates in `.work/frames/1/`, run only these steps.

```bash
python production/check_type.py 1 --final --step 1
python production/export.py 1
python production/verify.py 1
```

The output is `masters/01-codex-got-hands.mp4`. To try a different hook, edit `hands` in [titles.py](../production/titles.py). The vertical bar in `GIVE CODEX|TWO HANDS.` separates two lines. The other functions are `room`, `night`, `arcade` and `seed`. Test a caption without waiting for another 3D render by reusing the small practice sequence.

```bash
python production/export.py 1 --first 765 --last 795 --plates examples/grip --preview --output .work/proof/left-grip.mp4
```

The lower-level editor reads frames **765 up to 795, excluding 795** in zero-based coordinates. They correspond to Blender frames **766 through 795 inclusive**. The preview is encoded at 720 × 1280. The master uses H.264 High, CRF 16, 4:2:0, BT.709, 30 fps, a 20 Mb/s maximum rate and fast start. It adds stereo AAC at 256 kb/s. Changing the crop, camera or joint animation may shift labels. Regenerate the related motion data before using tracked graphics.

## 4. Review before sharing

- **Picture** — Watch the first three seconds muted. Confirm that the viewer can name the task. Review the exact contact and release frames, check the last cut against the first and confirm ADORA stays attached to the chassis.
- **Text** — On a 1080 × 1920 canvas aim to keep important copy around X 72–935 and Y 154–1477 measured from the top left. This is a conservative design guide for this series. Check a phone preview with the target app controls visible. Inspect the warnings in `.work/logs/checked-final1.json`, especially when changing fonts.
- **Motion** — Read `.work/logs/final1.json` and open `.work/proof/final1.jpg`. The automatic check decodes each frame, examines timestamps, cut keyframes, long holds and unusual jumps. Watch any flagged run in context.
- **Sound** — The reference export aims for −16 to −12 LUFS integrated and ≤ −1 dBTP. Check both ears, loudness and score alignment. The checks in `verify.py` apply to the automatic MP4 profile. A manually encoded timeline may choose different keyframes or metadata.
- **Claims** — Match the recorded result with [the evidence notes](../production/references.md). Never imply a hardware test from the rendered footage. Match the episode with its [cover](../stills) and [post text](../captions.md).

## 5. Generate replacement covers and a local player

The supplied JPEGs are ready to use. To create new ones for the complete series, run the following in a working copy. The dedicated cover cameras use a higher sample count. The commands replace the matching covers, lineup and caption file in that copy.

```bash
for episode in 1 2 3 4 5
do
  bash production/stage.sh cover "$episode"
done
python production/covers.py
python production/publish.py
```

Update `HOOKS` in [covers.py](../production/covers.py) and `COPY` in [publish.py](../production/publish.py) when changing the campaign. The player expects the five matching videos under `masters/`. Open the resulting `index.html` locally. This step writes files only.
