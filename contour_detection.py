
import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# IMAGE DIRECTORY
# ==========================================

image_folder = Path("CompVis/images/Low/3cm")

image_files = sorted(image_folder.glob("*.jpg"))

print(f"Images found: {len(image_files)}")

# ==========================================
# MATPLOTLIB BACKEND CHECK
# ==========================================

print("Matplotlib backend:", plt.get_backend())

# ==========================================
# CHECK IMAGE AVAILABILITY
# ==========================================

if len(image_files) == 0:
    print("Error: No images found in the specified folder.")
    exit()

# ==========================================
# LOAD IMAGE
# ==========================================

image_path = image_files[0]

image = cv2.imread(str(image_path))

if image is None:
    print("Error: Image could not be loaded.")
    exit()

print(f"Loaded image: {image_path.name}")
print(f"Original dimensions: {image.shape}")

# ==========================================
# DISPLAY ORIGINAL IMAGE
# ==========================================

image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

plt.figure(figsize=(8, 10))
plt.imshow(image_rgb)
plt.title(f"Original Image: {image_path.name}")
plt.axis("off")
plt.tight_layout()

print("Attempting to display image...")

plt.show()

print("Image display section completed.")
