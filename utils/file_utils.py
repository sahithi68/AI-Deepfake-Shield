import os

def ensure_directories_exist(*dirs):
    """Ensure that required directories exist on disk."""
    for directory in dirs:
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

def get_media_type(extension, config):
    """Determine media category based on file extension."""
    ext = extension.lower().lstrip('.')
    if ext in config.ALLOWED_IMAGE_EXTENSIONS:
        return 'image'
    elif ext in config.ALLOWED_VIDEO_EXTENSIONS:
        return 'video'
    elif ext in config.ALLOWED_AUDIO_EXTENSIONS:
        return 'audio'
    return 'unknown'

def format_file_size(size_bytes):
    """Format file size in human-readable format."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.2f} MB"
