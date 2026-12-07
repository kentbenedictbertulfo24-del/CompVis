
import cv2
import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np
import math


# ==========================================
# SETTINGS
# ==========================================

base = Path("CompVis/images/Low")
results = Path("CompVis/results")

results.mkdir(parents=True, exist_ok=True)

target_width = 1080
target_height = 2340

y_start, y_end = 320, 2160
x_start, x_end = 280, 780


# ==========================================
# MANUALLY VERIFIED WATERLINE COORDINATES
# ==========================================

waterline_reference = {
    "low1": 1410,
    "low2": 1415,
    "low4": 1330,
    "low6": 1342,
    "low7": 1342,
    "low8": 1342,
    "low9": 1265,
    "low10": 1250,
    "low11": 1267,
    "low12": 1292,
    "low13": 1292,
    "low14": 1292,
    "low15": 1292,
    "short": 1292
}


# ==========================================
# LOAD AND PREPROCESS LOW IMAGES
# ==========================================

image_paths = sorted(
    path
    for path in base.rglob("*")
    if path.suffix.lower() in [".jpg", ".jpeg", ".png"]
)

standardized_low = []
low_edges = []
low_projections = []

for image_path in image_paths:

    img = cv2.imread(str(image_path))

    if img is None:
        print(f"Could not load: {image_path.name}")
        continue

    # Standardize image dimensions
    if img.shape[:2] != (target_height, target_width):
        img = cv2.resize(img, (target_width, target_height))

    # Crop ROI
    roi = img[y_start:y_end, x_start:x_end]

    if roi.size == 0:
        print(f"Invalid ROI: {image_path.name}")
        continue

    standardized_low.append((image_path.name, roi))

    # Grayscale
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)

    # Gaussian Blur
    blur = cv2.GaussianBlur(gray, (9, 9), 0)

    # Canny Edge Detection
    edges = cv2.Canny(blur, 50, 150)

    low_edges.append((image_path.name, edges))

    # Horizontal Edge Projection
    projection = np.count_nonzero(edges, axis=1)

    low_projections.append((image_path.name, projection))


print(f"Successfully processed {len(low_edges)} images.")


# ==========================================
# DISPLAY CANNY EDGE DETECTION
# ==========================================

cols = 3
rows = math.ceil(len(low_edges) / cols)

fig, axes = plt.subplots(rows, cols, figsize=(12, rows * 4))
axes = np.array(axes).flatten()

for i, (name, edges) in enumerate(low_edges):

    axes[i].imshow(edges, cmap="gray")
    axes[i].set_title(name)
    axes[i].axis("off")

for i in range(len(low_edges), len(axes)):
    axes[i].axis("off")

plt.suptitle("Low Water Level - Canny Edge Detection")
plt.tight_layout()

plt.savefig(results / "low_canny_edges.png", dpi=200)
plt.show()
plt.close(fig)


# ==========================================
# CHECK MANUAL ANNOTATIONS
# ==========================================

processed_names = {
    Path(name).stem.lower()
    for name, projection in low_projections
}

missing_annotations = processed_names - set(waterline_reference.keys())

print("\nImages without manual waterline annotations:")

if missing_annotations:
    for name in sorted(missing_annotations):
        print(name)
else:
    print("All images have manual annotations.")


# ==========================================
# COMPARE PROJECTIONS WITH MANUAL WATERLINES
# ==========================================

batch_size = 3

for start in range(0, len(low_projections), batch_size):

    batch = low_projections[start:start + batch_size]

    fig, axes = plt.subplots(
        1, len(batch),
        figsize=(15, 6)
    )

    axes = np.array(axes).flatten()

    for i, (name, projection) in enumerate(batch):

        image_name = Path(name).stem.lower()

        # Plot horizontal edge projection
        axes[i].plot(projection, range(len(projection)))

        # Draw manually verified waterline
        if image_name in waterline_reference:

            waterline_y = waterline_reference[image_name]

            axes[i].axhline(
                y=waterline_y,
                color="red",
                linestyle="--",
                label=f"Reference Y={waterline_y}"
            )

            axes[i].legend()

        axes[i].invert_yaxis()
        axes[i].set_title(name)
        axes[i].set_xlabel("Number of White Pixels")
        axes[i].set_ylabel("Image Row (Y)")
        axes[i].grid(True, alpha=0.3)

    batch_number = start // batch_size + 1

    plt.suptitle(
        f"Projection vs. Manual Waterline - Batch {batch_number}"
    )

    plt.tight_layout()

    # Save before displaying
    plt.savefig(
        results / f"low_projection_batch_{batch_number}.png",
        dpi=200
    )

    plt.show()
    plt.close(fig)



