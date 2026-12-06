"""
Robot Eyes — 2C: look at the world through the LASER (LiDAR).

Simple version of what's happening:
- The car has a spinning laser (Velodyne HDL-64E) on its roof. It spins
  ~10 times per second, shooting laser beams in every direction.
- Each beam hits something (a car, a tree, the road) and bounces back.
  The scanner measures how long the bounce took -> distance to the thing.
- The result: ~100,000 dots per scan, each dot = "something was HERE,
  exactly this many meters away." A 3D photo made of dots.

This script:
1. Loads one scan and draws it in 3D (the wow shot)
2. Draws every scan from above (bird's-eye view) into a video
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cv2
import os

LIDAR = "data/lidar_frames"
OUT = "output"
os.makedirs(OUT, exist_ok=True)

def load_frame(name):
    # Each .bin file = a list of dots: (x forward, y left, z up, brightness)
    return np.fromfile(f"{LIDAR}/{name}", dtype=np.float32).reshape(-1, 4)

# ---------- 1. The 3D wow shot (frame 95, same as our camera photo) ----------
pts = load_frame("0000000095.bin")
sample = pts[np.random.choice(len(pts), 30000, replace=False)]  # pick 30k dots

fig = plt.figure(figsize=(12, 8))
ax = fig.add_subplot(111, projection="3d")
ax.scatter(sample[:, 0], sample[:, 1], sample[:, 2],
           c=sample[:, 2], cmap="turbo", s=0.5)
ax.set_xlabel("forward (m)"); ax.set_ylabel("left (m)"); ax.set_zlabel("up (m)")
ax.set_title("LiDAR scan — every dot is a laser bounce")
ax.view_init(elev=25, azim=-60)
plt.tight_layout()
plt.savefig(f"{OUT}/lidar_3d.png", dpi=110)
print("✅ 3D shot saved")

# ---------- 2. Bird's-eye video of all 108 scans ----------
video = None
for i, name in enumerate(sorted(os.listdir(LIDAR))):
    pts = load_frame(name)
    keep = (np.abs(pts[:, 1]) < 20) & (pts[:, 0] > -10) & (pts[:, 0] < 40)
    pts = pts[keep]

    fig, ax = plt.subplots(figsize=(8, 6), dpi=60)
    ax.scatter(pts[:, 0], pts[:, 1], c=pts[:, 2], cmap="turbo", s=0.3)
    ax.plot(0, 0, "r^", markersize=8)   # the red triangle = OUR car
    ax.set_xlim(-10, 40); ax.set_ylim(-20, 20)
    ax.set_xlabel("meters ahead"); ax.set_ylabel("meters left/right")
    ax.set_title(f"Bird's-eye LiDAR — scan {i}")
    fig.canvas.draw()
    img = np.asarray(fig.canvas.buffer_rgba())[:, :, :3]
    img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
    if video is None:
        h, w = img.shape[:2]
        video = cv2.VideoWriter(f"{OUT}/lidar_flight.mp4",
                                cv2.VideoWriter_fourcc(*"mp4v"), 10, (w, h))
    video.write(img)
    plt.close(fig)
    if i % 20 == 0:
        print(f"scan {i}/108 drawn")

video.release()
print("🎉 Done! lidar_3d.png + lidar_flight.mp4 in output/")
