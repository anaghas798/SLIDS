from flask import Flask, render_template, request, jsonify, send_file
import os
import uuid
from app.extractor import extract_text
from app.segmenter import segment_clauses
from app.contradiction import detect_contradictions
from app.missing import detect_missing
from app.simplifier import simplify_clauses
from app.fixer import suggest_fixes
from app.scorer import generate_score, generate_pdf_report
from app.ocr import extract_from_image, get_confidence_score

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'outputs'), exist_ok=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    upload_type = request.form.get('upload_type', 'typed')

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    ocr_confidence = None
    extracted_text_preview = None

    if upload_type == 'handwritten':
        ocr_confidence = get_confidence_score(filepath)
        text = extract_from_image(filepath)

        # Handle error codes from OCR
        if text == "ERROR_NO_TEXT":
            return jsonify({
                'error': '⚠️ No text detected in this image. '
                         'Please upload a clear photo of a '
                         'handwritten legal document.'
            }), 400

        if text == "ERROR_NOT_LEGAL":
            return jsonify({
                'error': '⚠️ This image does not appear to be '
                         'a legal document. Please upload a '
                         'handwritten agreement, contract, '
                         'lease or any legal document.'
            }), 400

        if not text or not text.strip():
            return jsonify({
                'error': '⚠️ Could not read the image. '
                         'Please upload a clearer photo '
                         'with good lighting.'
            }), 400

        extracted_text_preview = (
            text[:500] + "..." if len(text) > 500 else text
        )

    else:
        with open(filepath, 'rb') as f:
            from werkzeug.datastructures import FileStorage
            reopened = FileStorage(f, filename=file.filename)
            text = extract_text(reopened)

    if not text or not text.strip():
        return jsonify({
            'error': '⚠️ Could not extract text from document. '
                     'Please try a different file.'
        }), 400

    clauses = segment_clauses(text)

    if len(clauses) == 0:
        return jsonify({
            'error': '⚠️ No clauses found in this document. '
                     'Make sure it contains legal text.'
        }), 400

    conflicts = detect_contradictions(clauses)
    missing = detect_missing(clauses)
    simplified = simplify_clauses(clauses)
    conflicts = suggest_fixes(conflicts)
    score_data = generate_score(conflicts, missing, clauses)

    return jsonify({
        'clauses': clauses,
        'conflicts': conflicts,
        'missing': missing,
        'simplified': simplified,
        'score_data': score_data,
        'total_clauses': len(clauses),
        'ocr_confidence': ocr_confidence,
        'extracted_text_preview': extracted_text_preview,
        'upload_type': upload_type
    })


@app.route('/results')
def results():
    return render_template('results.html')


@app.route('/download', methods=['POST'])
def download():
    data = request.json

    conflicts = data.get('conflicts', [])
    missing = data.get('missing', [])
    clauses = data.get('clauses', [])
    simplified = data.get('simplified', [])
    score_data = data.get('score_data', {})

    filename = f"SLIDS_Report_{uuid.uuid4().hex[:8]}.pdf"
    output_path = os.path.join(BASE_DIR, 'outputs', filename)

    generate_pdf_report(
        conflicts, missing, clauses,
        simplified, score_data, output_path
    )

    return send_file(
        output_path,
        as_attachment=True,
        download_name=filename
    )


if __name__ == '__main__':
    app.run(debug=True)