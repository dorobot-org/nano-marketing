# Animate ADORA Nano in Blender

This exercise recreates episode 01 from the supplied 3D rig. Start with a 30-frame gripper shot. After checking contact and focus, extend the same setup to the full 60 seconds. The other four episodes use the same joint hierarchy and output settings.

## 1. See the result before opening the rig

Open [the one-second MP4](../preview/grip-test.mp4). Then open [the editable practice timeline](../examples/grip-edit.blend) in Blender. Keep the example beside the other folders. This project references 30 small images, a font and the full score through relative paths.

1. Press Space. The timeline range is 766–795. Channel 1 shows the render, channel 2 plays the corresponding second of **Two Hands** and channel 3 carries the text.
2. Select the text strip **0766 LEFT CLOSES.** in the Sequencer. Press **N** over the Sequencer if the sidebar is hidden. In the strip settings replace the text with **MINT SECURED.** and adjust the size if needed.
3. Scrub the last few frames. The jaw should be closed before the shot ends. Use **File → Save As** to keep your experiment separate. Choose **Render → Render Animation** to export the range using the stored H.264 and AAC settings.
4. Compare with the two examples. The automatic edit uses the simulated angle and a moving scale. The Blender timeline uses a text strip that you can change by hand.

| Editable Blender title | Automatic tracked graphics |
| --- | --- |
| ![A Blender text strip over the gripper](../preview/timeline.png) | ![The edit tracks the gripper angle](../preview/tracked.png) |

The low-resolution practice images are intended for timing. For the finished film render the full 1080 × 1920 scene.

## 2. Open the 3D project

