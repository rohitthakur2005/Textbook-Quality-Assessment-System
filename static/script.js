document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const loading = document.getElementById('loading');
    const resultSection = document.getElementById('result-section');
    const historyGrid = document.getElementById('history-grid');
    
    // Drag and Drop Events
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });
    
    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }
    
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.add('dragover');
        }, false);
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.remove('dragover');
        }, false);
    });
    
    dropZone.addEventListener('drop', handleDrop, false);
    dropZone.addEventListener('click', (e) => {
        if (e.target !== fileInput) {
            fileInput.value = null; // Reset value so same file can be selected again if needed
            fileInput.click();
        }
    });
    fileInput.addEventListener('change', handleFileSelect);
    
    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    }
    
    function handleFileSelect(e) {
        const files = e.target.files;
        handleFiles(files);
    }
    
    function handleFiles(files) {
        if (files.length > 0) {
            uploadFile(files[0]);
        }
    }
    
    function uploadFile(file) {
        dropZone.classList.add('hidden');
        loading.classList.remove('hidden');
        resultSection.classList.add('hidden');
        
        const formData = new FormData();
        formData.append('file', file);
        
        fetch('/upload', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            loading.classList.add('hidden');
            if (data.error) {
                alert("Error: " + data.error);
                dropZone.classList.remove('hidden');
            } else {
                displayResults(data);
                dropZone.classList.remove('hidden');
                loadHistory(); // refresh history
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred during upload.');
            loading.classList.add('hidden');
            dropZone.classList.remove('hidden');
        });
    }
    
    function getColorForScore(score) {
        if (score >= 80) return '#4ade80'; // Excellent
        if (score >= 60) return '#3b82f6'; // Good
        if (score >= 40) return '#f59e0b'; // Average
        return '#ef4444'; // Poor
    }
    
    function displayResults(data) {
        resultSection.classList.remove('hidden');
        
        // Final Score
        const score = data.final_score.toFixed(1);
        document.getElementById('final-score-text').textContent = score;
        const circlePath = document.getElementById('score-circle-path');
        circlePath.setAttribute('stroke-dasharray', `${score}, 100`);
        circlePath.setAttribute('stroke', getColorForScore(score));
        
        // Target Title Color
        const titleText = document.getElementById('classification-text');
        titleText.textContent = data.classification;
        titleText.style.background = `linear-gradient(to right, ${getColorForScore(score)}, #a5b4fc)`;
        titleText.style.webkitBackgroundClip = "text";
        
        document.getElementById('result-filename').textContent = data.filename;
        document.getElementById('btn-pdf-report').href = data.pdf_url;
        
        // Metrics
        const clarity = data.quality_metrics.overall_clarity;
        const readability = data.ocr_metrics.readability_score;
        const layout = data.layout_metrics.layout_score;
        const figures = data.layout_metrics.figures_score;
        
        updateMetric('clarity', clarity);
        updateMetric('readability', readability);
        updateMetric('layout', layout);
        updateMetric('figures', figures);
        
        // Plot
        document.getElementById('result-plot').src = data.plot_url + "?t=" + new Date().getTime(); // Anti-cache
        
        // Scroll to results smoothly
        resultSection.scrollIntoView({ behavior: 'smooth' });
    }
    
    function updateMetric(id, value) {
        value = Math.min(Math.max(value, 0), 100);
        document.getElementById(`metric-${id}`).style.width = `${value}%`;
        
        // Colors mapping: Clarity=Green, Readability=Blue, Layout=Yellow, Figures=Purple
        const colors = {
            'clarity': '#4CAF50',
            'readability': '#2196F3',
            'layout': '#FFC107',
            'figures': '#9C27B0'
        };
        document.getElementById(`metric-${id}`).style.backgroundColor = colors[id];
        
        document.getElementById(`${id}-val`).textContent = value.toFixed(1);
    }
    
    function loadHistory() {
        fetch('/history')
        .then(res => res.json())
        .then(data => {
            historyGrid.innerHTML = '';
            
            // Sort by latest maybe
            data.reverse().forEach(item => {
                const colColor = getColorForScore(item.final_score);
                const card = document.createElement('div');
                card.className = 'history-card';
                card.innerHTML = `
                    <h4>${item.filename}</h4>
                    <p style="color: var(--text-muted); font-size: 0.9rem;">${item.classification}</p>
                    <div class="score" style="color: ${colColor}">${item.final_score.toFixed(1)}</div>
                `;
                card.addEventListener('click', () => {
                    displayResults(item);
                });
                historyGrid.appendChild(card);
            });
        });
    }
    
    // Initial Load
    loadHistory();
});
