# LabStep

LabStep reads a short video of a simulated lab bench and returns the predicted step, visible labware and any fault it detects. I built it to test how much a video classifier relies on a familiar camera view.

[Download the 23-second demo (MP4)](media/labstep.mp4?raw=true) · [Explore the architecture](ARCHITECTURE.md)

![The scheduled step is dock. The model predicts dock at 72% confidence overhead and release at 97% in the shifted view.](media/preview.webp)

*One sequence rendered two ways, slowed to one-third speed. The predictions come from the same frozen ResNet-18 classifier. The preview shows three clips from the six-clip demo.*

## What changed when the camera moved?

I matched the scheduled steps and fault positions across six pairs of held-out runs. In the second view, called Hard-Sim, I changed the layout, perspective and lighting and added glare, noise and moving obstructions.

| Test view | Steps correct | Accuracy | Mean confidence | Wrong predictions at ≥70% confidence |
| --- | ---: | ---: | ---: | ---: |
| Overhead | 32 / 36 | 88.9% | 73.3% | 0 |
| Hard-Sim | 14 / 36 | 38.9% | 75.8% | 12 |

**Accuracy fell 50 percentage points while confidence went up.** The model predicted `release` on 31 of the 36 Hard-Sim clips. A review rule that flags predictions below 70% confidence let 12 wrong answers through.

The last clip shows a different failure. The model correctly recognized `release` in both views and missed the simulated spill in both. It missed all six injected faults on Hard-Sim.

These are small, synthetic tests. Several visual factors changed together, so the comparison cannot isolate the effect of camera angle. I haven't evaluated LabStep on real lab footage.

## What’s included

This repository contains the recorded demo and [architecture notes](ARCHITECTURE.md). The renderer, training pipeline, model weights, dataset and inference service stay private.
