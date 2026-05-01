import cv2
import numpy as np

def calculate_blur_score(gray_image):
    """
    Computes the variance of the Laplacian.
    A lower variance indicates a blurrier image.
    Returns a normalized clarity score.
    """
    variance = cv2.Laplacian(gray_image, cv2.CV_64F).var()
    # Normalize variance somewhat. Textbook scans are often above 500 for good quality.
    # We will compute a score from 0-100 where higher is better.
    clarity_score = min(variance / 10.0, 100.0)
    return clarity_score, variance

def calculate_brightness_contrast(gray_image):
    """
    Calculates average brightness and contrast (RMS contrast).
    """
    brightness = np.mean(gray_image)
    contrast = np.std(gray_image)
    
    # Evaluate brightness and contrast mapping to 0-100
    # Ideal brightness typically around 127-200 for books, ideal contrast > 50
    # Simplistic scoring:
    c_score = min((contrast / 80.0) * 100.0, 100.0)
    b_score = 100.0 - abs(160 - brightness) # Peak around 160
    b_score = max(min(b_score, 100.0), 0.0)
    
    return brightness, contrast, b_score, c_score

def analyze_visual_quality(processed_images):
    """
    Uses the preprocessed images dictionary to compute visual quality metrics.
    """
    gray = processed_images['gray']
    blur_score, var = calculate_blur_score(gray)
    bright, cont, b_score, c_score = calculate_brightness_contrast(gray)
    
    # Combined clarity metric based on blur, brightness, contrast
    overall_clarity = (blur_score * 0.6) + (b_score * 0.2) + (c_score * 0.2)
    overall_clarity = min(overall_clarity, 100.0)
    overall_clarity = max(overall_clarity, 0.0)
    
    return {
        'laplacian_variance': var,
        'blur_score': blur_score,
        'brightness': bright,
        'contrast': cont,
        'overall_clarity': overall_clarity
    }
