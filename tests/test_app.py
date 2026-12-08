import unittest
import os
import sys
import io
from PIL import Image

# Add parent directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from config import Config
from database.db import init_db

class TestFlaskEndpoints(unittest.TestCase):

    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.client = app.test_client()
        init_db(Config.DATABASE_PATH)

    def test_landing_page(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'DeepGuard', response.data)

    def test_dashboard_page(self):
        response = self.client.get('/dashboard')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Forensic Security Dashboard', response.data)

    def test_analyze_page(self):
        response = self.client.get('/analyze')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Digital Media Forensic Console', response.data)

    def test_history_page(self):
        response = self.client.get('/history')
        self.assertEqual(response.status_code, 200)

    def test_evidence_page(self):
        response = self.client.get('/evidence')
        self.assertEqual(response.status_code, 200)

    def test_about_page(self):
        response = self.client.get('/about')
        self.assertEqual(response.status_code, 200)

    def test_full_image_analysis_api_flow(self):
        # Create a test image in memory
        img = Image.new('RGB', (200, 200), color=(0, 102, 255))
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)

        data = {
            'media_file': (img_bytes, 'test_sample.jpg'),
            'target_identity': 'Test Identity'
        }

        response = self.client.post('/api/analyze', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 200)
        
        json_data = response.get_json()
        self.assertTrue(json_data.get('success'))
        self.assertIn('evidence_id', json_data)

        # Test Result Page retrieval for generated Evidence ID
        ev_id = json_data['evidence_id']
        res = self.client.get(f'/result/{ev_id}')
        self.assertEqual(res.status_code, 200)
        self.assertIn(ev_id.encode(), res.data)

        # Test PDF Report Download
        pdf_res = self.client.get(f'/report/{ev_id}/download')
        self.assertEqual(pdf_res.status_code, 200)

if __name__ == '__main__':
    unittest.main()
