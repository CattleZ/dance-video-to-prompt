import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from frame_quality import laplacian_score_path


class FrameQualityTests(unittest.TestCase):
    def test_same_jpeg_scores_equally_in_chinese_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            ascii_path = Path(tmp) / "frame.jpg"
            image = Image.new("RGB", (32, 32), "white")
            image.paste("black", (0, 0, 16, 32))
            image.save(ascii_path)
            chinese_path = Path(tmp) / "抽帧输出" / "关键帧.jpg"
            chinese_path.parent.mkdir()
            chinese_path.write_bytes(ascii_path.read_bytes())

            expected = laplacian_score_path(ascii_path)
            self.assertGreater(expected, 0)
            self.assertEqual(laplacian_score_path(chinese_path), expected)

    def test_missing_frame_raises_read_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "缺失.jpg"
            with self.assertRaises(FileNotFoundError) as error:
                laplacian_score_path(path)
            self.assertEqual(error.exception.filename, str(path))

    def test_undecodable_frame_reports_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "坏帧.jpg"
            for data in (b"", b"not a jpeg"):
                with self.subTest(data=data):
                    path.write_bytes(data)
                    with self.assertRaises(ValueError) as error:
                        laplacian_score_path(path)
                    self.assertIn(str(path), str(error.exception))
