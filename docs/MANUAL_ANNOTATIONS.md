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
