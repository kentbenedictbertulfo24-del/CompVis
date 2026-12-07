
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

# Region of interest
y_start, y_end = 320, 2160
x_start, x_end = 280, 780

# Candidate detection
candidate_count = 5
min_distance = 15
smoothing_window = 5

# Container boundary estimation
top_search_ratio = 0.40
bottom_search_ratio = 0.60

# Evaluation
evaluation_tolerances = [5, 10, 15]
batch_size = 3


# ==========================================
# MANUAL REFERENCES
# EVALUATION ONLY
# ==========================================

waterline_reference = {
    "low1": 1410,
    "low2": 1415,
    "low4": 1330,
    "low5": 1328,
    "low6": 1334,
    "low7": 1342,
    "low8": 1342,
    "low9": 1265,
    "low10": 1250,
    "low11": 1267,
    "low12": 1292,
    "low13": 1292,
    "low14": 1292,
    "low15": 1292,
    "low16": 1292,
    "low17": 1292,
    "low18": 1292,
    "low19": 1292,
    "low20": 1292,
    "short": 1292
}


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def smooth_projection(projection, window=5):

    kernel = np.ones(window) / window

    return np.convolve(
        projection,
        kernel,
        mode="same"
    )


def find_candidates(
    projection,
    top_n=5,
    min_distance=15
):

    peaks = []

    # Find local maxima
    for y in range(1, len(projection) - 1):

        if (
            projection[y] >= projection[y - 1]
            and projection[y] >= projection[y + 1]
        ):
            peaks.append(y)

    # Sort strongest peaks first
    peaks = sorted(
        peaks,
        key=lambda y: projection[y],
        reverse=True
    )

    selected = []

    # Keep peaks separated by minimum distance
    for y in peaks:

        if all(
            abs(y - selected_y) >= min_distance
            for selected_y in selected
        ):
            selected.append(int(y))

        if len(selected) == top_n:
            break

    return selected


def estimate_container_boundaries(projection):

    roi_height = len(projection)

    # Search for the top boundary in the upper region
    top_limit = int(roi_height * top_search_ratio)

    top_region = projection[:top_limit]

    top_y = int(np.argmax(top_region))

    # Search for the bottom boundary in the lower region
    bottom_start = int(roi_height * bottom_search_ratio)

    bottom_region = projection[bottom_start:]

    bottom_y = (
        bottom_start
        + int(np.argmax(bottom_region))
    )

    return top_y, bottom_y


# ==========================================
# LOAD AND PREPROCESS IMAGES
# ==========================================

image_paths = sorted(
    path
    for path in base.rglob("*")
    if path.suffix.lower() in [".jpg", ".jpeg", ".png"]
)

low_edges = []
low_projections = []
low_section_projections = {}
low_container_boundaries = {}

print("========== IMAGE PROCESSING ==========")

for image_path in image_paths:

    img = cv2.imread(str(image_path))

    if img is None:
        print(f"Could not load: {image_path.name}")
        continue

    # Standardize image dimensions
    if img.shape[:2] != (target_height, target_width):

        img = cv2.resize(
            img,
            (target_width, target_height)
        )

    # Extract ROI
    roi = img[
        y_start:y_end,
        x_start:x_end
    ]

    if roi.size == 0:
        print(f"Invalid ROI: {image_path.name}")
        continue

    # Convert to grayscale
    gray = cv2.cvtColor(
        roi,
        cv2.COLOR_BGR2GRAY
    )

    # Apply Gaussian blur
    blur = cv2.GaussianBlur(
        gray,
        (9, 9),
        0
    )

    # Canny edge detection
    edges = cv2.Canny(
        blur,
        50,
        150
    )

    low_edges.append(
        (image_path.name, edges)
    )

    # ======================================
    # HORIZONTAL EDGE PROJECTION
    # ======================================

    projection = np.count_nonzero(
        edges,
        axis=1
    )

    smoothed_projection = smooth_projection(
        projection,
        smoothing_window
    )

    low_projections.append(
        (
            image_path.name,
            projection,
            smoothed_projection
        )
    )

    # ======================================
    # DIVIDE ROI INTO FIVE SECTIONS
    # ======================================

    sections = np.array_split(
        edges,
        5,
        axis=1
    )

    section_projections = []

    for section in sections:

        section_projection = np.count_nonzero(
            section,
            axis=1
        )

        section_projections.append(
            section_projection
        )

    low_section_projections[image_path.name] = (
        section_projections
    )

    # ======================================
    # ESTIMATE CONTAINER BOUNDARIES
    # ======================================

    top_y, bottom_y = estimate_container_boundaries(
        smoothed_projection
    )

    low_container_boundaries[image_path.name] = (
        top_y,
        bottom_y
    )


