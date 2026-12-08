import os
import uuid
from werkzeug.utils import secure_filename

def allowed_file(filename, config):
    """Verify if the file extension is strictly allowed by configuration."""
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in config.ALLOWED_EXTENSIONS

def sanitize_and_secure_filename(filename):
    """
    Sanitize raw filename using werkzeug secure_filename and append a unique UUID prefix
    to prevent file overwrites, execution attempts, and path traversal attacks.
    """
    clean_name = secure_filename(filename)
    if not clean_name:
        clean_name = "unnamed_file"
    
    name, ext = os.path.splitext(clean_name)
    unique_name = f"{name}_{uuid.uuid4().hex[:8]}{ext.lower()}"
    return clean_name, unique_name

def is_safe_path(base_dir, path, follow_symlinks=True):
    """Prevent path traversal vulnerabilities."""
    if follow_symlinks:
        matchpath = os.path.realpath(path)
        base = os.path.realpath(base_dir)
    else:
        matchpath = os.path.abspath(path)
        base = os.path.abspath(base_dir)
    return os.path.commonpath([os.path.normcase(base), os.path.normcase(matchpath)]) == os.path.normcase(base)
