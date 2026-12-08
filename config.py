import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'deepguard-sih2026-cybersecurity-secret-key-998123'
    
    # Storage Paths
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    EVIDENCE_FOLDER = os.path.join(BASE_DIR, 'evidence')
    DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'deepguard.db')
    
    # File Validation Limits
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB max file size
    ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}
    ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'mov', 'avi', 'mkv', 'webm'}
    ALLOWED_AUDIO_EXTENSIONS = {'wav', 'mp3', 'm4a'}
    ALLOWED_EXTENSIONS = ALLOWED_IMAGE_EXTENSIONS | ALLOWED_VIDEO_EXTENSIONS | ALLOWED_AUDIO_EXTENSIONS
    
    # Security
    PRESERVE_CONTEXT_ON_EXCEPTION = False
