# Five scripts for a vertical robotics series

Each story lasts one minute. Every row gives one editable title, the shot to show and a sound cue. These titles are intentionally short so someone watching without sound can follow the challenge. The Blender timeline builder reads the first two columns below. Keep the episode number in each heading, use an en dash or hyphen between frame numbers and use `<br>` for an intentional line break. Keep the range continuous from frame 1 through 1800.

For the exact kinetic edit, use [production/titles.py](../production/titles.py). For individual camera names and start times see [shots.md](shots.md). A frame number converts to seconds with `(frame − 1) / 30`. For example, the left jaw starts closing at frame 766, exactly 25.5 seconds in.

## 01 · Codex Got Hands

**Premise** — Give an AI coding agent two grippers to coordinate. The pickup is Blender choreography. The audience gets the engineering challenge. Two Hands runs at 120 BPM, or 15 frames per beat.

| Frames | Editable title | Picture and action | Music or effect |
| --- | --- | --- | --- |
| 1–120 | GIVE CODEX<br>TWO HANDS. | Push across the head lens, cut wide on the unfolding arms, then show the pinch. | Open with one electronic pulse and answer it with a servo. |
| 121–240 | MEET ADORA NANO. | Separate the mesh groups and bring them back to their rest origins. | Build up a high sweep and end it on the assembly lock. |
| 241–300 | 17 MOVING JOINTS | Follow the left elbow hinge. | Accent the peak of the bend. |
| 301–360 | TWO ARMS.<br>THREE CAMERAS. | Let viewers locate the head and two wrists. | Leave a short opening between drum hits. |
| 361–420 | OPEN STUDIO AGENT | Cut overhead to the ADORA deck. The complete edit shows Cmd+J on Mac. | Place the UI sound on the cut. |
| 421–480 | CODEX OR<br>CLAUDE CODE? | Return to the eye. Make the choice a prompt. | Introduce the next bass phrase. |
| 481–630 | LIFT BOTH CUBES.<br>ONE IN EACH HAND. | Introduce the mint L and white R blocks with separate close-ups. | Pan two plucks apart. |
| 631–765 | WATCH THE GAP. | Show the approach from above and cut to the finger gap before contact. | Thin the rhythm to expose motor detail. |
| 766–810 | LEFT CLOSES. | Hold the mint jaw through its close at frame 793. | Match the left servo to the hinge. |
| 811–855 | THEN RIGHT. | Hold the white jaw through frame 838. | Answer on the right. |
| 856–900 | LIFT. | Frame both blocks in one shot. | Bring the kick back. |
| 901–975 | MOVE APART. | Measure the distance between the moving cube centres. | Widen the stereo field. |
| 976–1125 | HOLD BOTH. | Track mint and white on alternate cuts. | Let the lead alternate sides. |
| 1126–1185 | LAND BOTH. | Descend onto the two tall pads. | Ease down with the joint velocity. |
| 1186–1245 | OPEN THE JAWS. | Show the gap forming before the arms move away. | Cue the release. |
| 1246–1320 | TWO FOR TWO.<br>BLENDER DEMO | Hold both cubes in the same frame. | Resolve the phrase. |
| 1321–1440 | CHECK YOUR SIM RUN. | Replay the contact and show what the viewer should inspect. | Bring back the first servo motif. |
| 1441–1500 | CHANGE THE TASK. | Keep the black ADORA print readable on the white chassis. | Hold the beat under the reveal. |
| 1501–1620 | MOVE ONE CUBE BACK. | Pose a new test as the wrists flourish. | Add a short syncopated fill. |
| 1621–1680 | SHOW US THE REPLAY. | Face the camera. | Leave space for the challenge. |
| 1681–1770 | AISLE STUDIO<br>TRY BOTH HANDS. | Close on the hero in the launch bay. | Resolve to the opening key. |
| 1771–1800 | ONE MORE TRY? | Return to the eye position from frame 1. | Match the opening pulse. |

**Copyable simulation prompt**

> In AISLE Studio, try to lift both cubes with Nano, one in each hand. Record first contact, first lift and final release for each gripper. Report the difference in lift ticks. Move one cube back and rerun the same controller.

## 02 · My Room Has Physics

**Premise** — Turn a familiar room into a simulation. Sun Patch runs at 100 BPM. Use the [archived walkthrough](../inputs/media/beginner-walkthrough.mp4) when showing software actions.

