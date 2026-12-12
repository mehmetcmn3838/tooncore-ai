import unittest
from scene_plan import compile_episode, demo, timeline, validate
from engine import demo_script

class ScenePlanTests(unittest.TestCase):
    def test_timeline(self):
        t=timeline(demo())
        self.assertEqual([(s["start"],s["end"]) for s in t],[(1,12),(13,24),(25,36),(37,48)])

    def test_variants(self):
        self.assertNotEqual(compile_episode("A")["shots"],compile_episode("B",variant="greeting")["shots"])

    def test_invalid_action(self):
        p=demo()
        p["shots"][0]["action"]="fly"
        with self.assertRaises(ValueError):
            validate(p)

    def test_invalid_duration(self):
        p=demo()
        p["shots"][0]["seconds"]=100
        with self.assertRaises(ValueError):
            validate(p)

    def test_fake_model_pipeline(self):
        calls=[]
        def generator(prompt,model):
            calls.append(prompt)
            return demo_script("Wheel") if len(calls)==1 else demo()
        p=compile_episode("Wheel","ollama","test",generator=generator)
        self.assertEqual(len(calls),2)
        self.assertIn("loose wheel",calls[1])
        self.assertFalse(p["publish_allowed"])