1. Use [Blender 4.5 LTS](https://www.blender.org/releases/4-5/). The files were built and checked with 4.5.3.
2. Open [scenes/01-codex-got-hands.blend](../scenes/01-codex-got-hands.blend). Save a copy as `my-take/01-codex-got-hands.blend` under your project root. Keep the filename if you plan to match the WAV automatically.
3. In **Layout**, use **Numpad 0** or **View → Cameras → Active Camera** for the portrait frame. The default solid viewport helps you scrub the dense CAD. Press **Z** and choose **Rendered** to judge the finish. Rendering a single frame with **F12** gives a more reliable lighting check.
4. Read the named markers along the [Timeline](https://docs.blender.org/manual/en/4.5/editors/timeline.html). Enter a frame number directly to jump to it. Use **Space** to play. If playback skips, scrub poses in Solid view and judge the actual speed from a rendered preview.
5. To inspect the embedded notes, change any editor to **Text Editor** and choose **00 READ ME**, **01 Shot list**, **02 adora_nano.urdf** or **03 Lettering · OFL** from its text menu. The scene contains real geometry, transform curves, animated lights, an animated camera and the WAV.

## 3. Check branding before animation

![ADORA print on the front and ADORA NANO on the deck](../preview/ADORA.jpg)

Search the Outliner for **wordmark** and **Screen**. Select the text object, then use Tab to inspect its content. Leave its parent, rotation, spacing and small surface offset intact.

| Blender object | Visible content | Episode 01 inspection frame |
| --- | --- | --- |
| `Livery  /  wordmark` | ADORA in graphite on the white chassis | 1471 |
| `Screen  /  title` | ADORA on the top display | 391 |
| `Screen  /  caption` | N A N O in a smaller line | 391 |

AISLE Studio identifies the software in editorial graphics, end cards and UI captures. Check all three robots in episode 05. The [frame 1471 reference](../preview/frame-1471.png) shows the camera angle and print size. If the label appears to float during a turn, inspect the parent in [cinema.py](../production/cinema.py) and the origin transform before adjusting the camera.

## 4. Understand how the URDF becomes a rig

The [URDF](../inputs/data/adora_nano/adora_nano.urdf) lists links, rest transforms, axes, limits and relative STL mesh paths. The [visual meshes](../inputs/data/adora_nano/meshes/visual) form the body. The camera renders use the visual surfaces. The collision shapes are supplied for reference.

The reproducible conversion runs from a terminal in the kit root after [setup](scripts.md).

```bash
python scripts/rebuild.py 1 --name first-take --from-stl
```

Open `variants/first-take/scenes/01-codex-got-hands.blend`. This step rebuilds the rig and keyframes and embeds a freshly generated WAV. It does not render the 1,800 pictures. For the first test you may use the existing project instead.

The conversion proceeds in four passes.

1. [prepare_mesh.py](../production/prepare_mesh.py) reads each visual STL, welds coincident vertices, finds connected parts and assigns material groups. The resulting 28 arrays contain 1,341,573 triangles per robot.
2. [cinema.py](../production/cinema.py) creates an Empty at every joint’s URDF `xyz` and `rpy`, attaches an axis-angle Empty to each movable origin, then parents the mesh to that link. The chassis origin begins at Z = 0.03429 m. Keep units in metres. Importing the STL files separately loses the hierarchy.
3. [blocking.py](../production/blocking.py) calculates arm poses and [ep1.py](../production/ep1.py) places the blocks, pads and cameras over time. [motion.py](../production/motion.py) samples the transforms at 30 fps and adds cut markers.
4. The rebuild checks limits, creates fingertip heights and camera projections, synthesizes the score, packs it and compares a Blender audio mix with the WAV. See the new take’s `.work/logs/`.

## 5. Edit a real joint

Blender stores each movable joint as an **Empty** under a fixed origin. In the Outliner open **Adora Nano / URDF**. Toggle viewport overlays if you want to see the Empties. Search the exact joint names below. Choose the object without the `/ origin` suffix.

| Joint group | Names | Count |
| --- | --- | ---: |
| Wheels | `wheel_1_joint` to `wheel_3_joint` | 3 |
| Head | `head_pan_joint` and `head_tilt_joint` | 2 |
| Left arm | `left_j1_yaw`, `left_j2_pitch`, `left_j3_pitch`, `left_j4_pitch`, `left_j5_roll`, `left_j6_gripper` | 6 |
| Right arm | Replace `left_` with `right_` | 6 |

Try a small head adjustment in your working copy.

1. Select `head_pan_joint`. Open **Object Properties → Transform** and check that Rotation Mode is **Axis Angle**. The angle determines rotation about the three axis components from the URDF.
2. Split the view and change one area to **Graph Editor**. Select the angle curve. At frames 61 and 73 keep or insert the existing values to anchor your change. Hover the Angle field and press **I** to key it. [Blender’s keyframe guide](https://docs.blender.org/manual/en/4.5/animation/keyframes/editing.html) covers property keying.
3. In the Graph Editor select only the angle keys strictly between those two anchors. Remove those keys in the copy. At frame 67 add about **3°** to the previous pose and key that angle. The baked motion contains many samples. A single changed key between untouched samples would create a one-frame jerk.
4. Select the three relevant keys and use **T → Bézier** with Auto Clamped handles for a gentle nod or **Linear** for the baked style. Scrub frames 55–75. Confirm the optical housing follows the head and the rest of the assembly stays attached.
5. Leave joint axes, mesh origins and scale alone. Undo if a whole limb translates. A deliberate manual edit changes the reference curve check. Use the editable timeline for hand-keyed motion unless you also update the overlay projection and servo data.

## 6. Recreate the two-cube handoff

The mint L and white R cubes have 40 mm sides. Their centres begin 20 mm above the starting pads. The transfer script stores **yaw in radians, reach in metres, centre height in metres**. These triples are arm targets. [blocking.pos](../production/blocking.py) converts them to world coordinates.

| Target | Yaw, reach, height | Approximate world centre in metres |
| --- | --- | --- |
| Pickup | `(-0.480, 0.249, 0.202)` | (0.3363, ±0.1233, 0.202) |
| Place | `(0.634, 0.258, 0.268)` | (0.3135, ±0.3903, 0.268) |

The positive Y target is the robot’s left side. The gripper uses **−0.205 radians** open and **0.310 radians** closed, about −11.75° and 17.76°. If entering values in a Blender field displaying degrees, type the angle with a `rad` suffix or use the degree values. These angles describe this animation.

| Frame | Seconds | Pose and check |
| ---: | ---: | --- |
| 631 | 21.0 | Aim both hands toward their pickup pads. |
| 754 | 25.1 | The left tool reaches the pickup height. Keep the cube stationary. |
| 766–793 | 25.5–26.4 | Close the left gripper on mint. Verify both faces of the cube remain visible. |
| 811–838 | 27.0–27.9 | Close the right gripper on white, 45 frames later. |
| 856 | 28.5 | Widen the shot so both lifted cubes are visible. |
| 901–1063 | 30.0–35.4 | Sweep outward. The centre height reaches 0.426 m around frame 976. |
| 1081–1167 | 36.0–38.87 | Lower both blocks to 0.268 m. Stop before opening the fingers. |
| 1171–1201 | 39.0–40.0 | Keep the cube centres on the pads while opening both jaws. |
| 1246 | 41.5 | Show both blocks at rest and the fingers clearing them. |

The scripted version follows each gripper after closure and fixes the cube on the destination pad before withdrawal. For a hand-keyed substitute, key each cube at the last stationary and first held poses, match its world transform to the grip through the carry, then anchor the same world transform across release. Scrub side and top views at every handoff. A block that shifts a frame too soon will appear magnetized.

To change a goal, edit `GOAL` in [ep1.py](../production/ep1.py) in a working copy. Start with a small reach change such as 0.258 to 0.248 m. The pad and wrist path use the same target. Regenerate a new named take. Review the joints and check that both hands still clear the pad, the camera and the opposite cube.

## 7. Light the robot and animate the camera

The launch bay has a dark slate floor, a 1.84 m circular platform and narrow cyan accents. The white shell needs broad highlights. The darker joints and fingers need a clean silhouette. Keep the key large and let the rim define the orange arms. The reference [light rig](../production/sets.py) uses rectangular area lights.

| Light | Location X, Y, Z in metres | Width × height | Power | Color |
| --- | --- | --- | ---: | --- |
| Key | 1.02, −0.74, 1.75 | 1.25 × 0.85 m | 66 W | `#FFEBDB` |
| Fill | 0.69, 1.40, 0.94 | 0.34 × 1.55 m | 46 W | `#A5CFFF` |
| Cool rim | −0.83, 0.45, 1.22 | 0.65 × 1.35 m | 92 W | `#70FFF0` |
| Warm edge | −0.33, −1.20, 0.73 | 0.38 × 0.94 m | 32 W | `#FF8253` |
| Ceiling | −0.05, 0, 2.02 | 1.40 × 0.75 m | 35 W | `#E2F6FF` |

These are full-power settings. The opening and closing cues animate energy. Aim the side lights near the chest around Z = 0.31 m. In Blender select a light and open **Object Data Properties** to adjust its area size or energy. Key several samples or adjust the programmed lighting factor if the value resets on playback.

Use the animated camera with **Vertical** sensor fit, 36 mm sensor height, depth of field and seven aperture blades. The beginning starts on the eye at 74 mm and moves toward 64 mm. The unfolding wide view begins at 52 mm. Frame 766 starts a 67 mm macro shot. Focus on the contact area. Leave space in the upper third for the hook.

Each entry in the `shots` list is a start time, marker, target, start camera pose and end pose. In [ep1.py](../production/ep1.py), `Q` is a shorthand for `lens(azimuth, elevation, width, mm, f_stop, roll, z, x, y)`. Azimuth, elevation and roll use degrees. Width is the horizontal field in metres at the focal plane. The last three values offset the aim in metres, in the order **Z, X, Y**. The camera keeps focus on the original target.

For a tighter opening, change only the first width from `.130` to `.120`. Rebuild the take, compare frames 1 and 30, then update the closing eye position to maintain the loop. The animation writer adds short holds either side of each cut so the shutter does not sample across the camera jump.

## 8. Render clean frames

| Setting | Reference |
| --- | --- |
| Resolution | 1080 × 1920 at 100%, square pixels |
| Timing | Start 1, end 1800, step 1, 30 fps |
| Engine | Cycles, 48 maximum samples, adaptive threshold 0.032, minimum 12, OpenImageDenoise |
| Motion blur | Enabled, shutter 0.35 |
| Color | AgX, Medium High Contrast, exposure 0 |
| Output | PNG, RGB, prefix `f`, e.g. `f0001.png` |

In **Output Properties** choose a fresh directory and end the output path with `f`. Keep **Post Processing → Sequencer** off in the 3D scene. That scene has music for playback and the camera supplies the picture. For a test, set Start 766 and End 795, resolution 15%, samples 3. Choose **Render → Render Animation**. Restore the full settings and choose a new output directory for the final render.

Blender’s [animation rendering guide](https://docs.blender.org/manual/en/4.5/render/output/animation.html) explains the image sequence workflow. An interrupted render can resume from existing pictures. If you change the rig or camera, keep the old pictures in their own folder.

Continue to [music, titles and MP4 delivery](finish.md) or [the scripted render path](scripts.md).
