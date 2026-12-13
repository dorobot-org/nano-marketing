---
name: nano-finish
description: Finish ADORA Nano Blender image sequences with tracked titles, Studio recordings, original music, cover art and H.264 delivery checks for vertical social videos.
---

# Nano edit and delivery

Work from the kit root, two levels above this folder. See [finishing](../../references/finish.md) and the [command reference](../../references/scripts.md).

1. Confirm the episode, scene revision, matching WAV, rendered plate range and intended output. Use `python scripts/nano.py doctor --tools` for the automatic route. For a Blender-only edit use the separate Sequencer project described in the guide.
2. For a fresh test run `python scripts/nano.py preview 1 --start 766 --end 795`. The wrapper takes inclusive Blender frames. The lower-level export uses a zero-based start and exclusive end. Keep these consistent for music and titles.
3. Update the corresponding edit function in `production/titles.py`. Test real moving frames, crop, text fit, contrast and the contact point of every label. Check the correct evidence dates or tick numbers before preserving any recorded result.
4. For an authorized full episode use `python scripts/nano.py master 1`. Existing full plates can go directly to `python production/export.py 1` followed by `python production/verify.py 1`. Match this number to the episode. Review the flags, decoded-frame sheet and audio report before calling a master ready.
5. Pair the numbered MP4, JPEG and post text. A post draft or a local playlist stays local. A sample preview proves only the section it contains.

Keep ADORA on the robot. Review the mobile frame with app controls in mind. Allow for different text widths when using the bundled portable fonts.
