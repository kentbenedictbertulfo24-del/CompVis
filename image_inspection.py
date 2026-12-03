import cv2
import matplotlib.pyplot as plt
from pathlib import Path

imgH = cv2.imread('CompVis/images/high/17.5cm/IMG_20261203_220358.jpg')

imgM = cv2.imread('CompVis/images/medium/11cm/IMG_20261203_220626.jpg') 

imgL = cv2.imread('CompVis/images/low/5cm/IMG_20261203_221704.jpg')

#this makes it so that the images are displayed togther
fig, axes = plt.subplots(1, 3, figsize=(15, 6))
axes[0].imshow(cv2.cvtColor(imgH, cv2.COLOR_BGR2RGB))
axes[1].imshow(cv2.cvtColor(imgM, cv2.COLOR_BGR2RGB))
axes[2].imshow(cv2.cvtColor(imgL, cv2.COLOR_BGR2RGB))
axes[0].set_title("High - 17.5 cm")
axes[1].set_title("Medium - 11 cm")
axes[2].set_title("Low - 5 cm")
plt.tight_layout()
plt.show()



grayH = cv2.cvtColor(imgH, cv2.COLOR_BGR2GRAY)
grayM = cv2.cvtColor(imgM, cv2.COLOR_BGR2GRAY)
grayL = cv2.cvtColor(imgL, cv2.COLOR_BGR2GRAY)

fig, axes = plt.subplots(1, 3, figsize=(15, 6))
axes[0].imshow(grayH, cmap='gray')
axes[1].imshow(grayM, cmap='gray')
axes[2].imshow(grayL, cmap='gray')
axes[0].set_title("GRAY - High - 17.5 cm")
axes[1].set_title("GRAY - Medium - 11 cm")
axes[2].set_title("GRAY - Low - 5 cm")
plt.tight_layout()
plt.show() 

#gaussian blur
blurH = cv2.GaussianBlur(grayH, (5, 5), 0)
blurM = cv2.GaussianBlur(grayM, (5, 5), 0)
blurL = cv2.GaussianBlur(grayL, (5, 5), 0)

fig, axes = plt.subplots(1, 3, figsize=(15, 6))
axes[0].imshow(blurH, cmap='gray')
axes[1].imshow(blurM, cmap='gray')
axes[2].imshow(blurL, cmap='gray')
axes[0].set_title("BLUR - High - 17.5 cm")
axes[1].set_title("BLUR - Medium - 11 cm")
axes[2].set_title("BLUR - Low - 5 cm")
plt.tight_layout()
plt.show()

blurH = cv2.GaussianBlur(grayH, (15, 15), 0)
blurM = cv2.GaussianBlur(grayM, (15, 15), 0)
blurL = cv2.GaussianBlur(grayL, (15, 15), 0)

fig, axes = plt.subplots(1, 3, figsize=(15, 6))
axes[0].imshow(blurH, cmap='gray')
axes[1].imshow(blurM, cmap='gray')
axes[2].imshow(blurL, cmap='gray')
axes[0].set_title("BLUR - High - 17.5 cm")
axes[1].set_title("BLUR - Medium - 11 cm")
axes[2].set_title("BLUR - Low - 5 cm")
plt.tight_layout()
plt.show()

blurH = cv2.GaussianBlur(grayH, (35, 35), 0)
blurM = cv2.GaussianBlur(grayM, (35, 35), 0)
blurL = cv2.GaussianBlur(grayL, (35, 35), 0)

fig, axes = plt.subplots(1, 3, figsize=(15, 6))
axes[0].imshow(blurH, cmap='gray')
axes[1].imshow(blurM, cmap='gray')
axes[2].imshow(blurL, cmap='gray')
axes[0].set_title("BLUR-35 - High - 17.5 cm")
axes[1].set_title("BLUR-35 - Medium - 11 cm")
axes[2].set_title("BLUR-35 - Low - 5 cm")
plt.tight_layout()
plt.show()