print(
    f"Successfully processed {len(low_edges)} images."
)


# ==========================================
# SECTION PROJECTION VERIFICATION
# ==========================================

print("\n========== SECTION PROJECTION CHECK ==========")

for image_name, sections in low_section_projections.items():

    print(
        f"{image_name}: "
        f"{len(sections)} sections saved"
    )


# ==========================================
# CONTAINER BOUNDARY ESTIMATES
# ==========================================

print("\n========== CONTAINER BOUNDARY ESTIMATES ==========")

for name, (top_y, bottom_y) in low_container_boundaries.items():

    container_height = bottom_y - top_y

    print(
        f"{name}: "
        f"Top={top_y}, "
        f"Bottom={bottom_y}, "
        f"Height={container_height}"
    )


# ==========================================
# CHECK MANUAL ANNOTATION COVERAGE
# ==========================================

processed_names = {
    Path(name).stem.lower()
    for name, _, _ in low_projections
}

missing_annotations = (
    processed_names - set(waterline_reference.keys())
)

extra_annotations = (
    set(waterline_reference.keys()) - processed_names
)

print("\n========== ANNOTATION CHECK ==========")

if missing_annotations:

    print("Images without manual annotations:")

    for name in sorted(missing_annotations):
        print(name)

else:
    print("All processed images have manual annotations.")


if extra_annotations:

    print("\nReferences without matching image files:")

    for name in sorted(extra_annotations):
        print(name)


# ==========================================
# AUTOMATIC CANDIDATE DETECTION
# NO MANUAL REFERENCES USED
# ==========================================

detected_candidates = []

print("\n========== AUTOMATIC CANDIDATE DETECTION ==========")

for name, projection, smoothed_projection in low_projections:

    candidates = find_candidates(
        smoothed_projection,
        top_n=candidate_count,
        min_distance=min_distance
    )

    detected_candidates.append(
        (name, candidates)
    )

    print(f"\nImage: {name}")

    for rank, y in enumerate(candidates, start=1):

        strength = smoothed_projection[y]

        print(
            f"Candidate {rank}: "
            f"Y = {y}, "
            f"Edge strength = {strength:.2f}"
        )


# ==========================================
# OFFLINE CANDIDATE EVALUATION
# MANUAL REFERENCES USED ONLY HERE
# ==========================================

print("\n========== OFFLINE CANDIDATE EVALUATION ==========")

evaluation_results = []

for name, candidates in detected_candidates:

    image_name = Path(name).stem.lower()

    if image_name not in waterline_reference:
        continue

    reference_y = waterline_reference[image_name]

    if not candidates:

        print(f"{name}: No candidates generated.")

        evaluation_results.append({
            "name": name,
            "reference": reference_y,
            "closest_candidate": None,
            "error": None
        })

        continue

    # Compare candidates against the manual reference
    differences = [
        abs(candidate - reference_y)
        for candidate in candidates
    ]

    closest_index = int(np.argmin(differences))

    closest_candidate = candidates[closest_index]
    closest_error = differences[closest_index]

    evaluation_results.append({
        "name": name,
        "reference": reference_y,
        "closest_candidate": closest_candidate,
        "error": closest_error
    })

    print(
        f"{name}: "
        f"Reference={reference_y}, "
        f"Closest candidate={closest_candidate}, "
        f"Error={closest_error}px"
    )


# ==========================================
# CANDIDATE RECALL AT DIFFERENT TOLERANCES
# ==========================================

print("\n========== CANDIDATE RECALL SUMMARY ==========")

valid_results = [
    result
    for result in evaluation_results
    if result["error"] is not None
]

total = len(evaluation_results)

print(
    f"Images with matching references: {total}"
)

for tolerance in evaluation_tolerances:

    successful = sum(
        result["error"] <= tolerance
        for result in valid_results
    )

    evaluated = len(valid_results)

    recall = (
        successful / evaluated * 100
        if evaluated > 0
        else 0
    )

    print(
        f"Within {tolerance}px: "
        f"{successful}/{evaluated} "
        f"({recall:.2f}%)"
    )


# ==========================================
# CLOSEST-CANDIDATE ERROR STATISTICS
# ==========================================

errors = [
    result["error"]
    for result in valid_results
]

print("\n========== CANDIDATE DISTANCE STATISTICS ==========")

