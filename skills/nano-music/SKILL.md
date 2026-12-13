---
name: nano-music
description: Recreate or retime the five original ADORA Nano scores, synthesize motion-linked servo sounds, align the WAV to Blender and check the embedded mix.
---

# Nano music and timing

Use the kit root two levels above this folder. Follow the [music and edit guide](../../references/finish.md) for tempo, channel mapping and mix checks.

- For the supplied edits use the matching numbered WAV or the single packed channel in the Blender scene. Set frame 1 as the first sample. One picture spans 1,600 audio samples per channel.
- Build beat markers from the absolute beat number using `1 + round(beat * 1800 / bpm)` at 30 fps. Preserve fractional timing at 128 and 140 BPM. Use contact frames to tune short effects.
- Edit arrangements in `production/music.py`, synthesis in `production/synth.py` and motion cue windows in `production/score.py`. Match the window to the correct index in `assets/motionN.json`. Changing only the soundtrack file leaves the original audio packed inside an existing scene.
- To regenerate the score and embed it without replacing the supplied files, build a named take with `python scripts/rebuild.py 1 --name mix-02`. Review `variants/mix-02/.work/logs/audio1.json` and `packed1.json`. For a WAV-only request, use `python production/score.py 1` in an editable copy.
- Verify the 60-second stereo score at 48 kHz, sample alignment, peaks and release cues. In a full MP4 check the encoded AAC, including correlation with the source track. Identify any new external music and its usage constraints.
