import unittest
from engine import CHARACTERS, demo_script, produce, validate_script

class EngineTests(unittest.TestCase):
    def test_demo(self):
        plan = produce("Wheel")
        self.assertEqual(sum(s["seconds"] for s in plan["scenes"]), 30)
        self.assertEqual(plan["character_bible"], CHARACTERS)
        self.assertFalse(plan["publish_allowed"])
        self.assertEqual(plan["review"]["originality"], "not_verified")

    def test_ollama_contract(self):
        def fake(prompt, model):
            self.assertIn("Character bible", prompt)
            self.assertIn("Wheel", prompt)
            self.assertEqual(model, "test-model")
            return demo_script("Wheel")
        self.assertEqual(produce("Wheel", "ollama", "test-model", fake)["backend"], "ollama")

    def test_unknown_character(self):
        script = demo_script("Wheel")
        script["scenes"][0]["characters"] = ["unknown"]
        with self.assertRaises(ValueError):
            validate_script(script)

    def test_invalid_duration(self):
        script = demo_script("Wheel")
        script["scenes"][0]["seconds"] = 99
        with self.assertRaises(ValueError):
            validate_script(script)

    def test_invalid_shape(self):
        with self.assertRaises(ValueError):
            validate_script({"scenes": None})

    def test_blank_title(self):
        with self.assertRaises(ValueError):
            produce(" ")