| Frames | Editable title | Picture and action | Music or effect |
| --- | --- | --- | --- |
| 1–72 | MY ROOM<br>HAS PHYSICS. | Begin at floor level beside the red cube and reveal the room. | Warm pluck over a soft kick. |
| 73–144 | MARK FOUR CORNERS. | Match the survey view to the walls. | Four short accents. |
| 145–288 | BUILD A 6 × 6 m ROOM. | Raise the shell from the photograph. | Open the chord as the walls rise. |
| 289–432 | TRACE THE TABLE. | Reveal four legs and the top. | A soft click for each component. |
| 433–504 | 1.4 × 0.8 m TABLETOP | Show a clean plan view. | Sustain under the dimension. |
| 505–576 | 57.4 cm HIGH | Show side elevation and the five collision shapes. | Accent the top edge. |
| 577–648 | ONE 4 cm CUBE | Push in on the red block. | One bright note. |
| 649–792 | MOVE RED<br>ONTO THE TABLE. | Give the task to the simulated robot. | Start the motor bed. |
| 793–936 | CAN IT REACH? | Drive, stop and lower the arm. | Reduce bass under the approach. |
| 937–1080 | CLEAR THE FLOOR. | Let the fingers get close without clipping the ground. | Servo swell and light pinch. |
| 1081–1224 | GOT IT. | Confirm that the cube rises with the jaw. | Lift the chord. |
| 1225–1440 | CLEAR THE EDGE. | Follow the block to the table rim. | Keep the pulse steady as the base docks. |
| 1441–1584 | LET GO.<br>DID IT STAY? | Release, back off and hold the cube in frame. | Drop out for the landing. |
| 1585–1656 | REFERENCE SIM<br>PASSED. | The archived run completed 6,988 physics ticks. | Resolve the phrase. |
| 1657–1728 | TRY YOUR ROOM. | Match the room back to the photograph. | Return to the warm pluck. |
| 1729–1800 | AISLE STUDIO<br>TRY CLAUDE CODE. | Return to red for the loop. | Let the next downbeat complete it. |

## 03 · The Invisible Table

**Premise** — The grasp worked, yet seed 43 timed out. Give viewers a real observation to debug. Night Vision runs at 140 BPM. Use the recorded [head](../inputs/docs/product/aisle-studio/environment/experiment-verification/nano-dim-oak/head.png) and [wrist](../inputs/docs/product/aisle-studio/environment/experiment-verification/nano-dim-oak/right_wrist.png) views for the evidence.

| Frames | Editable title | Picture and action | Music or effect |
| --- | --- | --- | --- |
| 1–103 | MY ROBOT<br>LOST A TABLE. | Show the oak in dim light and the searching lens. | Start with an unresolved low note. |
| 104–206 | THE GRIP WORKED. | Hold red in the jaw. | Sustain a soft mechanical hum. |
| 207–309 | WHERE IS THE EDGE? | Approach the dark rim, then lose the lock. | Interrupt the pulse. |
| 310–411 | TIMEOUT<br>6,678 TICKS | Show the failed approach. | Cut the bass at the timeout. |
| 412–514 | ASK CLAUDE CODE. | Suggest a debugging prompt about the missing edge. | Introduce the second motif. |
| 515–630 | CHECK THE HEAD VIEW. | Move into the sensor and show the head crop. | Single filtered click. |
| 631–694 | CHECK THE WRIST. | Match the wrist crop at the same observation. | Second filtered click. |
| 695–797 | SAME EXPOSURE. | Compare both edge estimates. | Bring the clicks together. |
| 798–926 | OAK 78<br>THRESHOLD 88 | Show the ten-level gap at tick 4,780. | Build a quiet rising pattern. |
| 927–1054 | RETRY SEED 43. | Rewind the approach with a low-light retry. | Reverse sweep. |
| 1055–1183 | MATCH BOTH EDGES. | Confirm the edge in both camera views. | Lock the rhythms together. |
| 1184–1260 | TABLE HEIGHT<br>54.1 cm | Show the recovered edge in 3D. | Resolve the missing note. |
| 1261–1491 | TABLE FOUND. | Repeat the approach on the same seed. | Return to the full groove. |
| 1492–1569 | RELEASE. | Let the cube settle. | Short drop and impact. |
| 1570–1620 | 87.3 mm INSIDE | Move in on the table edge. | Bright confirmation. |
| 1621–1697 | 100 FINAL TICKS<br>IN CONTACT | Keep the result still long enough to read. | Hold the chord. |
| 1698–1800 | AISLE STUDIO<br>OPEN EVIDENCE. | Return to the dim room. | Reintroduce the opening pulse. |

## 04 · RGB Speedrun

**Premise** — A recorded Codex controller placed three cubes in order. Quarter Drop runs at 150 BPM. The edit compresses the [recorded run](../inputs/media/nano-three-cubes-3x.mp4).

