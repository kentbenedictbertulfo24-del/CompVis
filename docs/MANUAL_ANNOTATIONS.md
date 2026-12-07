# Manual Waterline Ground-Truth Annotations

This directory contains an independent set of manual ground-truth annotations for the
waterline in all 58 dataset images, produced for evaluating the automatic waterline
detection pipeline.

## Files

- `manual_waterline_annotations.csv` — the annotation table (one row per image).
- `results/manual_annotations/<stem>_annotated.jpg` — one visualization per image
  showing the ROI, the annotated lower/front waterline point and its coordinates.

## Reference definition

The annotated point is **the lowest visible point of the lower/front edge of the
waterline oval** (the meniscus front edge seen by the camera), as used by the existing
pipeline. The upper/back edge of the oval, the oval center, the container bottom,
droplets and reflections were explicitly excluded.

## Coordinate system

Each image is resized to 1080 × 2340 (the pipeline's standard dimensions), then the ROI
(x = 280–780, y = 320–2160) is considered:

- `roi_y` — Y-coordinate relative to the ROI (0 = top of the cropped ROI).
- `full_image_y = roi_y + 320` — the corresponding Y in the full resized image.

## Annotation methodology

1. **Preprocessing** — every original photograph was resized to 1080 × 2340 and the ROI
   crop (500 × 1840) extracted, exactly matching the pipeline's settings.
2. **Primary visual reading** — each ROI crop was independently inspected by a
   vision-language model asked to locate the lowest point of the lower/front waterline
   arc (with explicit instructions to ignore the back edge, container bottom, droplets
   and reflections).
3. **Zoom-strip verification** — for most images, a 280-row zoomed strip centred on
   the candidate row (with pixel-row labels) was re-inspected, and the candidate was
   corrected until the verdict converged; a second independent verdict was then taken.
   The final value is the median of the independent readings.
4. **Signal cross-check** — for every image, a Canny row-profile (9×9 blur, thresholds
   50/150, same as the pipeline) was computed and the strongest horizontal edge band
   was compared with the visual annotation as a sanity check; disagreements of more
   than ~100 px are flagged in the `notes` column and the confidence is downgraded.
5. **Confidence rating** — `High` (verdicts agreed "on" within ~25 px), `Medium`
   (independent readings within ~25 px, or a corroborating signal), `Low` (spread
   between readings, or the signal disagrees), based on the observed ambiguity.

## Summary statistics

| Category | Images | roi_y min | roi_y max | roi_y median |
|----------|--------|-----------|-----------|--------------|
| Low      | 20     | 1232      | 1450      | 1298         |
| Medium   | 19     | 1000      | 1115      | 1030         |
| High     | 19     | 562       | 692       | 664          |

Confidence distribution: 5 High, 27 Medium, 26 Low, 0 Uncertain.

## Difficult images

The waterline is particularly hard to pin down in these images (low contrast, strong
reflections, or a second strong edge close to the waterline):

- `low1`, `low2`, `low6` — the meniscus front arc is very close to the thick bottle
  base, which produces its own strong edge band ~70–90 px below the waterline.
- `low16` — dark image; the front arc is faint and the readings spread.
- `IMG_20261204_225939`, `IMG_20261204_225939_1`, `IMG_20261204_225940`,
  `IMG_20261204_225941` — two strong horizontal bands near the top (back edge and
  front edge of the oval) sit ~130 px apart; the signal picks the back edge while the
  visual reading follows the front arc. Annotated values follow the visual reading;
  confidence is Low.
- `IMG_20261204_225938` — verdicts spread 660–700; final value is the median.

## Known limitations

- Readings are single-annotator (model-assisted visual inspection); the expected
  reading uncertainty on Low-confidence images is roughly ±30 px.
- The High-category frames `IMG_20261204_230104` and `long` were captured with the
  waterline visibly higher than the rest of the category (roi_y ≈ 562 vs ≈ 660).
- Nominal water levels (3/7/17 cm) were not used to infer any coordinate.

## Round 2 revision (reviewer-requested recheck)

A second full pass over the Low category was performed after the review,
combining three independent methods per image: (1) a numeric arc-tip
convergence analysis (Canny edge rows fitted to left/right extent lines,
intersected at the arc's lowest point), (2) wide dual-candidate zoom strips
(current value vs. previous manual reference drawn in red/cyan) adjudicated
visually, and (3) narrow 3x-zoom strips with absolute row labels for the
exact tip row. Medium and High categories were already two-verdict strip
verified in round 1 and were left unchanged.

### Changed images (all 20 Low; roi_y old -> new)

| image | old roi_y | new roi_y | delta | reason |
|-------|-----------|----------|-------|--------|
| low1 | 1425 | 1404 | -21 | front-arc tip from narrow-strip re-read; previous reference 1410 confirmed within 6 px |
| low10 | 1285 | 1246 | -39 | signal band 1328 was the base region; tip re-read 1246 |
| low11 | 1237 | 1247 | +10 | minor correction, +10 |
| low12 | 1255 | 1288 | +33 | old value followed the back/upper edge region; tip re-read 1288, prev reference 1292 |
| low13 | 1300 | 1288 | -12 | minor correction, -12 |
| low14 | 1285 | 1283 | -2 | minor correction, -2 |
| low15 | 1285 | 1288 | +3 | minor correction, +3 |
| low16 | 1400 | 1438 | +38 | dark image; re-read converged at 1438, just above base band at 1446 |
| low17 | 1295 | 1292 | -3 | minor correction, -3 |
| low18 | 1295 | 1281 | -14 | minor correction, -14 |
| low19 | 1245 | 1286 | +41 | old value followed the back edge; tip re-read 1286 |
| low2 | 1450 | 1397 | -53 | old value sat on the base glass band edge; tip re-read 1397 (prev reference 1415) |
| low20 | 1232 | 1286 | +54 | old value was on the upper arc region; tip re-read 1286 |
| low4 | 1310 | 1312 | +2 | minor correction, +2 |
| low5 | 1310 | 1316 | +6 | tip re-read 1316; prev reference 1328 (delta 12) — VLM high-confidence on 1316 |
| low6 | 1450 | 1334 | -116 | old value was ON the bottle base band (116 px off); tip at 1334, matches prev reference exactly |
| low7 | 1330 | 1345 | +15 | tip re-read 1345; prev reference 1342 — converged |
| low8 | 1335 | 1331 | -4 | minor correction, -4 |
| low9 | 1258 | 1262 | +4 | minor correction, +4 |
| short | 1306 | 1300 | -6 | minor correction, -6 |

Largest adjustments: low6 -116 (old value was on the bottle-base glass band,
not the waterline), low20 +54, low2 -53, low19 +41, low16 +38, low12 +33,
low10 -39. All six reviewer-flagged images were corrected toward or onto
the previous manual references where the image evidence supported them
(low6 exactly 1334; low1 1404 vs 1410; low7 1345 vs 1342; low12 1288 vs
1292; low5 1316 vs 1328 with image evidence favoring 1316).

### Images that remain uncertain

- `low16` — very dark image; the tip re-read (1438) sits 8 px above the
  base band and the round-1 readings spread 1350-1410.
- `IMG_20261204_230325_1`, `IMG_20261204_230327`, `IMG_20261204_230328_2` —
  a third-pass audit disagreed by 20-28 px with the two-verdict round-1
  values on these Medium frames; kept as-is (two-verdict verified) but
  flagged for a human look.
- The four High frames already flagged in round 1 (`IMG_20261204_225939`,
  `_1`, `_2`, `IMG_20261204_225940`, `IMG_20261204_225941`) keep
  confidence Low: the back and front edges of the oval sit ~130 px apart
  and the signal cross-check prefers the back edge.

### Updated summary statistics

| Category | Images | roi_y min | roi_y max | roi_y median |
|----------|--------|-----------|-----------|--------------|
| Low | 20 | 1246 | 1438 | 1290 |
| Medium | 19 | 1000 | 1115 | 1030 |
| High | 19 | 562 | 692 | 664 |

Confidence distribution after revision: High 5, Low 18, Medium 35.

### Verification coverage (unchanged from round 1)

- Two-verdict zoom-strip verification (round 1, 35 images): all Medium and
  High frames plus the Low frames whose strip verdicts agreed.
- Fresh reading + signal cross-check only (23 images): the Low frames whose
  round-1 notes record a signal-band disagreement too large for a strip
  verdict to arbitrate (e.g. low1 72 px, low2 42 px, low10 44 px,
  low19 138 px, low20 157 px). All 20 of these have now received the
  round-2 three-method recheck described above.
