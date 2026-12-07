# Water Level Detection Using Computer Vision
## Progress Documentation: Image Inspection and Preprocessing

**Date:** December 2, 2026  
**Project:** Water Level Detection Using OpenCV and Python

---

## 1. Project Overview

The project aims to develop a simple water-level measurement system using computer vision. A camera captures images of a transparent water container, and image processing techniques will be used to identify the water surface and eventually estimate its height in centimeters.

The project uses Python and OpenCV for image processing, with Matplotlib for displaying and comparing images.

The current work focuses on inspecting the collected dataset and performing initial preprocessing experiments.

## 2. Dataset Organization

The collected dataset contains 55 images divided into three water-level categories.

| Category | Actual Water Level | Number of Images |
|---|---:|---:|
| Low | 5 cm | 26 |
| Medium | 11 cm | 16 |
| High | 17.5 cm | 13 |
| **Total** | | **55** |

The images are organized according to their corresponding water measurements.

```text
CompVis/
└── images/
    ├── high/
    │   └── 17.5cm/
    ├── medium/
    │   └── 11cm/
    └── low/
        └── 5cm/
```

The bottle was kept in the same position during image acquisition.

## 3. Python Libraries

The following libraries were imported for the initial experiments:

```python
import cv2
import matplotlib.pyplot as plt
from pathlib import Path
```

**Library purposes:**

- `cv2`: Used for image loading and processing through OpenCV.
- `matplotlib.pyplot`: Used for displaying and comparing images.
- `pathlib.Path`: Imported for possible file and directory path handling.

## 4. Initial Image Loading and Inspection

The first experiment involved loading one image from the high water-level dataset using `cv2.imread()`.

Example:

```python
img = cv2.imread(
    'CompVis/images/high/17.5cm/IMG_20261203_220347.jpg'
)
```

The image was then displayed using Matplotlib:

```python
plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
plt.show()
```

### Explanation

OpenCV loads color images in BGR format by default, while Matplotlib expects RGB format for normal color display.

The `cv2.cvtColor()` function converts the image from BGR to RGB using `cv2.COLOR_BGR2RGB`.

This allows the image to display with its correct colors.

## 5. Comparing the Three Water Levels

After successfully displaying an individual image, the experiment was expanded to load one image from each water-level category.

```python
imgH = cv2.imread(
    'CompVis/images/high/17.5cm/IMG_20261203_220358.jpg'
)

imgM = cv2.imread(
    'CompVis/images/medium/11cm/IMG_20261203_220626.jpg'
)

imgL = cv2.imread(
    'CompVis/images/low/5cm/IMG_20261203_221704.jpg'
)
```

The three images were displayed side by side using Matplotlib subplots.

```python
fig, axes = plt.subplots(1, 3, figsize=(15, 6))

axes[0].imshow(cv2.cvtColor(imgH, cv2.COLOR_BGR2RGB))
axes[1].imshow(cv2.cvtColor(imgM, cv2.COLOR_BGR2RGB))
axes[2].imshow(cv2.cvtColor(imgL, cv2.COLOR_BGR2RGB))

axes[0].set_title("High - 17.5 cm")
axes[1].set_title("Medium - 11 cm")
axes[2].set_title("Low - 5 cm")

plt.tight_layout()
plt.show()
```

### Explanation

- `plt.subplots(1, 3)` creates one row containing three plotting areas.
- `figsize=(15, 6)` controls the overall figure dimensions.
- `axes[0]`, `axes[1]`, and `axes[2]` refer to the individual plotting areas.
- `imshow()` displays an image inside a plotting area.
- `set_title()` assigns a title to each image.
- `tight_layout()` adjusts spacing between the images.

### Image Dimensions

The dimensions of the three images were inspected using their `.shape` attribute.

Output:

```text
High: (4056, 1872, 3)
Medium: (4056, 1872, 3)
Low: (4056, 1872, 3)
```

All three images have the same dimensions:

- Height: 4056 pixels
- Width: 1872 pixels
- Channels: 3 (color channels)

**Decision:** Resizing was skipped because the current image resolution was considered suitable for the initial experiments.

## 6. Grayscale Conversion

The next experiment involved converting the original color images into grayscale.

The following code was used:

```python
grayH = cv2.cvtColor(imgH, cv2.COLOR_BGR2GRAY)
grayM = cv2.cvtColor(imgM, cv2.COLOR_BGR2GRAY)
grayL = cv2.cvtColor(imgL, cv2.COLOR_BGR2GRAY)
```

### Explanation

The `cv2.cvtColor()` function converts an image from one color space to another.

In this experiment, `cv2.COLOR_BGR2GRAY` converts the original BGR image into a single-channel grayscale image.

Grayscale represents image intensity rather than separate red, green, and blue color values.

This is useful because the upcoming image-processing operations will focus on differences in brightness and intensity, particularly around the water surface.

### Displaying Grayscale Images

The images were displayed side by side:

```python
fig, axes = plt.subplots(1, 3, figsize=(15, 6))

axes[0].imshow(grayH, cmap='gray')
axes[1].imshow(grayM, cmap='gray')
axes[2].imshow(grayL, cmap='gray')

axes[0].set_title("GRAY - High - 17.5 cm")
axes[1].set_title("GRAY - Medium - 11 cm")
axes[2].set_title("GRAY - Low - 5 cm")

plt.tight_layout()
plt.show()
```

