import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from studio import plan_episode, save_episode

class StudioTests(unittest.TestCase):
    def test_plan(self):
        plan = plan_episode("Robot")
        self.assertEqual(sum(scene["seconds"] for scene in plan["scenes"]), 30)
        self.assertFalse(plan["publish_allowed"])

    def test_blank_title(self):
        with self.assertRaises(ValueError):
            plan_episode(" ")

    def test_storage(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.db"
            plan = plan_episode("Robot")
            job_id = save_episode(path, plan)
            with sqlite3.connect(path) as db:
                saved = db.execute("SELECT plan FROM episodes WHERE id = ?", (job_id,)).fetchone()
            self.assertEqual(json.loads(saved[0]), plan)

if __name__ == "__main__":
    unittest.main()
