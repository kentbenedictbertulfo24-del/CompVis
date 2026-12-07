# Water Level Detection Using Computer Vision

## Project Goal

The goal of this project is to develop a real-time water-level measurement system using computer vision and image processing techniques. The system will use a camera to capture images of a transparent water container, identify the waterline, and estimate the current water level in centimeters.

The project will primarily use Python and OpenCV to process images through techniques such as grayscale conversion, Gaussian blurring, thresholding, and edge detection. The resulting waterline position will then be used to estimate the current water level based on a calibration reference.

The project aims to demonstrate how computer vision can be used to measure water levels without relying on physical water-level sensors.

## Dataset

58 photographs of a transparent container, in three water-level categories:

| Category | Nominal level | Images |
|----------|---------------|--------|
| Low      | ~3 cm         | 20     |
| Medium   | ~7 cm         | 19     |
| High     | ~17 cm        | 19     |

Images live in `images/Low/3cm`, `images/Medium/7cm` and `images/High/17cm`.

## Manual ground-truth annotations

An independent set of manual waterline annotations for all 58 images is provided in
`manual_waterline_annotations.csv`, with one visualization per image in
`results/manual_annotations/`. Each row records the lowest point of the lower/front edge
of the waterline oval (the official reference), both relative to the ROI (`roi_y`) and
in the resized 1080 × 2340 image (`full_image_y = roi_y + 320`), together with a
confidence rating and notes. See `docs/MANUAL_ANNOTATIONS.md` for the methodology,
summary statistics, difficult images and limitations.

## Pipeline settings

- Standard image size: 1080 × 2340
- ROI: x = 280–780, y = 320–2160
- Gaussian blur: 9 × 9
- Canny thresholds: 50 / 150

## Detector evaluation notes

- Images evaluated: 20
- Candidate recall within 5px: 65%
- Candidate recall within 10px: 80%
- Mean closest-candidate error: 10.70px
- Median closest-candidate error: 2px
