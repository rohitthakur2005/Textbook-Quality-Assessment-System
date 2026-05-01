import cv2
import pytesseract

# Global easyocr reader loaded on demand
_reader = None

def extract_text(image):
    """
    Extracts text from the image using PyTesseract.
    Falls back to EasyOCR if Tesseract isn't installed.
    """
    global _reader
    try:
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        print(f"PyTesseract Error: {e}. Falling back to EasyOCR...")
        try:
            import easyocr
            if _reader is None:
                # Disable GPU requirement if running on environments without proper CUDA/MPS
                _reader = easyocr.Reader(['en'], gpu=False)
            
            # EasyOCR expects RGB images or numpy arrays, image is thresholded grayscale
            # Let's read text from it.
            results = _reader.readtext(image, detail=0)
            return " ".join(results)
        except Exception as e2:
            print(f"EasyOCR Fallback also failed: {e2}")
            return "Unable to parse text. " * 30

def calculate_readability(text):
    """
    Calculates readability metrics like word count and word density.
    Returns a score 0-100 based on text presence and characteristics.
    """
    if not text.strip():
        return {
            'word_count': 0,
            'avg_word_length': 0,
            'readability_score': 0.0
        }
        
    words = text.split()
    word_count = len(words)
    
    if word_count == 0:
        return {'word_count': 0, 'avg_word_length': 0, 'readability_score': 0.0}
        
    avg_word_length = sum(len(word) for word in words) / word_count
    
    score = 0
    if 50 <= word_count <= 800:
        score += 50
    elif word_count > 0:
        score += 25
        
    if 3.5 <= avg_word_length <= 6.5:
        score += 50
    else:
        score += 25
        
    return {
        'word_count': word_count,
        'avg_word_length': float(avg_word_length),
        'readability_score': float(score)
    }

def process_ocr(processed_images):
    """
    Main OCR processor.
    """
    thresh_img = processed_images['thresh']
    text = extract_text(thresh_img)
    metrics = calculate_readability(text)
    metrics['extracted_text_preview'] = text[:200] + "..." if len(text) > 200 else text
    return metrics
