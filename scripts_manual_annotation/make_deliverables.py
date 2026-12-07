#!/usr/bin/env python3
"""Produce the final deliverables:
  1. manual_waterline_annotations.csv
  2. CompVis/results/manual_annotations/<stem>_annotated.jpg visualizations

Each visualization shows the full resized 1080x2340 image with the ROI
rectangle drawn, the annotated lower/front waterline point marked with a
crosshair + horizontal guide line inside the ROI, and the filename and
coordinates written at the top.
"""
import csv
import json
from pathlib import Path

import cv2
import numpy as np

REPO = Path("/home/z/my-project/CompVis")
OUTDIR = REPO / "results" / "manual_annotations"
OUTDIR.mkdir(parents=True, exist_ok=True)
TABLE = json.load(open("/tmp/annot/final_table.json"))

TW, TH = 1080, 2340
Y0, Y1, X0, X1 = 320, 2160, 280, 780

CATDIR = {"Low": "images/Low/3cm", "Medium": "images/Medium/7cm", "High": "images/High/17cm"}
FINDSTEM = {}
for cat, sub in CATDIR.items():
    for p in (REPO / sub).glob("*.jpg"):
        FINDSTEM[(cat, p.stem)] = p

rows = []
for key in sorted(TABLE):
    v = TABLE[key]
    cat, stem = key.split("__", 1)
    src = FINDSTEM[(cat, stem)]
    img = cv2.imread(str(src))
    if img is None:
        raise RuntimeError(f"cannot read {src}")
    if img.shape[:2] != (TH, TW):
        img = cv2.resize(img, (TW, TH), interpolation=cv2.INTER_AREA if img.shape[0] > TH else cv2.INTER_LINEAR)

    fy = v["full_image_y"]
    cx = (X0 + X1) // 2  # marker x: middle of ROI
    vis = img.copy()

    # ROI rectangle
    cv2.rectangle(vis, (X0, Y0), (X1, Y1), (0, 255, 255), 3)

    # horizontal guide line across ROI at the annotated waterline
    cv2.line(vis, (X0, fy), (X1, fy), (0, 0, 255), 4)
    # crosshair marker at the annotated point
    cv2.drawMarker(vis, (cx, fy), (0, 0, 255), cv2.MARKER_CROSS, 60, 6)
    cv2.drawMarker(vis, (cx, fy), (255, 255, 255), cv2.MARKER_CROSS, 40, 3)

    # header band with text
    cv2.rectangle(vis, (0, 0), (TW, 110), (0, 0, 0), -1)
    txt1 = f"{src.name}  [{cat}]  confidence: {v['confidence']}"
    txt2 = f"roi_y = {v['roi_y']}   full_image_y = {fy}   (ROI: x 280-780, y 320-2160)"
    cv2.putText(vis, txt1, (20, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(vis, txt2, (20, 85), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 2, cv2.LINE_AA)

    out = OUTDIR / f"{stem}_annotated.jpg"
    cv2.imwrite(str(out), vis, [cv2.IMWRITE_JPEG_QUALITY, 90])
    rows.append({
        "filename": src.name,
        "category": cat,
        "roi_y": v["roi_y"],
        "full_image_y": fy,
        "confidence": v["confidence"],
        "notes": v["notes"] if v["notes"] else "verified visual annotation",
    })

csv_path = REPO / "manual_waterline_annotations.csv"
with open(csv_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["filename", "category", "roi_y", "full_image_y", "confidence", "notes"])
    w.writeheader()
    for r in sorted(rows, key=lambda r: (r["category"], r["filename"])):
        w.writerow(r)
print(f"wrote {csv_path} ({len(rows)} rows)")
print(f"wrote {len(list(OUTDIR.glob('*.jpg')))} visualization images to {OUTDIR}")