if errors:

    print(f"Images evaluated: {len(errors)}")

    print(
        f"Mean closest-candidate error: "
        f"{np.mean(errors):.2f}px"
    )

    print(
        f"Median closest-candidate error: "
        f"{np.median(errors):.2f}px"
    )

    print(
        f"Maximum closest-candidate error: "
        f"{np.max(errors)}px"
    )

    print(
        f"Images with exact candidate: "
        f"{sum(error == 0 for error in errors)}/{len(errors)}"
    )

else:

    print("No valid evaluation results.")


# ==========================================
# DISPLAY CANNY EDGE DETECTION
# ==========================================

if low_edges:

    cols = 3
    rows = math.ceil(len(low_edges) / cols)

    fig, axes = plt.subplots(
        rows,
        cols,
        figsize=(12, rows * 4)
    )

    axes = np.array(axes).flatten()

    for i, (name, edges) in enumerate(low_edges):

        axes[i].imshow(
            edges,
            cmap="gray"
        )

        axes[i].set_title(name)
        axes[i].axis("off")

    for i in range(len(low_edges), len(axes)):
        axes[i].axis("off")

    plt.suptitle(
        "Low Water Level - Canny Edge Detection"
    )

    plt.tight_layout()

    plt.savefig(
        results / "low_canny_edges.png",
        dpi=200
    )

    plt.close(fig)


# ==========================================
# VISUALIZE AUTOMATIC CANDIDATES
# WITH CONTAINER BOUNDARIES
# ==========================================

for start in range(0, len(low_edges), batch_size):

    batch = low_edges[start:start + batch_size]

    fig, axes = plt.subplots(
        1,
        len(batch),
        figsize=(15, 8)
    )

    axes = np.atleast_1d(axes).flatten()

    for i, (name, edges) in enumerate(batch):

        candidates = detected_candidates[start + i][1]

        top_y, bottom_y = low_container_boundaries[name]

        axes[i].imshow(
            edges,
            cmap="gray"
        )

        # Draw automatic candidates
        for rank, y in enumerate(candidates, start=1):

            axes[i].axhline(
                y=y,
                color="red",
                linestyle="--",
                linewidth=1.5,
                label=f"Candidate {rank}: Y={y}"
            )

        # Draw estimated container top
        axes[i].axhline(
            y=top_y,
            color="cyan",
            linestyle="-",
            linewidth=2,
            label="Estimated container top"
        )

        # Draw estimated container bottom
        axes[i].axhline(
            y=bottom_y,
            color="yellow",
            linestyle="-",
            linewidth=2,
            label="Estimated container bottom"
        )

        axes[i].set_title(name)
        axes[i].legend(fontsize=7)
        axes[i].axis("off")

    batch_number = start // batch_size + 1

    plt.suptitle(
        f"Automatic Candidates and Container Boundaries - Batch {batch_number}"
    )

    plt.tight_layout()

    plt.savefig(
        results / f"low_automatic_candidates_{batch_number}.png",
        dpi=200
    )

    plt.close(fig)


# ==========================================
# VISUALIZE MANUAL REFERENCES VS CANDIDATES
# OFFLINE EVALUATION ONLY
# ==========================================

for start in range(0, len(low_edges), batch_size):

    batch = low_edges[start:start + batch_size]

    fig, axes = plt.subplots(
        1,
        len(batch),
        figsize=(15, 8)
    )

    axes = np.atleast_1d(axes).flatten()

    for i, (name, edges) in enumerate(batch):

        image_name = Path(name).stem.lower()

        candidates = detected_candidates[start + i][1]

        axes[i].imshow(
            edges,
            cmap="gray"
        )

        # Draw automatic candidates
        for rank, y in enumerate(candidates, start=1):

            axes[i].axhline(
                y=y,
                color="red",
                linestyle="--",
                linewidth=1,
                label=f"Candidate {rank}"
            )

        # Draw manual reference for evaluation
        if image_name in waterline_reference:

            reference_y = waterline_reference[image_name]

            axes[i].axhline(
                y=reference_y,
                color="lime",
                linestyle="-",
                linewidth=2,
                label="Manual reference"
            )

        axes[i].set_title(name)
        axes[i].legend(fontsize=7)
        axes[i].axis("off")

    batch_number = start // batch_size + 1

    plt.suptitle(
        f"Offline Evaluation - Batch {batch_number}"
    )

    plt.tight_layout()

    plt.savefig(
        results / f"low_offline_evaluation_{batch_number}.png",
        dpi=200
    )

    plt.close(fig)


# ==========================================
# PROCESSING COMPLETE
# ==========================================

print("\n========== PROCESSING COMPLETE ==========")

print(
    f"Images processed: {len(low_edges)}"
)

print(
    f"Results saved in: {results}"
)
