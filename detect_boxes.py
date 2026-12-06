"""
Robot Eyes — 2B: point a pretrained brain at our 108 KITTI photos.

Simple version of what's happening:
- We download a brain ("Faster R-CNN") that researchers already taught to
  spot ~80 kinds of things (cars, people, bikes, buses...) on millions of
  labelled photos. It has never seen our German street photos.
- We show it our 108 photos one by one. For each thing it recognizes,
  we draw a box + name + confidence score on the photo.
- Then we stitch the photos into a video: the robot eyes, working.
"""

import os
import torch
import torchvision
from torchvision.transforms import functional as F
from PIL import Image, ImageDraw, ImageFont
import cv2

# The things we care about (COCO dataset ID -> plain name)
NAMES = {1: "person", 2: "bicycle", 3: "car", 4: "motorcycle",
         6: "bus", 7: "truck"}
CONFIDENCE = 0.5   # only draw boxes the brain is at least 50% sure about

FRAMES = "data/raw_frames"
OUT = "output"
os.makedirs(f"{OUT}/annotated", exist_ok=True)

print("🧠 Downloading the pretrained brain (first time only, ~160 MB)...")
model = torchvision.models.detection.fasterrcnn_resnet50_fpn(weights="DEFAULT")
model.eval()
print("✅ Brain ready.")

frames = sorted(os.listdir(FRAMES))
video = None

for i, name in enumerate(frames):
    img = Image.open(f"{FRAMES}/{name}").convert("RGB")
    tensor = F.to_tensor(img)
    with torch.no_grad():
        result = model([tensor])[0]          # the brain looks at the photo

    draw = ImageDraw.Draw(img)
    found = 0
    for box, label, score in zip(result["boxes"], result["labels"], result["scores"]):
        if score < CONFIDENCE or label.item() not in NAMES:
            continue
        x1, y1, x2, y2 = box.tolist()
        draw.rectangle([x1, y1, x2, y2], outline="lime", width=3)
        draw.text((x1 + 4, y1 + 4), f"{NAMES[label.item()]} {score:.0%}",
                  fill="lime")
        found += 1

    img.save(f"{OUT}/annotated/{name[:-4]}.jpg", quality=90)

    frame = cv2.imread(f"{OUT}/annotated/{name[:-4]}.jpg")
    if video is None:
        h, w = frame.shape[:2]
        video = cv2.VideoWriter(f"{OUT}/robot_eyes.mp4",
                                cv2.VideoWriter_fourcc(*"mp4v"), 10, (w, h))
    video.write(frame)

    if i % 10 == 0:
        print(f"frame {i}/{len(frames)} — found {found} things")

video.release()
print(f"🎉 Done! Annotated photos in output/annotated/, video at output/robot_eyes.mp4")