### Understanding `cmap='gray'`

The `cmap` parameter stands for colormap. It controls how numerical pixel values are represented visually.

Using `cmap='gray'` tells Matplotlib to display lower intensity values as darker shades and higher intensity values as lighter shades.

The `cmap` argument belongs inside `imshow()`, not `plt.show()`.

### Observation

The grayscale images successfully displayed all three water levels.

The water surface, bottle structure, reflections, and horizontal molded ridges remained visible.

## 7. Gaussian Blur

After grayscale conversion, Gaussian Blur was introduced as the next preprocessing technique.

Gaussian Blur is used to smooth images and reduce small variations in pixel intensity.

It works by applying a Gaussian-weighted calculation to neighboring pixels using a kernel.

This can help reduce small details and noise that might interfere with later edge detection.

### Initial Gaussian Blur Experiment

The first experiment used a 5 × 5 kernel.

```python
blurH = cv2.GaussianBlur(grayH, (5, 5), 0)
blurM = cv2.GaussianBlur(grayM, (5, 5), 0)
blurL = cv2.GaussianBlur(grayL, (5, 5), 0)
```

### Explanation of the Function

```python
cv2.GaussianBlur(src, ksize, sigmaX)
```

| Parameter | Explanation |
|---|---|
| `src` | The input image |
| `ksize` | Kernel dimensions |
| `sigmaX` | Gaussian standard deviation along the horizontal direction |

For the initial experiment:

- `grayH`, `grayM`, and `grayL` were used as input images.
- `(5, 5)` specified a 5 × 5 kernel.
- `0` allowed OpenCV to calculate the Gaussian standard deviation automatically.

The resulting images were stored separately in `blurH`, `blurM`, and `blurL`. The original grayscale images were preserved.

### Displaying the Blurred Images

```python
fig, axes = plt.subplots(1, 3, figsize=(15, 6))

axes[0].imshow(blurH, cmap='gray')
axes[1].imshow(blurM, cmap='gray')
axes[2].imshow(blurL, cmap='gray')

axes[0].set_title("BLUR - High - 17.5 cm")
axes[1].set_title("BLUR - Medium - 11 cm")
axes[2].set_title("BLUR - Low - 5 cm")

plt.tight_layout()
plt.show()
```

## 8. Gaussian Blur Kernel Comparison

After the initial 5 × 5 experiment, additional kernel sizes were tested to observe how different levels of smoothing affected the visibility of the waterline.

Three kernel sizes were compared:

| Kernel Size | Smoothing Strength | Purpose |
|---|---|---|
| 5 × 5 | Mild | Preserve most fine details |
| 15 × 15 | Moderate | Apply stronger smoothing |
| 35 × 35 | Heavy | Observe the effect of substantial smoothing |

The same high, medium, and low images were used for comparison.

### Observations

**5 × 5 Kernel**

The image received mild smoothing. Most of the original details, reflections, and bottle ridges remained visible.

**15 × 15 Kernel**

The smoothing became more noticeable. Some smaller details and reflections became less distinct.

**35 × 35 Kernel**

The image became considerably smoother. Some bottle details and horizontal ridges became softer.

However, the project developer observed that the waterline appeared most prominent when using the 35 × 35 kernel.

### Current Interpretation

The 35 × 35 kernel may be useful because stronger smoothing can reduce surrounding visual details and make the waterline easier to distinguish.

However, visual prominence alone does not confirm better detection accuracy.

The different kernel sizes will be evaluated further using Canny Edge Detection to determine which one preserves the waterline while reducing unwanted edges.

**Current decision:** Keep all three Gaussian Blur versions for the next experiment. Do not finalize the kernel size yet.

## 9. Current Project Progress

| Activity | Status |
|---|---|
| Dataset collection | Completed |
| Dataset organization | Completed |
| Importing required libraries | Completed |
| Loading images with OpenCV | Completed |
| Displaying images with Matplotlib | Completed |
| Inspecting image dimensions | Completed |
| Resizing | Skipped |
| Grayscale conversion | Completed |
| Initial Gaussian Blur | Completed |
| Comparing Gaussian kernel sizes | Completed |
| Canny Edge Detection | Not yet started |

## 10. Next Experiment: Canny Edge Detection

The next planned experiment is Canny Edge Detection.

Canny is an edge-detection algorithm that identifies significant intensity changes in an image.

For this project, the objective is to examine whether the waterline can be distinguished from other edges, such as:

- Horizontal molded ridges on the bottle.
- Reflections on the bottle surface.
- Edges around the bottle itself.
- The actual water surface.

The next experiment will compare Canny results from the 5 × 5, 15 × 15, and 35 × 35 Gaussian Blur versions.

The goal is to determine which preprocessing combination makes the waterline easiest to identify.

---

## 11. Conclusion

The initial image inspection and preprocessing experiments were successfully completed.

The dataset was loaded and displayed using OpenCV and Matplotlib. All three sample images had identical dimensions of 4056 × 1872 pixels, so resizing was not necessary for the initial experiments.

Grayscale conversion was performed to simplify the images and prepare them for intensity-based processing.

Gaussian Blur was then applied using three different kernel sizes. The initial observations suggest that the 35 × 35 kernel makes the waterline appear more prominent, although its actual usefulness for edge detection still needs to be evaluated.

The next stage will focus on Canny Edge Detection to examine the visibility and consistency of the waterline across the different water levels.