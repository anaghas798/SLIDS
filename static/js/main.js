let selectedFile = null;
let uploadType = 'typed';

function setType(type) {
    uploadType = type;
    document.getElementById('btn-typed').classList.toggle(
        'active', type === 'typed'
    );
    document.getElementById('btn-handwritten').classList.toggle(
        'active', type === 'handwritten'
    );
    clearPreview();
}

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) setFile(file);
}

function handleDrop(event) {
    event.preventDefault();
    const file = event.dataTransfer.files[0];
    if (file) setFile(file);
    document.getElementById('dropzone').classList.remove('dragover');
}

function handleDragOver(event) {
    event.preventDefault();
    document.getElementById('dropzone').classList.add('dragover');
}

function handleDragLeave() {
    document.getElementById('dropzone').classList.remove('dragover');
}

function setFile(file) {
    const allowedExtensions = [
        '.pdf', '.docx', '.txt', '.png', '.jpg', '.jpeg'
    ];
    const fileExtension = '.' + file.name.split('.').pop().toLowerCase();

    if (!allowedExtensions.includes(fileExtension)) {
        showError('Invalid file type! Please upload a PDF, DOCX, TXT, PNG or JPG file.');
        return;
    }

    if (file.size > 16 * 1024 * 1024) {
        showError('File too large! Maximum file size is 16MB.');
        return;
    }

    if (uploadType === 'handwritten' &&
        !['.png', '.jpg', '.jpeg'].includes(fileExtension)) {
        showError('For handwritten documents please upload an image file (PNG or JPG).');
        return;
    }

    if (uploadType === 'typed' &&
        ['.png', '.jpg', '.jpeg'].includes(fileExtension)) {
        showError('For typed documents please upload a PDF, DOCX or TXT file.');
        return;
    }

    selectedFile = file;
    hideError();
    document.getElementById('fileName').textContent = `✅ ${file.name}`;
    document.getElementById('analyzeBtn').disabled = false;

    // Show preview
    showPreview(file, fileExtension);
}

function showPreview(file, extension) {
    const previewSection = document.getElementById('previewSection');
    const imagePreview = document.getElementById('imagePreview');
    const textPreview = document.getElementById('textPreview');
    const previewTitle = document.getElementById('previewTitle');

    // Hide all first
    imagePreview.style.display = 'none';
    textPreview.style.display = 'none';

    if (['.jpg', '.jpeg', '.png'].includes(extension)) {
        // Show actual image for handwritten
        previewTitle.textContent = '✍️ Handwritten Document Preview';
        const fileURL = URL.createObjectURL(file);
        document.getElementById('previewImg').src = fileURL;
        imagePreview.style.display = 'block';

    } else if (extension === '.pdf') {
        // PDF info card
        previewTitle.textContent = '📄 PDF Document Selected';
        document.getElementById('previewText').innerHTML = `
            <div style="text-align:center; padding:24px;">
                <div style="font-size:52px; margin-bottom:14px;">📄</div>
                <div style="font-size:15px; color:#e0e0e0;
                    font-weight:600; margin-bottom:6px;">
                    ${file.name}
                </div>
                <div style="font-size:12px; color:#9ca3af;
                    margin-bottom:14px;">
                    Size: ${(file.size / 1024).toFixed(1)} KB
                </div>
                <div style="
                    background: rgba(124, 131, 255, 0.1);
                    border: 1px solid rgba(124, 131, 255, 0.25);
                    border-radius: 10px;
                    padding: 12px 18px;
                    font-size: 12px;
                    color: #a5b4fc;
                ">
                    ✅ PDF loaded and ready for analysis!<br>
                    <span style="color:#9ca3af; font-size:11px;">
                        Click Analyze Document to process
                    </span>
                </div>
            </div>
        `;
        textPreview.style.display = 'block';

    } else if (extension === '.txt') {
        // Show text content
        previewTitle.textContent = '📝 Text Document Preview';
        const reader = new FileReader();
        reader.onload = function(e) {
            const text = e.target.result;
            document.getElementById('previewText').textContent =
                text.length > 1000
                ? text.substring(0, 1000) + '\n\n... (showing first 1000 characters)'
                : text;
        };
        reader.readAsText(file);
        textPreview.style.display = 'block';

    } else if (extension === '.docx') {
        // DOCX info card
        previewTitle.textContent = '📝 Word Document Selected';
        document.getElementById('previewText').innerHTML = `
            <div style="text-align:center; padding:24px;">
                <div style="font-size:52px; margin-bottom:14px;">📝</div>
                <div style="font-size:15px; color:#e0e0e0;
                    font-weight:600; margin-bottom:6px;">
                    ${file.name}
                </div>
                <div style="font-size:12px; color:#9ca3af;
                    margin-bottom:14px;">
                    Size: ${(file.size / 1024).toFixed(1)} KB
                </div>
                <div style="
                    background: rgba(124, 131, 255, 0.1);
                    border: 1px solid rgba(124, 131, 255, 0.25);
                    border-radius: 10px;
                    padding: 12px 18px;
                    font-size: 12px;
                    color: #a5b4fc;
                ">
                    ✅ Word document loaded and ready!<br>
                    <span style="color:#9ca3af; font-size:11px;">
                        Click Analyze Document to process
                    </span>
                </div>
            </div>
        `;
        textPreview.style.display = 'block';
    }

    previewSection.style.display = 'block';
}

