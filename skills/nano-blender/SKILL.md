---
name: nano-blender
description: Build, edit, light or render the articulated ADORA Nano robot in Blender using the supplied URDF, visual STL geometry, axis-angle joints, cameras and five editable scenes.
---

# Nano in Blender

Run commands from the kit root, two levels above this folder. Read the [Blender walkthrough](../../references/blender.md) for UI work and [script guide](../../references/scripts.md) for scripted variants.

- To explore, open `scenes/01-codex-got-hands.blend` and scrub the markers. To check a packed scene run `python scripts/nano.py check 1`. For a print proof run `python scripts/nano.py still 1 --frame 1471` and inspect frame 391 for the deck.
- Preserve the URDF chain. An origin carries the rest pose, its child Empty rotates about the joint axis and the STL inherits that transform. Key the angle, in the limits of the URDF. Use metre units. The gripper pivots and the object handoff must agree.
- The black front wordmark and top title both read ADORA. Check each copy in episode 05. Keep the physical print object attached to its parent.
- For a programmed change update `production/epN.py`, with N replaced by the episode. Run `python scripts/rebuild.py 1 --name take-02` with the desired number and a new name. Add `--from-stl` to regenerate geometric caches. Work from the resulting `variants/take-02` for subsequent previews.
- Inspect the camera margins, hand contact, floor clearance and the first/last frame of each changed cut. Use a short preview to check motion blur and focus. The original pose checks compare against baked reference data and can flag deliberate manual edits.

Deliver the scene or frames requested and describe changes that affect tracked overlays or audio. The animation data is for rendering.
