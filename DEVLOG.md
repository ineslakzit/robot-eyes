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
