# Nano production notes

## Sources in this kit

The original AISLE Studio source paths below correspond to the local [inputs](../inputs) folder. This kit contains the URDF, visual and collision STL files, the recorded inserts, selected result reports and precomputed camera extracts. The full 50-case R3 archive is separate. The script [evidence.py](evidence.py) is for an optional audit using a full Studio checkout. The usual rebuild uses [assets/recordings](../assets/recordings) directly.

## Robot and animation

The model comes from `aisle-studio/data/adora_nano/adora_nano.urdf` and its 28 visual STLs. The SHA-256 of the XML used for animation is `a03319b78dcf338cbd64bed7bdc2062066af6f8a189cdb2cb67f9ba1e9b6b627`. The original package credits DoraCN/AdoraNano and carries its CAD provenance. Each copy in Blender has 1,341,573 CAD triangles plus optical details. The front of the robot reads ADORA. The top screen carries ADORA and the NANO model name. Both marks are objects in the 3D scene, including all three robots in the final episode. AISLE Studio appears in the edit and in the software captures. The simulated head and two wrist cameras inspired the inset views.

The URDF defines the parent chain, axes, rest transforms and limits. `cinema.py` builds the assembly. `blocking.py` supplies metric inverse kinematics and release trajectories. `motion.py` writes the animated transforms, camera lens, focus and shot markers. The creative staging uses different sets and timing from the recorded trials. Robot angles and camera tracks are animation data for these films.

## What came from Studio

All paths below are relative to the original AISLE Studio project. The two evidence collections are under `docs/product/aisle-studio/environment`.

- **01 · Codex Got Hands.** The two-handed mint-and-white transfer is a Blender challenge. The elbow, gripper and spacing readouts follow the 3D rig. The goal shown is an invitation to build a controller. The product workflow uses Studio Agent, the local Codex and Claude Code sign-ins, and the Evidence view.
- **02 · My Room Has Physics.** `media/beginner-walkthrough.mp4` and `media/beginner-walkthrough.json` supply the UI footage and passing reference simulation of 6,988 physics ticks. The scene uses a six-metre square room, a 1.40 × 0.80 metre table, a tabletop 57.4 cm above the floor and a 4 cm cube. The fingertip distance is derived from the animated mesh.
- **03 · The Invisible Table.** `experiment-verification/nano-dim-oak` contains the seed 43 comparison, head image and right-wrist image. The original controller picked up red and timed out at 6,678 ticks. At tick 4,780 the oak pixel median measured 78 against a threshold of 88. The revision retried in lower light and verified the horizontal edge in both views. It estimated height at 54.1 cm and distance at 48.3 cm. The cube settled 87.3 mm inside the edge and held tabletop contact for the last 100 ticks. The Claude Code line is a suggested debugging prompt.
- **04 · RGB Speedrun.** `media/nano-three-cubes-3x.mp4` and `media/nano-three-cubes.json` record a Codex controller. The ordered red, green and blue placements passed. Wheel support held across all 33,462 ticks. The animation maps the recorded landing positions into the arcade set. The 60-second edit compresses the original run.
- **05 · Works on My Seed.** `skill-qualification/nano/release-3` contains the recorded 50-layout qualification of a frozen controller. The pass count was 46, with cases 022, 025, 040 and 049 failing. This score applies to the archived R3 controller alone. In 022, the green cube centre settled 26.2403 mm inside the edge. The required clearance exceeded 35 mm. The rounded gap to the threshold is 8.8 mm. The wrist views come from ticks 20,182 and 20,422. The arm movement between these views uses recorded joint targets corrected to the two encoder observations. Case 025 lost wheel support for one tick out of 24,304.

The archive check in `evidence.py` verifies the Nano hash, the three-cube capture, the two recorded low-light images and the release archive against their source digests. The actual simulation runs took place before this video production. The series uses animation to tell their stories. It makes no hardware-performance claim.

## Music and typography

The five soundtracks use original synthesized drums, pitched parts, transitions and servo cues. The tonal and rhythmic arrangements live in `music.py`. The synthesis and mastering code lives in `synth.py`. `score.py` also reads joint motion and shot timings. There is no voice-over or third-party song recording.

The lettering on the physical robot and sets uses two renamed Roboto subsets with overlapping contours removed for 3D rendering. The [lettering license](licenses/Roboto-OFL.txt) is included. The reference edit uses macOS system fonts. The portable edit uses the included Roboto and Roboto Mono files in [inputs/fonts](../inputs/fonts).

## Checks

- The 3D build evaluates the 17 movable angles in each Nano assembly. The scene check reads every front and top wordmark and checks that the robot has the ADORA name. The full series contains 144 camera shots.
- The packaged scenes are reopened and their primary joint and camera curves checked against the 1,800 animation samples per film. The audio is mixed from each packed scene in isolation and compared with the WAV.
- The finishing checks examine text bounds and contrast. The export check decodes every video frame, validates continuous timestamps, checks MP4 track metadata and compares the AAC audio with its source. It also measures integrated loudness and true peak and creates a contact sheet for review.