# ==========================================
# DISPLAY IMAGES WITH MANUAL WATERLINE
# ==========================================

batch_size = 3

for start in range(0, len(standardized_low), batch_size):

    batch = standardized_low[start:start + batch_size]

    fig, axes = plt.subplots(
        1, len(batch),
        figsize=(12, 8)
    )

    axes = np.array(axes).flatten()

    for i, (name, roi) in enumerate(batch):

        image_name = Path(name).stem.lower()

        # Display original ROI
        display_img = roi.copy()

        # Draw manually verified waterline
        if image_name in waterline_reference:

            waterline_y = waterline_reference[image_name]

            cv2.line(
                display_img,
                (0, waterline_y),
                (display_img.shape[1], waterline_y),
                (0, 0, 255),
                3
            )

            axes[i].set_title(
                f"{name}\nWaterline Y = {waterline_y}"
            )

        else:
            axes[i].set_title(
                f"{name}\nNo reference coordinate"
            )

        # Convert BGR to RGB for Matplotlib
        display_img = cv2.cvtColor(
            display_img,
            cv2.COLOR_BGR2RGB
        )

        axes[i].imshow(display_img)
        axes[i].axis("off")

    batch_number = start // batch_size + 1

    plt.suptitle(
        f"Low Water Level - Manual Waterline Batch {batch_number}"
    )

    plt.tight_layout()

    plt.savefig(
        results / f"low_waterline_batch_{batch_number}.png",
        dpi=200
    )

    plt.show()
    plt.close(fig)


# ==========================================
# WATERLINE COORDINATE ANALYSIS
# ==========================================

coordinates = list(waterline_reference.values())

print("\n========== WATERLINE ANALYSIS ==========")
print(f"Annotated images: {len(coordinates)}")
print(f"Minimum Y: {min(coordinates)}")
print(f"Maximum Y: {max(coordinates)}")
print(f"Average Y: {np.mean(coordinates):.2f}")
print(f"Standard deviation: {np.std(coordinates):.2f}")



# ==========================================
# AUTOMATIC WATERLINE CANDIDATE TEST
# ==========================================

search_range = 100

print("\n========== WATERLINE DETECTION TEST ==========")

for name, projection in low_projections:

    image_name = Path(name).stem.lower()

    if image_name not in waterline_reference:
        continue

    reference_y = waterline_reference[image_name]

    # Define search region around manual waterline
    start_y = max(0, reference_y - search_range)
    end_y = min(len(projection), reference_y + search_range + 1)

    # Find strongest projection peak in search region
    local_projection = projection[start_y:end_y]

    detected_y = start_y + np.argmax(local_projection)

    difference = abs(detected_y - reference_y)

    print(f"\nImage: {name}")
    print(f"Manual waterline: {reference_y}")
    print(f"Detected candidate: {detected_y}")
    print(f"Difference: {difference} pixels")


# ==========================================
# VISUALIZE MANUAL VS DETECTED WATERLINE
# ==========================================

search_range = 100
batch_size = 3

for start in range(0, len(low_edges), batch_size):

    batch = low_edges[start:start + batch_size]

    fig, axes = plt.subplots(
        1, len(batch),
        figsize=(15, 7)
    )

    axes = np.array(axes).flatten()

    for i, (name, edges) in enumerate(batch):

        image_name = Path(name).stem.lower()

        if image_name not in waterline_reference:
            axes[i].imshow(edges, cmap="gray")
            axes[i].set_title(f"{name}\nNo manual reference")
            axes[i].axis("off")
            continue

        reference_y = waterline_reference[image_name]

        projection = np.count_nonzero(edges, axis=1)

        start_y = max(0, reference_y - search_range)
        end_y = min(len(projection), reference_y + search_range + 1)

        local_projection = projection[start_y:end_y]

        detected_y = start_y + np.argmax(local_projection)

        # Display edge image
        axes[i].imshow(edges, cmap="gray")

        # Manual waterline: green
        axes[i].axhline(
            reference_y,
            color="lime",
            linestyle="--",
            linewidth=2,
            label="Manual waterline"
        )

        # Detected candidate: red
        axes[i].axhline(
            detected_y,
            color="red",
            linestyle="--",
            linewidth=2,
            label="Detected candidate"
        )

        axes[i].set_title(
            f"{name}\nManual: {reference_y} | Detected: {detected_y}"
        )

        axes[i].legend(fontsize=8)
        axes[i].axis("off")

    batch_number = start // batch_size + 1

    plt.suptitle(f"Manual vs Detected Waterline - Batch {batch_number}")
    plt.tight_layout()

    plt.savefig(
        results / f"low_detection_comparison_{batch_number}.png",
        dpi=200
    )

    plt.show()
    plt.close(fig)
