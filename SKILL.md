---
name: nano-marketing
description: Plan, recreate or adapt the ADORA Nano vertical robotics promos for AISLE Studio using the bundled Blender scenes, URDF, camera scripts, synthesized scores and edit tools. Use for one or more Nano shorts and creator handoffs.
---

# ADORA Nano marketing

Work from this file’s directory. Keep the project together. All commands in this guide run from that directory, including when the skill is read by path in another workspace.

1. Identify the requested output and episode in the [creator guide](README.md). A storyboard, a preview, a finished video and a reusable project have different completion criteria. A guide request can be satisfied with the instructions and a small verified example.
2. For a creative brief use [story and evidence](skills/nano-storyboard/SKILL.md). For a physical pose, camera or light use [Blender](skills/nano-blender/SKILL.md). For timing or audio use [music](skills/nano-music/SKILL.md). For overlays, exports and review use [finishing](skills/nano-finish/SKILL.md). Read only the relevant sections.
3. The printed robot name and screen title are **ADORA**. The secondary screen line spells **NANO**. Reserve **AISLE Studio** for software, editorial copy and closing cards. Preserve the distinction between animation, source recordings and challenge prompts.
4. Run `python scripts/nano.py doctor` to inventory the kit. For automated finishing add `--tools`. For the stock scene use `python scripts/nano.py check 1`. Change the number for other episodes.
5. Work in a copy or a fresh named take. Keep cameras, 17 joint angles, cube transforms, overlay anchors, evidence and score tied to the same edit. Rebuild after changing programmable motion. For hand-edited Blender cameras or joints use the manual finishing route or update the overlay data explicitly.
6. For an actual render, validate a short representative section before a long run. Deliver only the requested outputs. Identify the checks run, any unverified frames and any changed source claims. Posting is a separate action.

Use the [script guide](references/scripts.md) for the complete command reference and the [frame list](references/shots.md) to target cuts.
