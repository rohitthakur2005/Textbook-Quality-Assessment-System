import os
import glob
import json
from flask import Flask, request, render_template, jsonify, send_file
from werkzeug.utils import secure_filename
import tempfile
import time
import shutil

# Import modules
from modules.pdf_processor import convert_pdf_to_images
from modules.image_preprocessing import preprocess_image
from modules.quality_metrics import analyze_visual_quality
from modules.ocr_module import process_ocr
from modules.layout_analysis import analyze_layout_and_figures
from modules.report_generator import generate_report

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024 # 500 MB max to allow larger datasets
app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'dataset')
app.config['OUTPUT_FOLDER'] = os.path.join(os.getcwd(), 'outputs')

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)
os.makedirs(os.path.join(app.config['OUTPUT_FOLDER'], 'tmp'), exist_ok=True)

def process_file(file_path, output_dir_base):
    """
    Orchestrates the pipeline for a single file (PDF or Image).
    """
    file_ext = os.path.splitext(file_path)[1].lower()
    base_name = os.path.splitext(os.path.basename(file_path))[0]
    
    file_output_dir = os.path.join(output_dir_base, base_name)
    os.makedirs(file_output_dir, exist_ok=True)
    
    images_to_process = []
    tmp_dir = os.path.join(app.config['OUTPUT_FOLDER'], 'tmp', base_name)
    
    try:
        if file_ext == '.pdf':
            print(f"Converting PDF: {file_path}")
            images_to_process = convert_pdf_to_images(file_path, tmp_dir)
        elif file_ext in ['.png', '.jpg', '.jpeg']:
            images_to_process = [file_path]
        else:
            return {"error": f"Unsupported file type: {file_ext}"}
            
        if not images_to_process:
            return {"error": "Failed to extract images from file."}
            
        # We'll process the first few pages to save time/resources, or average them out.
        # For full implementation, process all and average metrics.
        metrics_list = []
        for img_path in images_to_process[:5]: # Cap at 5 pages for realtime performance
            print(f"Processing image: {img_path}")
            processed = preprocess_image(img_path)
            quality = analyze_visual_quality(processed)
            ocr = process_ocr(processed)
            layout = analyze_layout_and_figures(processed)
            
            metrics_list.append({
                'quality': quality,
                'ocr': ocr,
                'layout': layout
            })
            
        # Average metrics
        avg_quality = {k: sum(m['quality'][k] for m in metrics_list)/len(metrics_list) for k in metrics_list[0]['quality'].keys()}
        avg_ocr = {
            'word_count': sum(m['ocr']['word_count'] for m in metrics_list),
            'avg_word_length': sum(m['ocr']['avg_word_length'] for m in metrics_list)/len(metrics_list),
            'readability_score': sum(m['ocr']['readability_score'] for m in metrics_list)/len(metrics_list),
            'extracted_text_preview': metrics_list[0]['ocr']['extracted_text_preview']
        }
        avg_layout = {k: sum(m['layout'][k] for m in metrics_list)/len(metrics_list) for k in metrics_list[0]['layout'].keys()}
        
        results = {
            'quality_metrics': avg_quality,
            'ocr_metrics': avg_ocr,
            'layout_metrics': avg_layout
        }
        
        report = generate_report(results, file_output_dir, base_name)
        results.update(report)
        results['filename'] = base_name
        results['plot_url'] = f"/outputs/{base_name}/{base_name}_plot.png"
        results['pdf_url'] = f"/outputs/{base_name}/{base_name}.pdf"
        
        # Clean up tmp
        if os.path.exists(tmp_dir):
            shutil.rmtree(tmp_dir)
            
        print(f"Finished processing {base_name}. Final Score: {results['final_score']}")
        return results

    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Error processing {file_path}: {e}")
        return {"error": str(e)}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'})
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'})
        
    if file:
        original_filename = file.filename
        ext = os.path.splitext(original_filename)[1]
        base = secure_filename(os.path.splitext(original_filename)[0])
        if not base:
            # Fallback for basenames that become empty after secure_filename (e.g. non-ascii)
            base = f"upload_{int(time.time())}"
            
        filename = f"{base}{ext}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Process the file
        result = process_file(file_path, app.config['OUTPUT_FOLDER'])
        return jsonify(result)
        
@app.route('/history', methods=['GET'])
def get_history():
    history = []
    # Only iterate top level folders in outputs, ignore tmp
    for item in os.listdir(app.config['OUTPUT_FOLDER']):
        if item == 'tmp':
            continue
        item_path = os.path.join(app.config['OUTPUT_FOLDER'], item)
        if os.path.isdir(item_path):
            json_file = os.path.join(item_path, f"{item}.json")
            if os.path.exists(json_file):
                try:
                    with open(json_file, 'r') as f:
                        data = json.load(f)
                        data['filename'] = item
                        data['plot_url'] = f"/outputs/{item}/{item}_plot.png"
                        data['pdf_url'] = f"/outputs/{item}/{item}.pdf"
                        history.append(data)
                except Exception:
                    pass
    return jsonify(history)

@app.route('/outputs/<path:filename>')
def serve_output(filename):
    return send_file(os.path.join(app.config['OUTPUT_FOLDER'], filename))

def process_dataset_folder():
    """Batch processes all files currently in the dataset folder on startup."""
    print("Checking dataset folder for existing files...")
    files = glob.glob(os.path.join(app.config['UPLOAD_FOLDER'], '*.*'))
    for f in files:
        print(f"Batch processing {f} ...")
        process_file(f, app.config['OUTPUT_FOLDER'])
        
if __name__ == '__main__':
    print("Starting Textbook Assessment System...")
    # Optional: Process dataset folder on startup if files exist
    # process_dataset_folder() 
    app.run(debug=True, port=8080)
