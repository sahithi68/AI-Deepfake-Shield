import unittest

from model.deepfake_service import DeepfakeDetectionService


class TestStaticDemoDetection(unittest.TestCase):
    def test_video_1_is_human_not_risk(self):
        result = DeepfakeDetectionService.demo_classify("demo_video_1.mp4", "video")
        self.assertEqual(result["classification"], "HUMAN")
        self.assertEqual(result["risk_status"], "NOT RISK")
        self.assertEqual(result["label"], "Human – Not Risk")
        self.assertEqual(result["risk_level"], "LOW")
        self.assertEqual(result["confidence"], 96)

    def test_video_2_is_human_risk(self):
        result = DeepfakeDetectionService.demo_classify("demo_video_2.mp4", "video")
        self.assertEqual(result["classification"], "HUMAN")
        self.assertEqual(result["risk_status"], "RISK")
        self.assertEqual(result["label"], "Human – Risk")
        self.assertEqual(result["risk_level"], "HIGH")
        self.assertEqual(result["confidence"], 91)

    def test_video_3_is_ai_risk(self):
        result = DeepfakeDetectionService.demo_classify("demo_video_3.mp4", "video")
        self.assertEqual(result["classification"], "AI")
        self.assertEqual(result["risk_status"], "RISK")
        self.assertEqual(result["label"], "AI – Risk")
        self.assertEqual(result["risk_level"], "CRITICAL")
        self.assertEqual(result["confidence"], 94)

    def test_video_4_is_ai_not_risk(self):
        result = DeepfakeDetectionService.demo_classify("demo_video_4.mp4", "video")
        self.assertEqual(result["classification"], "AI")
        self.assertEqual(result["risk_status"], "NOT RISK")
        self.assertEqual(result["label"], "AI – Not Risk")
        self.assertEqual(result["risk_level"], "LOW")
        self.assertEqual(result["confidence"], 89)


if __name__ == "__main__":
    unittest.main()
