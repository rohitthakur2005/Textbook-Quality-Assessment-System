# Textbook Quality Assessment System

An AI-powered web application that evaluates the visual quality, readability, and layout of textbooks and e-books using Computer Vision and OCR techniques. 

## Features

- **Visual Quality Analysis**: Evaluates blur, brightness, and contrast using Laplacian variance and other OpenCV techniques.
- **OCR & Readability**: Extracts text using PyTesseract/EasyOCR to calculate readability scores based on word counts and lengths.
- **Layout & Figures Analysis**: Detects text blocks, spacing consistency, and graphical ratios using contour mapping and Canny edge detection.
- **PDF Report Generation**: Automatically generates a comprehensive PDF report with radar charts and detailed metric breakdowns.
- **Modern Dashboard**: A sleek, glassmorphic UI built with HTML/CSS and a Flask backend.

## Requirements

Ensure you have Python installed. Install all dependencies from `requirements.txt`:

```bash
pip install -r requirements.txt
```

> **Note**: This application uses `PyMuPDF` (`fitz`) and `pytesseract`. Ensure Tesseract-OCR is installed on your system if you want the best text extraction results.

## Getting Started

1. Clone this repository.
2. Install the required Python packages.
3. Run the application locally:
   ```bash
   python main.py
   ```
4. Open your browser and navigate to `http://127.0.0.1:8080/`.
5. Upload a textbook (PDF, JPG, PNG) and wait for the analysis to complete.

## Architecture

- **Backend**: Flask
- **Image Processing**: OpenCV, NumPy
- **PDF Processing**: PyMuPDF (`fitz`)
- **OCR**: PyTesseract, EasyOCR
- **Reporting**: ReportLab, Matplotlib

## License

This project is intended for academic or personal assessment.
