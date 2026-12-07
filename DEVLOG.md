# 📓 Robot Eyes — Build Diary

## Day 1 — Dec 5, 2026: Kickoff 🚀

Project 1 (racecar-brain) is shipped: my brain steers a car by copying my driving.
But it was blind to *what's* on the road. Time to build the eyes.

**The plan:** start with real self-driving car data (KITTI dataset),
learn 2D object detection (boxes on pictures), then move to LiDAR point
clouds and 3D detection (boxes measured in meters — what real cars use).

**Questions I have going in** (will answer as I learn):
- How does a computer "find" a car inside a picture?
- What does LiDAR data even look like?
- How do you go from "box on a photo" to "that car is 12 meters ahead"?

Next session: get the data and actually look at it.

## Day 2 — Dec 6, 2026: First contact with real data 📸

Downloaded a KITTI raw driving sequence: 108 frames (~10 s of real driving
in Karlsruhe, Germany) from the official servers. Frames live in
`data/raw_frames/` (from the left color camera, image_02).

First observations:
- The frames play like a flip-book video — 10 photos per second
- Vans, parked cars, buildings, road markings everywhere
- Some cars are HALF-HIDDEN behind others (occlusion) — humans can still
  tell they're cars. Can a computer? That's one of the hardest problems
  in robot vision. Want to find out.

Next: teach a computer to draw boxes around the cars (2D detection).

## Day 3 — Dec 6, 2026: The eyes work 👁️

Ran a pretrained Faster R-CNN brain on all 108 KITTI frames.

The simple version of what happened:
- Downloaded a brain that researchers already taught to recognize ~80 kinds
  of objects (trained on the COCO dataset — millions of labelled photos)
- Showed it our German street photos — it had NEVER seen them before
- It found cars (up to 97% confident), a bus 80%, people, bicycles...
  even half-hidden cars cut off at the edge of the photo

Key insight: the brain didn't memorize our photos. It learned the IDEA of a
car from millions of examples, then recognized cars in a brand-new place.
That's called "transfer" — and it's why modern AI is fast to build with.

Result: media/robot_eyes.mp4 (video of all 108 annotated frames).

Observation for later: some boxes flicker between frames (a car detected in
one frame, missed in the next). Real cars can't afford flicker — that's why
3D LiDAR + tracking exist. Next: the laser (point clouds).

## Day 4 — Dec 6, 2026: The laser 🔦

Unpacked the LiDAR data (Velodyne HDL-64E) from the same KITTI sequence:
108 scans, ~100k dots per scan, each dot = an exact 3D position measured
by a bouncing laser beam.

What I learned:
- Cameras answer "WHAT is it?" but can't measure distance. A photo of a
  photo can fool them.
- LiDAR answers "WHERE is it, exactly?" — exact meters, works in the dark.
- The same street I saw in photos appeared as a river of 3D dots: trees and
  walls stack up as walls of dots, parked cars appear as blob clusters with
  exact positions.
- Marrying camera (what) + LiDAR (where) = "sensor fusion". That's what
  real self-driving perception teams do, and it's the plan for stage 2D.

Made: a 3D shot of one scan (media/lidar_3d.png) and a bird's-eye video of
all 108 scans (media/lidar_flight.mp4) — the red triangle is our car.

## Day 5 — Dec 6, 2026: SENSOR FUSION 🔗 (finale)

Glued camera + LiDAR together. The calibration files (the car's cheat-sheet)
let us translate every laser dot into a pixel on the camera photo. Then for
each box the camera brain drew, we asked: which laser dots landed inside
this box? Their median distance = the object's distance in meters.

Result: boxes that say "bus 80% | 34.8m" — WHAT + WHERE, one picture.
That IS perception: the thing self-driving perception teams are paid to do.

Bugs hit and fixed (for the record):
- The calib file opens with a date line ("09-Jan-2012") that broke my parser
  -> skip non-numeric lines
- Dropped a row of a matrix too early -> P2 needs the full 4-row homogeneous
  coordinates. Matrix sizes must match, always.

Honest observation: some distances are noisy. E.g. a close parked car got
"45.0m" because its wide box caught background dots from far behind it.
The bus (34.8m) and person (12.2m) are spot-on. Real fusion systems fix
this by CLUSTERING dots (keeping only the nearest group), not by taking
a median of everything in the box. That's the "next step" if I revisit.

Also learned: simple median fusion gets you 80% of the value in 50 lines of
code. The last 20% (clustering, tracking, occlusion handling) is the part
companies iterate on forever. I now understand WHY.

## Day 6 — Dec 7, 2026: Micro-project #1 — fixing our own fusion noise 🔧

Closed the loop on yesterday's documented flaw. Three versions of the
distance math, one lesson:

1. MEDIAN of all dots in the box → polluted by background (a close parked
   car read 45.0m because the box caught the wall behind it)
2. DENSEST cluster → WRONG. The trees/wall have more dots than the car,
   so the "biggest crowd" was the background (70.1m, worse!)
3. NEAREST cluster → CORRECT. Light can't pass through the car, so the
   first crowd of dots the laser hits must be the object itself.
   Same car now reads 17.6m — matches the photo.

The lesson: in perception, physics beats statistics. "What did the laser
hit FIRST?" is a stronger rule than "where are most dots?"

Verification: frame 95 before/after — edge car 45.0m -> 17.6m,
parked car 40.1m -> ~30m, bus 34.8m (unchanged, was already right).
