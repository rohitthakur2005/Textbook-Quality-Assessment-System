import json
import os
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

# Use a non-interactive backend for matplotlib so it works cleanly in backend mode without GUI
import matplotlib
matplotlib.use('Agg')

def generate_report(results, output_dir, filename="report"):
    """
    Synthesizes results, computes final score and classification.
    Generates console output, JSON, Matplotlib graphs, and PDF report.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    final_score = (
        results['quality_metrics']['overall_clarity'] * 0.25 + 
        results['ocr_metrics']['readability_score'] * 0.25 + 
        results['layout_metrics']['layout_score'] * 0.25 + 
        results['layout_metrics']['figures_score'] * 0.25
    )
    
    if final_score >= 80:
        classification = "Excellent"
    elif final_score >= 60:
        classification = "Good"
    elif final_score >= 40:
        classification = "Average"
    else:
        classification = "Poor"
        
    results['final_score'] = float(final_score)
    results['classification'] = classification
    
    # 1. JSON
    json_path = os.path.join(output_dir, f"{filename}.json")
    with open(json_path, 'w') as f:
        json.dump(results, f, indent=4)
        
    # 2. Plotting Graphs
    categories = ['Clarity', 'Readability', 'Layout', 'Figures']
    scores = [
        results['quality_metrics']['overall_clarity'],
        results['ocr_metrics']['readability_score'],
        results['layout_metrics']['layout_score'],
        results['layout_metrics']['figures_score']
    ]
    
    plt.figure(figsize=(8, 6))
    bars = plt.bar(categories, scores, color=['#4CAF50', '#2196F3', '#FFC107', '#9C27B0'])
    plt.ylim(0, 100)
    plt.title(f"Quality Metrics - {filename}")
    plt.ylabel("Score (0-100)")
    
    # Add values on top of bars
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 1, round(yval, 1), ha='center', va='bottom')
    
    plot_path = os.path.join(output_dir, f"{filename}_plot.png")
    plt.savefig(plot_path)
    plt.close()
    
    # 3. PDF Report
    pdf_path = os.path.join(output_dir, f"{filename}.pdf")
    c = canvas.Canvas(pdf_path, pagesize=letter)
    c.drawString(100, 750, f"Textbook Quality Assessment Report: {filename}")
    c.drawString(100, 730, f"Classification: {classification}")
    c.drawString(100, 710, f"Final Score: {final_score:.2f} / 100")
    
    c.drawString(100, 680, f"1. Clarity Score: {scores[0]:.2f}")
    c.drawString(100, 660, f"   - Laplacian Var: {results['quality_metrics']['laplacian_variance']:.2f}")
    
    c.drawString(100, 630, f"2. Readability Score: {scores[1]:.2f}")
    c.drawString(100, 610, f"   - Word Count: {results['ocr_metrics']['word_count']}")
    
    c.drawString(100, 580, f"3. Layout Score: {scores[2]:.2f}")
    c.drawString(100, 560, f"   - Sections: {results['layout_metrics']['num_sections']}")
    
    c.drawString(100, 530, f"4. Figures Score: {scores[3]:.2f}")
    
    # Draw graph on PDF
    c.drawImage(plot_path, 100, 200, width=400, height=300)
    
    c.save()
    
    return {
        'final_score': final_score,
        'classification': classification,
        'json_path': json_path,
        'pdf_path': pdf_path,
        'plot_path': plot_path
    }
