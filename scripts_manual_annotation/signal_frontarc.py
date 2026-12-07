#!/usr/bin/env python3
"""Signal-based cross-check of the lowest point of the waterline front arc.

Method (matches the "lower/front edge of the waterline oval" reference):
For each image we compute, per ROI row, the number of Canny edge pixels
(pipeline settings: 9x9 blur, Canny 50/150). The front waterline arc appears
as a horizontal band of edges; its LOWEST row is the bottom boundary of the
waterline band. Within a search window we find the contiguous band of rows
with strong edge counts, and take its last (deepest) row. That row is a
signal-based estimate of the lowest front-arc point, used to cross-check the
visual annotation.

Windows:
  Low:    900..1500   (nominal visual range 1200..1450)
  Medium: 800..1150   (nominal visual range 1000..1115)
  High:   450..750    (nominal visual range 562..692)

Output: /tmp/annot/signal_frontarc.json
"""
import json
from pathlib import Path

import cv2
import numpy as np

SRC = Path("/home/z/my-project/CompVis/images")
Y0, Y1, X0, X1 = 320, 2160, 280, 780
CATS = [("Low", "Low/3cm", 900, 1500), ("Medium", "Medium/7cm", 800, 1150), ("High", "High/17cm", 450, 750)]

def row_profile(roi):
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (9, 9), 0)
    edges = cv2.Canny(blur, 50, 150)
    return np.count_nonzero(edges, axis=1).astype(float)

def lowest_band_row(prof, lo, hi):
    """Deepest row of the strongest contiguous horizontal-edge band in [lo, hi]."""
    seg = prof[lo:hi]
    if seg.max() < 15:
        return None
    thr = max(12.0, 0.5 * seg.max())
    rows = [lo + i for i in range(len(seg)) if seg[i] >= thr]
    # strongest row
    best = lo + int(np.argmax(seg))
    # contiguous band containing the strongest row
    loB = best
    while loB - 1 >= lo and prof[loB - 1] >= thr:
        loB -= 1
    hiB = best
    while hiB + 1 < hi and prof[hiB + 1] >= thr:
        hiB += 1
    return {"best": best, "band_lo": loB, "band_hi": hiB, "strength": int(prof[best])}

results = {}
for cat, sub, lo, hi in CATS:
    for p in sorted((SRC / sub).glob("*.jpg")):
        img = cv2.imread(str(p))
        if img is None:
            continue
        if img.shape[:2] != (2340, 1080):
            img = cv2.resize(img, (1080, 2340), interpolation=cv2.INTER_AREA if img.shape[0] > 2340 else cv2.INTER_LINEAR)
        roi = img[Y0:Y1, X0:X1]
        prof = row_profile(roi)
        info = lowest_band_row(prof, lo, hi)
        results[f"{cat}__{p.stem}"] = info
        print(f"{cat}/{p.name}: {info}")

json.dump(results, open("/tmp/annot/signal_frontarc.json", "w"), indent=1)