| Frames | Editable title | Picture and action | Music or effect |
| --- | --- | --- | --- |
| 1–108 | CAN CODEX<br>GO 3 FOR 3? | Flash red, green, blue in that order. | Give each cube a pitch. |
| 109–168 | FLOOR TO TABLE. | Establish the goal in a wide shot. | Lock to the kick. |
| 169–312 | RED. GREEN. BLUE. | Show the selected task and countdown. | Count in the first round. |
| 313–432 | ROUND 1 · RED | Reach, grip and lift. | Play the red motif. |
| 433–612 | UP AND OVER. | Track the first drive and clear the rim. | Bass run into the landing. |
| 613–696 | ONE DOWN. | Land red alone. | One hit. |
| 697–816 | ROUND 2 · GREEN | Switch to the right hand. | Shift pitch. |
| 817–900 | NANO'S VIEW | The automatic edit cuts to recorded head RGB. | Narrow the stereo image. |
| 901–1008 | DODGE RED. | Clear the first cube. | Pause before contact. |
| 1009–1080 | TWO DOWN. | Land green. | Two hits. |
| 1081–1200 | ROUND 3 · BLUE | Accelerate the third pickup. | Play the blue motif. |
| 1201–1368 | FIND A GAP. | Watch the blue cube approach the free space. | Build intensity. |
| 1369–1464 | THAT'S THREE. | Hold through the close call and settling. | Three hits. |
| 1465–1536 | ALL THREE LANDED. | Reveal the whole tabletop. | Release the bass tension. |
| 1537–1632 | CODEX SIM<br>3 OF 3 PASSED | Cross-check the archived result. | Confirm with a chord. |
| 1633–1704 | 33,462 PHYSICS TICKS | Leave time for the score. | Pull the lead back. |
| 1705–1776 | CAN CLAUDE CODE<br>MATCH IT? | Invite a comparison in AISLE Studio. | Ask the question over the beat. |
| 1777–1800 | NEXT ROUND | Match the starting RGB shot. | Restart the three-note figure. |

## 05 · Works on My Seed

**Premise** — A completed placement can still fail the test. One Tick runs at 128 BPM. Attribute 46 of 50 to the [archived R3 controller](../inputs/docs/product/aisle-studio/environment/skill-qualification/nano/release-3/verification.json) alone.

| Frames | Editable title | Picture and action | Music or effect |
| --- | --- | --- | --- |
| 1–112 | FAILED BY<br>8.8 mm. | Show an apparently successful landing. | Begin with a missing downbeat. |
| 113–169 | WOULD YOU PASS IT? | Pause above the green cube. | Hold the question. |
| 170–225 | ONE CONTROLLER. | Show a single Nano. | Establish the pulse. |
| 226–366 | 50 FRESH LAYOUTS. | Open into three parallel cells. | Layer the percussion. |
| 367–534 | OPEN EVIDENCE. | Show the batch and all registered layouts. | Count in groups. |
| 535–647 | R3 CONTROLLER<br>46 OF 50 PASSED | Display the qualification score. | Let the rhythm settle. |
| 648–788 | OPEN CASE 022. | Isolate green and the case log. | Narrow to one motif. |
| 789–928 | WATCH BOTH WRISTS. | Follow the grip and the second wrist pivot. | Match the servo trajectory. |
| 929–1012 | TWO WRIST FRAMES | Compare archived ticks 20,182 and 20,422. | Two distinct clicks. |
| 1013–1097 | MEASURE THE CENTRE. | Put the ruler through the centre after settling. | Remove distracting layers. |
| 1098–1181 | 26.2 mm INSIDE | Hold the first measurement. | Soft tick. |
| 1182–1266 | OVER 35 mm NEEDED<br>8.8 mm SHORT | Draw the difference to the threshold. | Miss a beat. |
| 1267–1322 | NOW CHECK CASE 025. | Switch to wheel support. | Change the motif. |
| 1323–1406 | LOST SUPPORT<br>FOR ONE TICK. | Highlight the one unsupported tick out of 24,304. | Single dry click. |
| 1407–1491 | ASK CODEX OR<br>CLAUDE CODE. | Present a new repair prompt. | Restore the pulse. |
| 1492–1575 | RERUN ALL 50. | Return to the qualification grid. | Rebuild all layers. |
| 1576–1659 | CAN YOU BEAT 46? | Frame the three Nanos together. | Set up the payoff. |
| 1660–1744 | AISLE STUDIO<br>SHARE YOUR REPLAY. | Keep the action on screen. | Resolve to the first note. |
| 1745–1800 | CHECK THE CLEARANCE. | Return to the green cube. | Loop to the opening miss. |

## Before writing the post

Use the [matching caption](../captions.md). The camera blocking and foley tell the story of the simulation. Keep the source label visible when editing in a recording. The original runs, the stylized re-creations and the viewer’s next experiment are three different things. When a new run changes the result, update the measurement, the cover, the timed caption and the post together.
