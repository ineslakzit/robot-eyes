"""
Robot Eyes — 2D (finale): SENSOR FUSION. Camera answers "what", LiDAR
answers "where" — this script glues them together.

Simple version:
- The calibration files tell us exactly where the laser and the camera
  were bolted onto the car, and which direction each one pointed.
- With that cheat-sheet we can translate any laser dot into a pixel on
  the camera photo ("this dot is exactly here in the picture").
- Then for every box the camera brain drew, we ask: which laser dots
  fell inside this box? Their median distance = how far the object is.
- Result: boxes that say "car 92% | 14.2m" — WHAT + WHERE, one picture.
"""

import os
import numpy as np
import torch
import torchvision
from torchvision.transforms import functional as F
from PIL import Image, ImageDraw
import cv2

NAMES = {1: "person", 2: "bicycle", 3: "car", 4: "motorcycle",
         6: "bus", 7: "truck"}
CONFIDENCE = 0.5

FRAMES = "data/raw_frames"
LIDAR = "data/lidar_frames"
OUT = "output"
os.makedirs(f"{OUT}/fusion", exist_ok=True)

# ---------- 1. Read the calibration cheat-sheet ----------
def load_calib(path):
    d = {}
    for line in open(path):
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        try:
            d[k.strip()] = np.array([float(x) for x in v.split()])
        except ValueError:
            pass   # skip the date header line
    return d

c2c = load_calib("data/calib/calib_cam_to_cam.txt")
v2c = load_calib("data/calib/calib_velo_to_cam.txt")
R_velo2cam = v2c["R"].reshape(3, 3)            # how the laser was rotated
T_velo2cam = v2c["T"].reshape(3, 1)            # how the laser was shifted
R_rect = np.eye(4)
R_rect[:3, :3] = c2c["R_rect_00"].reshape(3, 3)  # camera correction
P2 = c2c["P_rect_02"].reshape(3, 4)              # the camera's lens math

def lidar_to_pixels(pts):
    """laser dots (N x 4) -> camera pixels (u, v) + depth in meters"""
    cam = R_velo2cam @ pts[:, :3].T + T_velo2cam      # move into camera's world
    hom = np.vstack([cam, np.ones(cam.shape[1])])
    rect = R_rect @ hom                                # keep all 4 rows
    uvw = P2 @ rect                                    # through the lens
    return uvw[0] / rect[2], uvw[1] / rect[2], rect[2] # u, v, depth

def cluster_depth(d, gap=2.0):
    """Group dots by distance; trust the NEAREST cluster, not the average.
    Fixes the 'wall behind the car' bug: a box catches the car's dots AND
    background dots far behind. Light can't pass through the car, so the
    nearest crowd of dots must be the object itself."""
    d = np.sort(d)
    if len(d) == 0:
        return None
    splits = np.where(np.diff(d) > gap)[0]
    clusters = [c for c in np.split(d, splits + 1) if len(c) >= 3]
    if not clusters:
        return float(np.median(d))
    nearest = min(clusters, key=np.median)   # the first thing the laser hit
    return float(np.median(nearest))

# ---------- 2. The camera brain (same one as Day 3) ----------
model = torchvision.models.detection.fasterrcnn_resnet50_fpn(weights="DEFAULT")
model.eval()
print("🧠 Brain ready. Fusing all 108 frames...")

video = None
frames = sorted(os.listdir(FRAMES))

for i, name in enumerate(frames):
    img = Image.open(f"{FRAMES}/{name}").convert("RGB")
    w, h = img.size
    with torch.no_grad():
        result = model([F.to_tensor(img)])[0]

    # the laser dots for this exact moment, translated into pixels
    pts = np.fromfile(f"{LIDAR}/{name[:-4]}.bin", dtype=np.float32).reshape(-1, 4)
    u, v, depth = lidar_to_pixels(pts)
    in_photo = (depth > 0.5) & (u >= 0) & (u < w) & (v >= 0) & (v < h)
    u, v, depth = u[in_photo], v[in_photo], depth[in_photo]

    draw = ImageDraw.Draw(img)
    for box, label, score in zip(result["boxes"], result["labels"], result["scores"]):
        if score < CONFIDENCE or label.item() not in NAMES:
            continue
        x1, y1, x2, y2 = box.tolist()

        # which laser dots fell inside this box?
        inside = (u >= x1) & (u <= x2) & (v >= y1) & (v <= y2)
        dist = ""
        if inside.sum() >= 5:
            d_est = cluster_depth(depth[inside])
            if d_est is not None:
                dist = f" | {d_est:.1f}m"

        draw.rectangle([x1, y1, x2, y2], outline="lime", width=3)
        draw.text((x1 + 4, y1 + 4),
                  f"{NAMES[label.item()]} {score:.0%}{dist}", fill="lime")

    img.save(f"{OUT}/fusion/{name[:-4]}.jpg", quality=90)
    frame = cv2.imread(f"{OUT}/fusion/{name[:-4]}.jpg")
    if video is None:
        video = cv2.VideoWriter(f"{OUT}/fusion.mp4",
                                cv2.VideoWriter_fourcc(*"mp4v"), 10, (w, h))
    video.write(frame)

    if i % 20 == 0:
        print(f"frame {i}/108 fused")

video.release()
print("🎉 Done! Fusion video at output/fusion.mp4")
