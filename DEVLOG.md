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
