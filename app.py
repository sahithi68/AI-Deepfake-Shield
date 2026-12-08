import os
from flask import Flask, render_template, request, jsonify, redirect, url_for, send_from_directory, flash, abort
from config import Config
from utils.file_utils import ensure_directories_exist, get_media_type, format_file_size
from utils.validation import allowed_file, sanitize_and_secure_filename, is_safe_path
from utils.hashing import calculate_sha256, generate_evidence_id
from utils.report_generator import generate_pdf_report
from database.db import init_db, save_analysis, get_analysis_by_evidence_id, get_all_analyses, get_dashboard_stats
from model.image_detector import analyze_image_deepfake
from model.video_detector import analyze_video_deepfake
from model.audio_detector import analyze_audio_deepfake
from model.impersonation_detector import evaluate_identity_impersonation_risk
from model.risk_engine import calculate_risk_score
from model.deepfake_service import DeepfakeDetectionService

app = Flask(__name__)
app.config.from_object(Config)

ensure_directories_exist(Config.UPLOAD_FOLDER, Config.EVIDENCE_FOLDER, os.path.dirname(Config.DATABASE_PATH))
init_db(Config.DATABASE_PATH)

@app.route('/')
def index():
    stats = get_dashboard_stats(Config.DATABASE_PATH)
    return render_template('index.html', stats=stats)

@app.route('/dashboard')
def dashboard():
    stats = get_dashboard_stats(Config.DATABASE_PATH)
    return render_template('dashboard.html', stats=stats)

@app.route('/model-dashboard')
def model_dashboard():
    return render_template('model_dashboard.html')

@app.route('/report-protect')
def report_protect():
    return render_template('report_protect.html')

@app.route('/safety-guidelines')
def safety_guidelines():
    return render_template('safety_guidelines.html')

@app.route('/analyze')
def analyze():
    return render_template('analyze.html')

@app.route('/api/analyze-video', methods=['POST'])
def api_analyze_video():
    if 'media_file' not in request.files:
        return jsonify({'error': 'No file part in upload request.'}), 400

    file = request.files['media_file']
    if file.filename == '':
        return jsonify({'error': 'No file selected.'}), 400

    if not allowed_file(file.filename, Config):
        return jsonify({'error': 'Unsupported file format. Supported: MP4, MOV, AVI, WEBM, WAV, MP3, M4A, JPG, PNG, WEBP.'}), 400

    if not os.environ.get('DEEPFAKE_MODEL_ENDPOINT'):
        return jsonify({
            'prediction': 'UNCERTAIN',
            'deepfake_probability': 0,
            'confidence': 0,
            'risk_level': 'MEDIUM',
            'indicators': ['AI DETECTION MODEL NOT CONFIGURED'],
            'explanation': 'AI DETECTION MODEL NOT CONFIGURED',
            'recommendation': 'Connect a trained deepfake model endpoint before production use.',
            'demo_mode': True,
            'model_name': 'Not configured',
            'model_status': 'NOT_CONFIGURED'
        })

    # This endpoint is intentionally isolated for real model integration.
    # In production, send the uploaded video to the actual model here.
    return jsonify({
        'prediction': 'UNCERTAIN',
        'deepfake_probability': 0,
        'confidence': 0,
        'risk_level': 'MEDIUM',
        'indicators': ['AI DETECTION MODEL NOT CONFIGURED'],
        'explanation': 'AI DETECTION MODEL NOT CONFIGURED',
        'recommendation': 'Connect a trained deepfake model endpoint before production use.',
        'demo_mode': True,
        'model_name': 'Not configured',
        'model_status': 'NOT_CONFIGURED'
    })


