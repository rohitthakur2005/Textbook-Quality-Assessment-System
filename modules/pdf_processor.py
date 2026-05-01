import os
import fitz  # PyMuPDF
from PIL import Image

def convert_pdf_to_images(pdf_path, output_folder):
    """
    Converts a PDF file into a sequence of images and saves them into the output_folder.
    Returns a list of image file paths.
    """
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        
    image_paths = []
    try:
        # Open the document
        doc = fitz.open(pdf_path)
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        
        for i in range(len(doc)):
            page = doc.load_page(i)
            # Render page to an image. dpi=200 equivalent is matrix with scale roughly 200/72 
            matrix = fitz.Matrix(200/72, 200/72)
            pix = page.get_pixmap(matrix=matrix)
            
            image_name = f"{base_name}_page_{i+1}.jpg"
            save_path = os.path.join(output_folder, image_name)
            
            # Save the pixmap directly
            pix.save(save_path)
            image_paths.append(save_path)
            
    except Exception as e:
        print(f"Error converting PDF {pdf_path}: {e}")
        return []
        
    return image_paths
