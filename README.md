# DeepGuard — AI Deepfake & Impersonation Shield

> **SIH 2026 Internal Hackathon Project**  
> *"Detect. Verify. Protect."*

DeepGuard is a cybersecurity prototype for detecting AI-generated or manipulated media while protecting users from impersonation, blackmail, fraud, misinformation, and online abuse. The app is designed to correctly distinguish genuine human media from AI-generated or manipulated media, and it does not intentionally reverse the classification.

## Demo Mode and Model Integration

This repository is intentionally structured as a working prototype with a clear model integration boundary:

- The frontend is a Flask-based web app served from the routes in `app.py`.
- The backend/API layer is the Flask route logic in `app.py` and the database access in `database/db.py`.
- The detection abstraction lives in `model/deepfake_service.py`.
- The real detection model/API integration point is the `DeepfakeDetectionService.run_analysis_pipeline(...)` method in `model/deepfake_service.py`.
- For this prototype, the app runs in explicit `DEMO MODE` with deterministic logic for genuine, manipulated, and ambiguous samples.
- In production, replace the logic inside `run_analysis_pipeline` with calls to a trained deepfake detector or external ML service (for example, a hosted model API, edge inference service, or managed AI endpoint).

The app intentionally labels results as `REAL`, `AI_GENERATED`, or `UNCERTAIN`, and the severity mapping follows the non-reversed rules:

- `REAL` => low risk
- `AI_GENERATED` => high/critical risk
- `UNCERTAIN` => medium risk with a warning that further verification is required

## Safety and Evidence Handling

- Uploaded media is validated for file type and size.
- The app preserves the hash and evidence record instead of publicly exposing user uploads.
- Suspicious content includes a report and protection workflow intended for preserving evidence and guiding the user to the right reporting channels.
- The prototype never automatically publishes or shares uploaded media.

## Demo sample expectations

The built-in demo logic is deterministic and clearly labelled. It does not pretend to be a real AI model:

- `genuine_human_interview.mp4` => `REAL`
- `synthetic_face_swap_promo.mp4` => `AI_GENERATED`
- `low_quality_ambiguous_demo.mp4` => `UNCERTAIN`

## Run locally

```bash
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`

## Tests

```bash
python -m unittest discover -s tests -v
```

---

## 🛡️ Core Capabilities

1. **AI Image Deepfake Detection**: Combines Error Level Analysis (ELA), Fast Fourier Transform (FFT) 2D frequency spectrum analysis, and color constancy variance.
2. **Video Manipulation Forensics**: Frame extraction, face detection & tracking, suspicious frame flagging, and frame-to-frame temporal jitter analysis.
3. **Voice Clone / Synthetic Audio Analysis**: Pitch contour stability ($F_0$), Zero Crossing Rate (ZCR), and spectral centroid weighting for neural vocoder artifact detection.
4. **Identity Impersonation Assessment**: Contextual risk evaluator classifying identity misuse risk into LOW, MEDIUM, or HIGH with clear diagnostic bullet points.
5. **Unified Risk Engine**: Calculates a 0–100 risk score categorized into LOW (0–29), MEDIUM (30–59), HIGH (60–79), and CRITICAL (80–100).
6. **SHA-256 Evidence Chain Preservation**: Cryptographic hashing of raw media streams before processing to maintain digital evidence integrity.
7. **Actionable Forensic Reports**: One-click ReportLab PDF report generation with Evidence ID certificate (`DG-2026-XXXX`).

---

## 🏗️ Technology Stack

- **Backend**: Python 3, Flask, Werkzeug
- **AI / ML / Forensics**: OpenCV, Pillow (PIL), NumPy, SciPy, scikit-learn
- **Database**: SQLite3
- **PDF Engine**: ReportLab
- **Frontend**: HTML5, Vanilla JavaScript, Custom CSS3 (Dark Navy / Electric Blue / Cyan theme), Chart.js
- **Testing**: Python unittest / pytest

---

## 📁 Directory Structure

```
DeepGuard/
├── app.py                      # Flask Server & API Routes
├── config.py                   # Storage Paths & Security Limits
├── requirements.txt            # Python Package Dependencies
├── README.md                   # Project Documentation
├── .gitignore
│
├── model/                      # Forensic Detection & AI Engines
│   ├── __init__.py
│   ├── image_detector.py       # ELA, FFT, and Image Manipulation Classifier
│   ├── video_detector.py       # Frame Extraction & Temporal Jitter Tracking
│   ├── audio_detector.py       # Pitch & Spectral Voice Clone Detection
│   ├── face_detector.py        # OpenCV Face Detection & Crop Saver
│   ├── impersonation_detector.py # Identity Misuse Assessor
│   └── risk_engine.py          # Unified Risk Scoring Engine (0-100 Score)
│
├── database/                   # Database Layer
│   ├── __init__.py
│   └── db.py                   # SQLite Connection & Telemetry Analytics
│
├── utils/                      # Utilities
│   ├── __init__.py
│   ├── file_utils.py           # File Storage & Category Determination
│   ├── hashing.py              # SHA-256 Hashing & Evidence ID Generator
│   ├── validation.py           # Path Security & Extension Whitelisting
│   └── report_generator.py     # PDF Forensic Report Engine
│
├── templates/                  # HTML Templates
│   ├── base.html
│   ├── index.html
│   ├── dashboard.html
│   ├── analyze.html
│   ├── result.html
│   ├── history.html
│   ├── evidence.html
│   └── about.html
│
├── static/                     # Web Assets
│   ├── css/style.css
│   └── js/
│       ├── main.js
│       ├── analyzer.js
│       └── dashboard.js
│
├── uploads/                    # Secure Uploads Directory
├── evidence/                   # Evidence Crops & Generated PDF Reports
└── tests/                      # Automated Unit Test Suite
    ├── test_app.py
    └── test_validation.py
```

---

## 🚀 How to Run Locally

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```
Open your browser at `http://127.0.0.1:5000`

### 3. Run Automated Unit Tests
```bash
python -m unittest discover tests
```