function clearPreview() {
    selectedFile = null;
    document.getElementById('previewSection').style.display = 'none';
    document.getElementById('imagePreview').style.display = 'none';
    document.getElementById('textPreview').style.display = 'none';
    document.getElementById('previewImg').src = '';
    document.getElementById('previewText').innerHTML = '';
    document.getElementById('fileName').textContent = '';
    document.getElementById('analyzeBtn').disabled = true;
    document.getElementById('fileInput').value = '';
    hideError();
}

function showError(message) {
    let errorDiv = document.getElementById('uploadError');
    if (!errorDiv) {
        errorDiv = document.createElement('div');
        errorDiv.id = 'uploadError';
        errorDiv.style.cssText = `
            background: rgba(239, 68, 68, 0.1);
            border: 1px solid rgba(239, 68, 68, 0.3);
            border-left: 4px solid #ef4444;
            border-radius: 10px;
            padding: 12px 16px;
            margin-top: 12px;
            font-size: 13px;
            color: #fca5a5;
            display: flex;
            align-items: center;
            gap: 8px;
        `;
        document.getElementById('dropzone').after(errorDiv);
    }
    errorDiv.innerHTML = `❌ ${message}`;
    errorDiv.style.display = 'flex';
    setTimeout(() => hideError(), 5000);
}

function hideError() {
    const errorDiv = document.getElementById('uploadError');
    if (errorDiv) errorDiv.style.display = 'none';
}

async function analyzeDocument() {
    if (!selectedFile) return;

    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('upload_type', uploadType);

    document.getElementById('loading').style.display = 'block';
    document.getElementById('analyzeBtn').disabled = true;
    document.getElementById('analyzeBtn').innerHTML = '⏳ Analyzing...';

    const loadingMessages = [
        'Reading your document...',
        'Splitting into clauses...',
        'Detecting contradictions...',
        'Checking missing clauses...',
        'Simplifying legal language...',
        'Generating your report...'
    ];

    let msgIndex = 0;
    const msgInterval = setInterval(() => {
        msgIndex = (msgIndex + 1) % loadingMessages.length;
        document.getElementById('loadingText').textContent =
            loadingMessages[msgIndex];
    }, 2000);

    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        clearInterval(msgInterval);

        if (data.error) {
            showAnalysisError(data.error);
            return;
        }

        sessionStorage.setItem('slids_results', JSON.stringify(data));
        window.location.href = '/results';

    } catch (err) {
        clearInterval(msgInterval);
        showAnalysisError(
            'Connection failed. Make sure the server is running and try again.'
        );
    }
}

function showAnalysisError(message) {
    document.getElementById('loading').style.display = 'none';
    document.getElementById('analyzeBtn').disabled = false;
    document.getElementById('analyzeBtn').innerHTML =
        '🔍 <span class="btn-text">Analyze Document</span> <span class="btn-arrow">→</span>';

    let errorDiv = document.getElementById('analysisError');
    if (!errorDiv) {
        errorDiv = document.createElement('div');
        errorDiv.id = 'analysisError';
        errorDiv.style.cssText = `
            background: rgba(239, 68, 68, 0.1);
            border: 1px solid rgba(239, 68, 68, 0.3);
            border-left: 4px solid #ef4444;
            border-radius: 10px;
            padding: 16px;
            margin-top: 16px;
            font-size: 13px;
            color: #fca5a5;
            text-align: center;
        `;
        document.querySelector('.upload-card').appendChild(errorDiv);
    }

    errorDiv.innerHTML = `
        <div style="font-size:24px; margin-bottom:8px;">❌</div>
        <div style="font-weight:600; margin-bottom:4px;">Analysis Failed</div>
        <div>${message}</div>
        <div style="margin-top:8px; font-size:12px; color:#9ca3af;">
            Please try again with a different document
        </div>
    `;
    errorDiv.style.display = 'block';

    setTimeout(() => {
        if (errorDiv) errorDiv.style.display = 'none';
    }, 8000);
}