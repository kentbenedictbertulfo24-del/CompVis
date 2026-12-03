# Water Level Measurement Using Computer Vision
## Project Development Documentation

**Date:** December 3, 2026

---

## 1. Project Overview

This project aims to develop a real-time water-level measurement system using computer vision. The system will use a camera to observe the water inside a transparent container and apply image processing techniques through Python and OpenCV to identify the water surface.

The detected waterline will eventually be used to estimate the water level in centimeters.

The initial implementation will focus on traditional computer vision techniques rather than machine learning or deep learning.

## 2. Development Environment and Equipment

### 2.1 Hardware and Materials

| Component | Description |
|---|---|
| Smartphone | POCO X8 Pro |
| Camera | Rear-facing smartphone camera |
| Water container | 500 mL Wilkins Pure water bottle |
| Water | Normal transparent drinking water |
| Image storage | Google Drive |
| Development computer | Windows computer |

### 2.2 Software and Tools

| Software / Tool | Purpose |
|---|---|
| Python | Main programming language |
| OpenCV | Image processing and computer vision |
| NumPy | Numerical operations and image data handling |
| Git | Version control |
| GitHub | Project repository and source code management |
| Visual Studio Code | Development environment |
| Google Drive | Image transfer and storage |

## 3. Step 1: GitHub Repository and Project Setup

### Objective

Establish a GitHub repository to organize project files, track development progress, and maintain documentation throughout the project.

### Actions Performed

- Created a GitHub repository for the water-level measurement project.
- Prepared the local project directory.
- Established the initial project structure.
- Committed and pushed the initial project files to GitHub.

### Problems Encountered

During the initial Git setup, executing the `git status` command returned the following error:

`fatal: not a git repository (or any of the parent directories): .git`

This indicated that Git did not recognize the current working directory as a repository.

### Resolution

The repository setup was corrected, and the project was successfully pushed to GitHub.

### Results

The project repository was successfully synchronized with GitHub, providing a centralized location for managing the source code and development documentation.

## 4. Step 2: Initial Image Acquisition

### Objective

Test the smartphone camera's ability to capture images of a transparent water bottle containing water. The captured images will serve as initial samples for future OpenCV image-processing experiments.

### Actions Performed

1. Selected a 500 mL Wilkins Pure water bottle as the initial measurement container.
2. Used normal transparent drinking water as the liquid being observed.
3. Used the rear-facing camera of a POCO X8 Pro smartphone.
4. Captured two photographs of the same water bottle at different water levels.
5. Inspected the photographs to evaluate bottle visibility, water visibility, lighting, reflections, and image quality.

### Image Acquisition Details

| Property | Description |
|---|---|
| Camera device | POCO X8 Pro |
| Camera orientation | Rear-facing camera |
| Container | 500 mL Wilkins Pure water bottle |
| Liquid | Transparent drinking water |
| Number of initial photographs | 2 |
| Water levels | Different levels |
| Image storage | To be organized in the project images folder |

### Initial Image Observations

The two photographs show the same transparent water bottle containing different amounts of water.

The following observations were made:

- The bottle is visible in both photographs.
- The water and its surrounding boundaries can be visually inspected.
- The second photograph provides a closer view of the bottle.
- Reflections and droplets are visible on the bottle's exterior.
- The background contains other objects and visual distractions.
- The bottle has molded horizontal ridges that may be mistaken for the actual waterline during image processing.

### Initial Assessment

The photographs are suitable for preliminary computer vision experiments. However, improvements to the image acquisition setup may be necessary to make waterline detection more reliable.

Recommended improvements include:

- Using a plain and consistent background.
- Keeping the smartphone at a fixed position.
- Maintaining consistent lighting.
- Cleaning the outside of the bottle before capturing images.
- Positioning the camera directly in front of the bottle.

## 5. Initial Dataset Organization and Water-Level Labels

### Objective

Organize the captured water bottle photographs according to their corresponding water levels and establish reference measurements for future computer vision experiments.

### Dataset Organization

The collected photographs were organized into three main categories based on their measured water heights.

| Category | Reference Water Height |
|---|---:|
| Low | 5 cm |
| Medium | 11 cm |
| High | 17.5 cm |

Each category contains a subfolder named after its corresponding water measurement. Images showing the same measured water height are stored together.

### Folder Structure

```text
images/
├── low/
│   └── 5cm/
├── medium/
│   └── 11cm/
└── high/
    └── 17.5cm/
```

### Purpose of the Labels

The recorded water heights will serve as reference values when evaluating the measurements produced by the OpenCV application.

The system's estimated water height will eventually be compared against the manually measured reference height to determine its measurement error.

### Conclusion

The initial dataset has been organized into three water-level categories with corresponding centimeter measurements. This provides a structured foundation for subsequent image-processing experiments and measurement evaluation.

## 6. Problems and Limitations Identified

The following potential challenges were identified during the initial image inspection:

1. **Transparency:** The transparent bottle makes it difficult to distinguish the water surface from the surrounding environment.
2. **Reflections:** Light reflections on the bottle may interfere with edge detection.
3. **Condensation and droplets:** Water droplets on the exterior may create additional edges.
4. **Bottle structure:** Molded horizontal ridges may be confused with the waterline.
5. **Background interference:** Objects behind the bottle may affect image processing.
6. **Camera positioning:** Changes in camera angle and distance may affect measurement consistency.

These are preliminary observations and will be investigated further during experimentation.

## 7. Conclusion

The initial project setup and image acquisition activities were completed. A GitHub repository was established, and two sample photographs were successfully captured using the rear-facing camera of a POCO X8 Pro smartphone.

A 500 mL Wilkins Pure water bottle containing transparent drinking water was selected as the initial experimental container.

The captured photographs provide a starting point for investigating how traditional computer vision techniques can identify the water surface. Further experimentation will focus on image preprocessing, edge detection, and waterline identification.

The next development activities will involve organizing the captured images, examining their properties, and performing preliminary image-processing experiments using Python and OpenCV.

## 8. Evidence and Supporting Materials

The following evidence should be retained with the project documentation:

- Screenshot of the GitHub repository.
- Screenshot of the local project folder structure.
- First original water bottle photograph.
- Second original water bottle photograph.
- Screenshots of future image-processing experiments.





