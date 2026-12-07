#!/usr/bin/env python3
"""Prepare ROI contact sheets and per-image crops for manual waterline annotation.

Replicates the project pipeline preprocessing (resize to 1080x2340, crop ROI
y=320..2160, x=280..780), then writes:
  - /tmp/annot/<category>/<stem>.png  : the ROI crop (500x1840) for close inspection
  - /tmp/annot/<category>/<stem>_full.png : full resized image, for context
  - /tmp/annot/sheets/<category>_sheet_k.png : contact sheets of 8 ROIs each
"""
import cv2
import numpy as np
from pathlib import Path

SRC = Path("/home/z/my-project/CompVis/images")
OUT = Path("/tmp/annot")
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "sheets").mkdir(exist_ok=True)

TW, TH = 1080, 2340
Y0, Y1, X0, X1 = 320, 2160, 280, 780

cats = [("Low", "Low/3cm"), ("Medium", "Medium/7cm"), ("High", "High/17cm")]

for cat, sub in cats:
    files = sorted(p for p in (SRC / sub).glob("*.jpg"))
    print(f"{cat}: {len(files)} images")
    (OUT / cat).mkdir(exist_ok=True)
    rois = []
    for p in files:
        img = cv2.imread(str(p))
        if img is None:
            print("  FAILED TO LOAD:", p)
            continue
        if img.shape[:2] != (TH, TW):
            img = cv2.resize(img, (TW, TH), interpolation=cv2.INTER_AREA if img.shape[0] > TH else cv2.INTER_LINEAR)
        roi = img[Y0:Y1, X0:X1]
        cv2.imwrite(str(OUT / cat / f"{p.stem}.png"), roi)
        cv2.imwrite(str(OUT / cat / f"{p.stem}_full.png"), img)
        rois.append((p.stem, roi))

    # contact sheets: 8 ROIs per sheet, each scaled to width 160
    per_sheet = 8
    w = 160
    h = int(1840 * w / 500)
    for k in range(0, len(rois), per_sheet):
        batch = rois[k:k + per_sheet]
        canvas = np.full((h, w * len(batch) + 10 * (len(batch) - 1), 3), 24, np.uint8)
        for i, (stem, roi) in enumerate(batch):
            s = cv2.resize(roi, (w, h), interpolation=cv2.INTER_AREA)
            canvas[:, i * (w + 10):i * (w + 10) + w] = s
        cv2.imwrite(str(OUT / "sheets" / f"{cat}_sheet{k//per_sheet + 1}.png"), canvas)
        print(f"  sheet {k//per_sheet + 1}: {[b[0] for b in batch]}")
print("done")
