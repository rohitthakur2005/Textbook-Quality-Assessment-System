import cv2
import numpy as np

def analyze_layout_and_figures(processed_images):
    """
    Detects contours for text blocks and figures.
    Finds section number, spacing consistency.
    Detects figures using Canny edge detection.
    """
    gray = processed_images['gray']
    blurred = processed_images['blurred']
    
    # Figure detection ratio using Canny
    edges = cv2.Canny(blurred, 50, 150)
    edge_pixels = np.count_nonzero(edges)
    total_pixels = edges.size
    graphical_ratio = edge_pixels / total_pixels
    
    # Rough estimate of graphical content score: 
    # Too much noise -> bad. Too little -> maybe no figures.
    figures_score = min((graphical_ratio * 1000), 100.0) 
    
    # Layout Analysis - Text block contours
    # Invert threshold image for contour finding
    thresh = cv2.bitwise_not(processed_images['thresh'])
    
    # Dilate to connect text into blocks
    kernel = np.ones((5, 100), np.uint8) # Wide kernel to group text lines
    dilated = cv2.dilate(thresh, kernel, iterations=1)
    
    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Filter very small contours
    valid_blocks = [c for c in contours if cv2.contourArea(c) > 500]
    num_sections = len(valid_blocks)
    
    # Spacing consistency: variance of vertical distances between blocks
    y_coords = sorted([cv2.boundingRect(c)[1] for c in valid_blocks])
    spacing = [y_coords[i+1] - y_coords[i] for i in range(len(y_coords)-1)]
    
    spacing_var = np.var(spacing) if len(spacing) > 1 else 0
    
    # Layout score: penalize high spacing variance and very chaotic number of blocks
    layout_score = 100.0
    if spacing_var > 10000:
        layout_score -= 30
    if num_sections > 20: 
        layout_score -= 20
    elif num_sections == 0:
        layout_score = 0.0
        
    layout_score = max(layout_score, 0.0)
    
    return {
        'num_sections': num_sections,
        'spacing_variance': float(spacing_var),
        'graphical_ratio': float(graphical_ratio),
        'layout_score': layout_score,
        'figures_score': figures_score
    }
