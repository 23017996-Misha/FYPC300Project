# utils/preprocessing.py

import cv2
import numpy as np

def preprocess_image_for_ocr(image_path):
    image = cv2.imread(image_path)
    image = cv2.resize(image, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray, h=30)

    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)

    thresh = cv2.adaptiveThreshold(
        enhanced, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 15, 9
    )

    kernel = np.ones((1, 1), np.uint8)
    morph = cv2.dilate(thresh, kernel, iterations=1)
    morph = cv2.erode(morph, kernel, iterations=1)

    return morph
