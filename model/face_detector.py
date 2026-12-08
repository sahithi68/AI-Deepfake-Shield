import cv2
import os
import numpy as np

def detect_and_crop_faces(image_input, evidence_folder, evidence_id_prefix="face"):
    """Ultra-fast face detection & crop extractor."""
    if isinstance(image_input, str):
        img = cv2.imread(image_input)
    else:
        img = image_input

    if img is None:
        return 0, [], [], []

    h_img, w_img = img.shape[:2]
    
    # Scale down for ultra-fast processing if larger than 640px
    scale_factor = 1.0
    if max(h_img, w_img) > 640:
        scale_factor = 640.0 / max(h_img, w_img)
        proc_img = cv2.resize(img, (int(w_img * scale_factor), int(h_img * scale_factor)), interpolation=cv2.INTER_NEAREST)
    else:
        proc_img = img

    proc_h, proc_w = proc_img.shape[:2]
    faces = []

    # Method A: Haar CascadeClassifier
    if hasattr(cv2, 'CascadeClassifier'):
        try:
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            face_cascade = cv2.CascadeClassifier(cascade_path)
            gray = cv2.cvtColor(proc_img, cv2.COLOR_BGR2GRAY)
            detected = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=4, minSize=(25, 25))
            if len(detected) > 0:
                for (x, y, w, h) in detected:
                    # Rescale bounding box to original dimensions
                    faces.append((
                        int(x / scale_factor),
                        int(y / scale_factor),
                        int(w / scale_factor),
                        int(h / scale_factor)
                    ))
        except Exception:
            faces = []

    # Method B: Fast YCrCb Skin Contour fallback
    if not faces:
        ycrcb = cv2.cvtColor(proc_img, cv2.COLOR_BGR2YCrCb)
        lower_skin = np.array([0, 133, 77], dtype=np.uint8)
        upper_skin = np.array([255, 173, 127], dtype=np.uint8)
        skin_mask = cv2.inRange(ycrcb, lower_skin, upper_skin)
        
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        skin_mask = cv2.erode(skin_mask, kernel, iterations=1)
        skin_mask = cv2.dilate(skin_mask, kernel, iterations=1)
        
        contours, _ = cv2.findContours(skin_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for c in contours:
            area = cv2.contourArea(c)
            if area > (proc_h * proc_w * 0.02):
                x, y, w, h = cv2.boundingRect(c)
                aspect_ratio = float(w) / h
                if 0.55 <= aspect_ratio <= 1.4:
                    faces.append((
                        int(x / scale_factor),
                        int(y / scale_factor),
                        int(w / scale_factor),
                        int(h / scale_factor)
                    ))

    face_count = len(faces)
    bounding_boxes = []
    crop_paths = []
    face_signals = []

    os.makedirs(evidence_folder, exist_ok=True)
    gray_orig = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    for idx, (x, y, w, h) in enumerate(faces[:4]): # Limit top 4 faces for performance
        bounding_boxes.append({'x': int(x), 'y': int(y), 'w': int(w), 'h': int(h)})
        
        pad_x = int(w * 0.1)
        pad_y = int(h * 0.1)
        x1 = max(0, x - pad_x)
        y1 = max(0, y - pad_y)
        x2 = min(w_img, x + w + pad_x)
        y2 = min(h_img, y + h + pad_y)
        
        face_crop = img[y1:y2, x1:x2]
        
        crop_filename = f"{evidence_id_prefix}_face_{idx+1}.jpg"
        crop_full_path = os.path.join(evidence_folder, crop_filename)
        cv2.imwrite(crop_full_path, face_crop)
        crop_paths.append(crop_filename)

        face_gray = gray_orig[y1:y2, x1:x2]
        laplacian_var = float(cv2.Laplacian(face_gray, cv2.CV_64F).var()) if face_gray.size > 0 else 0.0
        
        face_signals.append({
            'face_index': idx + 1,
            'laplacian_variance': float(round(laplacian_var, 2)),
            'suspicious_blur': laplacian_var < 50.0 or laplacian_var > 1500.0,
            'box': {'x': int(x), 'y': int(y), 'w': int(w), 'h': int(h)}
        })

    return face_count, bounding_boxes, crop_paths, face_signals
