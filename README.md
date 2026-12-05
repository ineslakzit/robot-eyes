# 👁️ Robot Eyes — Teaching a Computer to See the Road

**Project 2 of my self-taught journey into autonomous driving & embodied AI.**
(👉 [Project 1: racecar-brain](https://github.com/ineslakzit/racecar-brain) — a self-driving car brain built from scratch)

## The idea

In Project 1, my car brain only knew ONE thing: "steer left or right."
That's not enough for real self-driving. A real car must answer:

- ❓ *What* is in front of me? (a car? a person? a cyclist?)
- ❓ *Where* is it, exactly? (in 3D — how many meters away?)

That's what **robot eyes** do. In this project I teach a computer to look at
real street scenes and detect objects — first in 2D (boxes on pictures),
then in 3D (using LiDAR laser scans from the KITTI dataset, recorded by a
real self-driving car on German streets).

## Status

🚧 **Day 1 — project kickoff.** Follow the build day by day in [DEVLOG.md](DEVLOG.md).

## Plan

| Stage | Goal |
|-------|------|
| 2A | Load & explore real self-driving car data (KITTI) |
| 2B | 2D object detection — draw boxes around cars & people |
| 2C | Understand LiDAR point clouds (laser 3D vision) |
| 2D | 3D object detection — boxes in real-world meters |

## 中文简介

这是我的第二个自学项目:教电脑"看懂"马路。
第一个项目([racecar-brain](https://github.com/ineslakzit/racecar-brain))让车学会了转弯,
但真正的自动驾驶还需要知道:前面是什么?距离多远?
本项目使用 KITTI 真实自动驾驶数据集,先做 2D 目标检测,再做激光雷达 3D 检测。
每天的学习过程记录在 DEVLOG.md 里。