@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    if 'media_file' not in request.files:
        return jsonify({'error': 'No file part in upload request.'}), 400

    file = request.files['media_file']
    target_identity = request.form.get('target_identity', '').strip()

    if file.filename == '':
        return jsonify({'error': 'No file selected.'}), 400

    if not allowed_file(file.filename, Config):
        return jsonify({
            'error': 'Unsupported file format. Supported: JPG, PNG, WEBP, MP4, MOV, AVI, MKV, WAV, MP3, M4A.'
        }), 400

    original_filename, stored_filename = sanitize_and_secure_filename(file.filename)
    upload_path = os.path.join(Config.UPLOAD_FOLDER, stored_filename)
    file.save(upload_path)

    file_size_bytes = os.path.getsize(upload_path)
    if file_size_bytes > Config.MAX_CONTENT_LENGTH:
        os.remove(upload_path)
        return jsonify({'error': 'File exceeds maximum size limit of 50MB.'}), 400

    if not is_safe_path(Config.UPLOAD_FOLDER, upload_path):
        os.remove(upload_path)
        return jsonify({'error': 'Security validation error: Invalid file path.'}), 400

    sha256_hash = calculate_sha256(upload_path)
    evidence_id = generate_evidence_id()
    formatted_size = format_file_size(file_size_bytes)
    
    ext = stored_filename.rsplit('.', 1)[1].lower()
    media_type = get_media_type(ext, Config)

    try:
        analysis_result = DeepfakeDetectionService.run_analysis_pipeline(
            file_path=upload_path,
            evidence_folder=Config.EVIDENCE_FOLDER,
            evidence_id=evidence_id,
            media_type=media_type,
            filename=original_filename,
            target_identity=target_identity,
        )

        analysis_result['media_type'] = media_type

        impersonation_result = evaluate_identity_impersonation_risk(
            analysis_result, target_identity=target_identity
        )

        risk_summary = calculate_risk_score(analysis_result, impersonation_result)

        details_map = analysis_result.get('details', {})
        frames_cnt = details_map.get('frames_analyzed', 1 if media_type in ['image', 'audio'] else 0)
        sus_frames_cnt = details_map.get('suspicious_frame_count', 1 if analysis_result['prediction'] in ['AI_GENERATED', 'MANIPULATED', 'SYNTHETIC'] else 0)

        record_data = {
            'evidence_id': evidence_id,
            'filename': original_filename,
            'stored_filename': stored_filename,
            'media_type': media_type,
            'prediction': analysis_result['prediction'],
            'confidence': analysis_result['confidence'],
            'manipulation_probability': analysis_result['deepfake_probability'],
            'risk_score': risk_summary['risk_score'],
            'risk_level': risk_summary['risk_level'],
            'identity_risk': impersonation_result['identity_risk'],
            'is_ai_generated': risk_summary['is_ai_generated'],
            'ai_status_text': risk_summary['ai_status_text'],
            'is_risky': risk_summary['is_risky'],
            'verdict_label': risk_summary['verdict_label'],
            'method_used': analysis_result.get('model_name', 'Forensic Heuristic Analysis'),
            'sha256': sha256_hash,
            'file_size': formatted_size,
            'face_count': analysis_result.get('face_count', 0),
            'frames_analyzed': frames_cnt,
            'suspicious_frame_count': sus_frames_cnt,
            'face_crops': analysis_result.get('face_crops', []),
            'signals': analysis_result.get('signals', []),
            'details': {
                'analysis_details': details_map,
                'impersonation_reasons': impersonation_result.get('reasons', []),
                'target_identity': target_identity,
                'risk_summary': risk_summary.get('summary', []),
                'verdict_label': risk_summary['verdict_label'],
                'ai_status_text': risk_summary['ai_status_text'],
                'frames_analyzed': frames_cnt,
                'suspicious_frame_count': sus_frames_cnt
            }
        }

        pdf_filename = f"report_{evidence_id}.pdf"
        pdf_path = os.path.join(Config.EVIDENCE_FOLDER, pdf_filename)
        generate_pdf_report(record_data, pdf_path)
        record_data['report_pdf_path'] = pdf_filename

        save_analysis(Config.DATABASE_PATH, record_data)

        return jsonify({
            'success': True,
            'evidence_id': evidence_id,
            'redirect_url': url_for('result_page', evidence_id=evidence_id)
        })

    except Exception as e:
        if os.path.exists(upload_path):
            os.remove(upload_path)
        return jsonify({'error': f'Forensic processing failed: {str(e)}'}), 500

@app.route('/result/<evidence_id>')
def result_page(evidence_id):
    analysis = get_analysis_by_evidence_id(Config.DATABASE_PATH, evidence_id)
    if not analysis:
        flash('Evidence ID record not found.', 'danger')
        return redirect(url_for('history'))
    return render_template('result.html', analysis=analysis)

@app.route('/history')
def history():
    media_filter = request.args.get('media', 'all')
    risk_filter = request.args.get('risk', 'all')
    search_query = request.args.get('q', '').strip()

    records = get_all_analyses(
        Config.DATABASE_PATH,
        media_type=media_filter,
        risk_filter=risk_filter,
        search_query=search_query
    )
    return render_template(
        'history.html',
        records=records,
        current_media=media_filter,
        current_risk=risk_filter,
        search_query=search_query
    )

@app.route('/evidence')
def evidence():
    records = get_all_analyses(Config.DATABASE_PATH)
    return render_template('evidence.html', records=records)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/report/<evidence_id>/download')
def download_report(evidence_id):
    analysis = get_analysis_by_evidence_id(Config.DATABASE_PATH, evidence_id)
    if not analysis or not analysis.get('report_pdf_path'):
        abort(404)
        
    pdf_filename = analysis['report_pdf_path']
    return send_from_directory(Config.EVIDENCE_FOLDER, pdf_filename, as_attachment=True, download_name=f"DeepGuard_Forensic_Report_{evidence_id}.pdf")

@app.route('/uploads/<filename>')
def serve_upload(filename):
    if os.path.exists(os.path.join(Config.UPLOAD_FOLDER, filename)):
        return send_from_directory(Config.UPLOAD_FOLDER, filename)
    elif os.path.exists(os.path.join(Config.EVIDENCE_FOLDER, filename)):
        return send_from_directory(Config.EVIDENCE_FOLDER, filename)
    abort(404)

if __name__ == '__main__':
    print("=" * 60)
    print("  DeepGuard -- AI Deepfake & Impersonation Shield (SIH 2026)")
    print("  Server running on http://127.0.0.1:5000")
    print("=" * 60)
    app.run(debug=True, host='127.0.0.1', port=5000)
