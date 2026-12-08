import unittest
import os
import sys

# Add parent directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import Config
from utils.validation import allowed_file, sanitize_and_secure_filename, is_safe_path
from utils.hashing import calculate_sha256, generate_evidence_id
from utils.file_utils import get_media_type

class TestValidationAndHashing(unittest.TestCase):

    def test_allowed_file(self):
        self.assertTrue(allowed_file('sample.jpg', Config))
        self.assertTrue(allowed_file('video.mp4', Config))
        self.assertTrue(allowed_file('recording.wav', Config))
        self.assertFalse(allowed_file('script.py', Config))
        self.assertFalse(allowed_file('executable.exe', Config))

    def test_sanitize_filename(self):
        raw_name = "../../etc/passwd_image.png"
        clean_name, unique_name = sanitize_and_secure_filename(raw_name)
        self.assertNotIn("..", clean_name)
        self.assertTrue(unique_name.endswith('.png'))

    def test_sha256_calculation(self):
        sample_bytes = b"DeepGuard Forensic Payload SIH 2026"
        hash1 = calculate_sha256(sample_bytes)
        hash2 = calculate_sha256(sample_bytes)
        self.assertEqual(hash1, hash2)
        self.assertEqual(len(hash1), 64)

    def test_evidence_id_generation(self):
        ev_id = generate_evidence_id()
        self.assertTrue(ev_id.startswith("DG-2026-"))
        self.assertEqual(len(ev_id), 16)

    def test_media_type_detection(self):
        self.assertEqual(get_media_type('png', Config), 'image')
        self.assertEqual(get_media_type('mp4', Config), 'video')
        self.assertEqual(get_media_type('wav', Config), 'audio')
        self.assertEqual(get_media_type('pdf', Config), 'unknown')

if __name__ == '__main__':
    unittest.main()
