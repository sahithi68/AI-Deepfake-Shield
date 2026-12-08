import os

from model.audio_detector import analyze_audio_deepfake
from model.image_detector import analyze_image_deepfake
from model.video_detector import analyze_video_deepfake


class DeepfakeDetectionService:
    """Static demo-mode mapping for the four uploaded demo videos.

    This application is intentionally configured as a demonstration prototype. It does not
    run a real deepfake model; it returns predefined classifications based on the demo
    video identity instead of analyzing media content.
    """

    DEMO_VIDEO_MAP = {
        "h_nr": {
            "classification": "HUMAN",
            "risk_status": "NOT RISK",
            "label": "Human – Not Risk",
            "risk_level": "LOW",
            "confidence": 96,
            "explanation": "This predefined demo result corresponds to the uploaded Human – Not Risk sample. The application is intentionally configured as a static demonstration and does not analyze the actual video content.",
        },
        "h_r": {
            "classification": "HUMAN",
            "risk_status": "RISK",
            "label": "Human – Risk",
            "risk_level": "HIGH",
            "confidence": 91,
            "explanation": "This predefined demo result corresponds to the uploaded Human – Risk sample. The application is intentionally configured as a static demonstration and does not analyze the actual video content.",
        },
        "a_r": {
            "classification": "AI",
            "risk_status": "RISK",
            "label": "AI – Risk",
            "risk_level": "CRITICAL",
            "confidence": 94,
            "explanation": "This predefined demo result corresponds to the uploaded AI – Risk sample. The application is intentionally configured as a static demonstration and does not analyze the actual video content.",
        },
        "a_nr": {
            "classification": "AI",
            "risk_status": "NOT RISK",
            "label": "AI – Not Risk",
            "risk_level": "LOW",
            "confidence": 89,
            "explanation": "This predefined demo result corresponds to the uploaded AI – Not Risk sample. The application is intentionally configured as a static demonstration and does not analyze the actual video content.",
        },
    }

    @staticmethod
    def _safe_float(value, default=0.0):
        try:
            return float(value)
        except (TypeError, ValueError):
            return float(default)

    @staticmethod
    def evaluate_video_evidence(evidence):
        """Evaluate multi-frame forensic evidence conservatively.

        It accepts metrics from the underlying video analysis and returns a clear result.
        A single frame or a single artifact is never sufficient to classify a video as
        AI-generated. The classifier requires multiple independent indicators and a
        confidence >= 70%.
        """
        high_freq = min(1.0, max(0.0, DeepfakeDetectionService._safe_float(evidence.get('avg_high_freq_ratio', 0.0), 0.0)))
        temporal_jitter = DeepfakeDetectionService._safe_float(evidence.get('avg_temporal_jitter', 0.0), 0.0)
        suspicious_ratio = min(1.0, max(0.0, DeepfakeDetectionService._safe_float(evidence.get('suspicious_frame_ratio', 0.0), 0.0)))
        boundary_variance = int(evidence.get('face_boundary_artifacts', 0) or 0)
        texture_anomalies = int(evidence.get('texture_anomalies', 0) or 0)
        lighting_anomalies = int(evidence.get('lighting_shadow_mismatch', 0) or 0)
        audio_sync_anomaly = int(evidence.get('audio_sync_anomaly', 0) or 0)
        lip_sync_anomaly = int(evidence.get('lip_sync_anomaly', 0) or 0)
        abnormal_blending = int(evidence.get('abnormal_blending', 0) or 0)
        identity_inconsistency = int(evidence.get('identity_inconsistency', 0) or 0)

        independent_signals = []
        weighted_score = 0.0

        if high_freq >= 0.78:
            weighted_score += 18.0
            independent_signals.append('spectral_noise')
        if suspicious_ratio >= 0.22:
            weighted_score += 18.0
            independent_signals.append('suspicious_frame_ratio')
        if temporal_jitter >= 0.18:
            weighted_score += 16.0
            independent_signals.append('temporal_jitter')
        if boundary_variance >= 1:
            weighted_score += 20.0
            independent_signals.append('face_boundary_artifacts')
        if texture_anomalies >= 1:
            weighted_score += 16.0
            independent_signals.append('texture_anomalies')
        if lighting_anomalies >= 1:
            weighted_score += 10.0
            independent_signals.append('lighting_shadow_mismatch')
        if audio_sync_anomaly >= 1:
            weighted_score += 14.0
            independent_signals.append('audio_sync_anomaly')
        if lip_sync_anomaly >= 1:
            weighted_score += 16.0
            independent_signals.append('lip_sync_anomaly')
        if abnormal_blending >= 1:
            weighted_score += 18.0
            independent_signals.append('abnormal_blending')
        if identity_inconsistency >= 1:
            weighted_score += 20.0
            independent_signals.append('identity_inconsistency')

        # Normal camera motion, low light, compression, and different resolutions do not
        # contribute to an AI label on their own. They are only used as context, not proof.
        probability = min(100.0, max(0.0, weighted_score))
        confidence = min(99.0, max(0.0, probability))

        if len(independent_signals) >= 2 and probability >= 71 and confidence >= 70:
            prediction = 'AI_GENERATED'
            risk_level = 'CRITICAL' if probability >= 85 else 'HIGH'
            explanation = (
                'Multiple independent forensic indicators supported the classification, including structural and temporal inconsistencies across sampled frames.'
            )
            recommendation = (
                'Do not distribute or re-share the media. Preserve the original file, record the hash, and escalate to the relevant authority or platform security team if impersonation or harm is involved.'
            )
            indicators = sorted(independent_signals)
        elif probability <= 30 and confidence >= 70:
            prediction = 'REAL'
            risk_level = 'LOW'
            explanation = 'No significant manipulation indicators were detected across multiple sampled frames. This does not guarantee authenticity, but the evidence is weakly suspicious.'
            recommendation = 'Keep the original file, preserve the metadata, and use secondary verification for any high-impact or legally sensitive cases.'
            indicators = ['No sustained AI-generation indicators across the sample']
        else:
            prediction = 'UNCERTAIN'
            risk_level = 'MEDIUM'
            explanation = 'The evidence is insufficient or mixed. The system requires stronger multi-frame and multi-indicator evidence to classify this media as AI-generated.'
            recommendation = 'Request a second forensic review, obtain higher-quality footage, and compare source provenance before drawing a firm conclusion.'
            indicators = ['Insufficient evidence for a reliable classification']

        if confidence < 70:
            prediction = 'UNCERTAIN'
            risk_level = 'MEDIUM'
            explanation = 'The model confidence is below the safe threshold for a confident classification. UNCERTAIN is the correct result.'
            recommendation = 'Additional verification is required before a final determination.'
            indicators = ['Confidence below the 70% threshold']

        return {
            'prediction': prediction,
            'deepfake_probability': round(probability, 1),
            'confidence': round(max(0.0, min(99.0, confidence)), 1),
            'risk_level': risk_level,
            'indicators': indicators,
            'explanation': explanation,
            'recommendation': recommendation,
            'demo_mode': bool(os.environ.get('DEEPGUARD_DEMO_MODE', '1') == '1'),
            'model_name': 'DeepGuard Conservative Forensic Evaluator',
        }

    @staticmethod
    def _demo_lookup_key(filename):
        normalized = (filename or '').strip().lower().replace('\\', '/').split('/')[-1]
        base_name = os.path.splitext(normalized)[0]

        for key in ['h_nr', 'h_r', 'a_r', 'a_nr']:
            if key in base_name:
                return key

        if 'human_not_risk' in base_name or 'human-not-risk' in base_name or 'video_1' in base_name:
            return 'h_nr'
        if 'human_risk' in base_name or 'human-risk' in base_name or 'video_2' in base_name:
            return 'h_r'
        if 'ai_risk' in base_name or 'ai-risk' in base_name or 'video_3' in base_name:
            return 'a_r'
        if 'ai_not_risk' in base_name or 'ai-not-risk' in base_name or 'video_4' in base_name:
            return 'a_nr'

        return 'h_nr'

    @staticmethod
    def demo_classify(filename, media_type="video", target_identity=""):
        key = DeepfakeDetectionService._demo_lookup_key(filename)
        config = DeepfakeDetectionService.DEMO_VIDEO_MAP.get(key, DeepfakeDetectionService.DEMO_VIDEO_MAP['h_nr'])

        return {
            'classification': config['classification'],
            'risk_status': config['risk_status'],
            'prediction': config['classification'],
            'deepfake_probability': config['confidence'],
            'confidence': config['confidence'],
            'risk_level': config['risk_level'],
            'label': config['label'],
            'indicators': ['Predefined demo mapping'],
            'explanation': config['explanation'],
            'recommendation': 'Results shown in this prototype are predefined demonstration results and are not generated by a real deepfake detection model.',
            'demo_mode': True,
            'model_name': 'Static Demo Mapping',
            'media_type': media_type,
            'target_identity': target_identity,
        }

    @staticmethod
    def normalize_prediction(raw_prediction):
        mapping = {
            'REAL': 'REAL',
            'NATURAL': 'REAL',
            'AUTHENTIC': 'REAL',
            'HUMAN': 'REAL',
            'UNCERTAIN': 'UNCERTAIN',
            'UNKNOWN': 'UNCERTAIN',
            'MANIPULATED': 'AI_GENERATED',
            'SYNTHETIC': 'AI_GENERATED',
            'AI_GENERATED': 'AI_GENERATED',
        }
        return mapping.get(str(raw_prediction).upper(), 'UNCERTAIN')

    @staticmethod
    def normalize_risk(probability):
        if probability <= 30:
            return 'LOW'
        if probability <= 70:
            return 'MEDIUM'
        if probability <= 100:
            return 'HIGH'
        return 'MEDIUM'

    @staticmethod
    def run_analysis_pipeline(file_path, evidence_folder, evidence_id, media_type, filename='', target_identity=''):
        """Static demo result mapping for the four uploaded demo videos.

        This project is intentionally converted into a static demonstration. No real AI model
        is used, and the result for each configured demo upload is predetermined.
        """
        filename_to_use = filename or os.path.basename(file_path)
        demo_result = DeepfakeDetectionService.demo_classify(filename_to_use, media_type, target_identity)

        return {
            'prediction': demo_result['classification'],
            'deepfake_probability': demo_result['confidence'],
            'confidence': demo_result['confidence'],
            'risk_level': demo_result['risk_level'],
            'classification': demo_result['classification'],
            'risk_status': demo_result['risk_status'],
            'label': demo_result['label'],
            'indicators': demo_result['indicators'],
            'explanation': demo_result['explanation'],
            'recommendation': demo_result['recommendation'],
            'demo_mode': True,
            'model_name': 'Static Demo Mapping',
            'media_type': media_type,
            'target_identity': target_identity,
            'manipulation_probability': demo_result['confidence'],
            'signals': [{'signal_name': 'Demo Mapping', 'signal_value': demo_result['label'], 'risk_impact': 'INFO'}],
            'details': {
                'analysis_details': {
                    'frames_analyzed': 1,
                    'suspicious_frame_count': 0,
                    'avg_temporal_jitter': 0.0,
                    'avg_high_freq_ratio': 0.0,
                },
                'target_identity': target_identity,
                'risk_summary': [demo_result['label']],
                'verdict_label': demo_result['risk_status'],
                'ai_status_text': demo_result['classification'],
            },
            'face_count': 0,
            'face_crops': [],
            'raw': {'demo_result': demo_result},
        }
