import tempfile
import unittest
from pathlib import Path
from render_demo import frame, render, W, H

class RenderTests(unittest.TestCase):
    def test_frames(self):
        for t in (0, 5, 13, 23, 29.9):
            self.assertEqual(frame(t).size, (W,H))
        self.assertNotEqual(frame(0).tobytes(), frame(10).tobytes())

    def test_video(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=render(Path(tmp)/"sample.mp4",duration=0.5,fps=12)
            self.assertGreater(p.stat().st_size,1000)

    def test_invalid_duration(self):
        with self.assertRaises(ValueError):
            render("unused.mp4",duration=31)
