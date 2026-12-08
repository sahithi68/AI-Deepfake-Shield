import cv2
import numpy as np
from PIL import Image, ImageChops, ImageEnhance
import os
import io
from model.face_detector import detect_and_crop_faces

def perform_ela(image_path, quality=90):
    """Fast Error Level Analysis (ELA) with max 800px downscaling."""
    try:
        original = Image.open(image_path).convert('RGB')
        
        # Fast resize if image is large
        if max(original.size) > 800:
            original.thumbnail((800, 800), Image.Resampling.NEAREST)

        buffer = io.BytesIO()
        original.save(buffer, 'JPEG', quality=quality)
        buffer.seek(0)
        resaved = Image.open(buffer)
        
        ela_img = ImageChops.difference(original, resaved)
        extrema = ela_img.getextrema()
        max_diff = max([ex[1] for ex in extrema]) or 1
            
        scale = 255.0 / max_diff
        ela_img = ImageEnhance.Brightness(ela_img).enhance(scale)
        
        ela_np = np.array(ela_img)
        ela_mean = float(np.mean(ela_np))
        ela_std = float(np.std(ela_np))
        
        return ela_mean, ela_std
    except Exception:
        return 0.0, 0.0

def perform_fft_frequency_analysis(img_np):
    """Fast FFT Frequency Analysis with max 640px scaling."""
    h, w = img_np.shape[:2]
    if max(h, w) > 640:
        scale = 640.0 / max(h, w)
        img_np = cv2.resize(img_np, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_NEAREST)

    if len(img_np.shape) == 3:
        gray = cv2.cvtColor(img_np, cv2.COLOR_BGR2GRAY)
    else:
        gray = img_np
        
    rows, cols = gray.shape
    crow, ccol = rows // 2, cols // 2
    
    f = np.fft.fft2(gray.astype(float))
    fshift = np.fft.fftshift(f)
    magnitude_spectrum = 20 * np.log(np.abs(fshift) + 1e-8)
    
    r = int(min(rows, cols) * 0.15)
    mask = np.ones((rows, cols), dtype=bool)
    mask[max(0, crow-r):min(rows, crow+r), max(0, ccol-r):min(cols, ccol+r)] = False
    
    high_freq_energy = np.sum(np.abs(fshift)[mask])
    total_energy = np.sum(np.abs(fshift)) + 1e-8
    high_freq_ratio = float(high_freq_energy / total_energy)
    spectrum_std = float(np.std(magnitude_spectrum))
    
    return high_freq_ratio, spectrum_std

def analyze_image_deepfake(image_path, evidence_folder, evidence_id):
    """Ultra-fast Image Deepfake Forensic Pipeline."""
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image file not found: {image_path}")

    img_bgr = cv2.imread(image_path)
    if img_bgr is None:
        raise ValueError("Invalid or corrupt image file.")

    height, width = img_bgr.shape[:2]
    
    # 1. Fast Face Detection
    face_count, bounding_boxes, crop_paths, face_signals = detect_and_crop_faces(
        img_bgr, evidence_folder, evidence_id
    )

    # 2. Fast ELA
    ela_mean, ela_std = perform_ela(image_path)

    # 3. Fast FFT
    high_freq_ratio, spectrum_std = perform_fft_frequency_analysis(img_bgr)

    # 4. Color Channel Variance
    b, g, r = cv2.split(img_bgr)
    color_var = float(np.std([np.mean(b), np.mean(g), np.mean(r)]))

    anomaly_score = 0.0
    signals = []

    if ela_std > 28.0:
        anomaly_score += 30.0
        signals.append({'name': 'Error Level Analysis (ELA)', 'value': f'High error variance ({ela_std:.1f})', 'impact': 'HIGH'})
    elif ela_std < 8.0:
        anomaly_score += 20.0
        signals.append({'name': 'Error Level Analysis (ELA)', 'value': f'Uniform error distribution ({ela_std:.1f})', 'impact': 'MEDIUM'})
    else:
        signals.append({'name': 'Error Level Analysis (ELA)', 'value': f'Normal error variance ({ela_std:.1f})', 'impact': 'LOW'})

    if high_freq_ratio > 0.85:
        anomaly_score += 35.0
        signals.append({'name': 'Frequency Domain Artifacts (FFT)', 'value': f'High-frequency grid noise ({high_freq_ratio:.2f})', 'impact': 'HIGH'})
    else:
        signals.append({'name': 'Frequency Domain Artifacts (FFT)', 'value': f'Standard frequency spectrum ({high_freq_ratio:.2f})', 'impact': 'LOW'})

    if face_count > 0:
        suspicious_faces = [f for f in face_signals if f.get('suspicious_blur')]
        if len(suspicious_faces) > 0:
            anomaly_score += 25.0
            signals.append({'name': 'Face Region Boundary Consistency', 'value': f'{len(suspicious_faces)} face(s) show boundary gradient mismatch', 'impact': 'HIGH'})
        else:
            signals.append({'name': 'Face Region Boundary Consistency', 'value': f'{face_count} face(s) detected with consistent gradients', 'impact': 'LOW'})

    if color_var < 2.5:
        anomaly_score += 15.0
        signals.append({'name': 'Color Constancy', 'value': f'Unnatural RGB channel balance ({color_var:.2f})', 'impact': 'MEDIUM'})

    manipulation_prob = min(98.5, max(5.0, anomaly_score + (15.0 if face_count > 0 and high_freq_ratio > 0.80 else 0.0)))
    
    if manipulation_prob >= 60.0:
        prediction = 'MANIPULATED'
        confidence = float(round(manipulation_prob, 1))
    elif manipulation_prob <= 35.0:
        prediction = 'REAL'
        confidence = float(round(100.0 - manipulation_prob, 1))
    else:
        prediction = 'UNCERTAIN'
        confidence = float(round(50.0 + abs(manipulation_prob - 50.0), 1))

    return {
        'prediction': prediction,
        'confidence': confidence,
        'manipulation_probability': float(round(manipulation_prob, 1)),
        'method_used': 'Forensic Heuristic Analysis',
        'face_count': face_count,
        'face_crops': crop_paths,
        'signals': signals,
        'details': {
            'image_dimensions': f"{width}x{height}",
            'ela_mean': float(round(ela_mean, 2)),
            'ela_std': float(round(ela_std, 2)),
            'high_freq_ratio': float(round(high_freq_ratio, 3)),
            'spectrum_std': float(round(spectrum_std, 2)),
            'color_variance': float(round(color_var, 2)),
            'face_bounding_boxes': bounding_boxes
        }
    }
