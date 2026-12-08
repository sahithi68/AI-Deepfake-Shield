import hashlib
import uuid

def calculate_sha256(file_path_or_bytes):
    """Compute SHA-256 hash of a file or byte stream."""
    sha256_hash = hashlib.sha256()
    
    if isinstance(file_path_or_bytes, (str, bytes)) and isinstance(file_path_or_bytes, str):
        with open(file_path_or_bytes, "rb") as f:
            for byte_block in iter(lambda: f.read(65536), b""):
                sha256_hash.update(byte_block)
    elif isinstance(file_path_or_bytes, bytes):
        sha256_hash.update(file_path_or_bytes)
    else:
        # File object
        file_path_or_bytes.seek(0)
        for byte_block in iter(lambda: file_path_or_bytes.read(65536), b""):
            sha256_hash.update(byte_block)
        file_path_or_bytes.seek(0)

    return sha256_hash.hexdigest().upper()

def generate_evidence_id():
    """Generate a unique forensic Evidence ID following standard DG-2026-XXXX format."""
    unique_suffix = uuid.uuid4().hex[:8].upper()
    return f"DG-2026-{unique_suffix}"
