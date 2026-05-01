import cv2
import numpy as np

def preprocess_image(image_path):
    """
    Reads an image from a file path and applies standard preprocessing:
    Grayscale conversion, Gaussian blur, and adaptive thresholding.
    Returns a dictionary of the processed images.
    """
    # OpenCV imread doesn't support unicode paths out of the box on some OS, but should be fine here
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not load image at {image_path}")
        
    # Grayscale conversion
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Noise removal with Gaussian blur
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Adaptive thresholding
    thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY, 11, 2
    )
    
    return {
        'original': img,
        'gray': gray,
        'blurred': blurred,
        'thresh': thresh
    }
