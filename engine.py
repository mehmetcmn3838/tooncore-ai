"""TOONCORE v0.2: coordinated draft production with optional local Ollama."""
import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen

from studio import save_episode

CHARACTERS = {
    "bolt": {"name": "Bolt", "appearance": "small orange robot, square head, blue eyes",
             "personality": "curious, impulsive inventor"},
    "pixel": {"name": "Pixel", "appearance": "round teal robot, single amber eye",
              "personality": "patient, practical friend"},
}
BEATS = ("setup", "problem", "attempt", "resolution")
DURATIONS = (5, 8, 10, 7)

def ollama_generate(prompt, model, timeout=120):
    body = json.dumps({"model": model, "prompt": prompt, "stream": False,
                       "format": "json", "options": {"temperature": 0.7}}).encode()
    request = Request("http://127.0.0.1:11434/api/generate", data=body,
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=timeout) as response:
        result = json.load(response)
    return json.loads(result["response"])

def demo_script(title):
    actions = [
        "Bolt discovers a loose wheel on a tiny delivery cart.",
        "The wheel rolls away; Pixel spots it heading toward a puddle.",
        "Bolt builds a ramp while Pixel redirects the wheel into a basket.",
        "They fix the cart together; its bell rings and both celebrate.",
    ]
    return {"scenes": [
        {"beat": beat, "seconds": seconds, "action": action,
         "characters": ["bolt", "pixel"]}
        for beat, seconds, action in zip(BEATS, DURATIONS, actions)
    ]}

def validate_script(script):
    if not isinstance(script, dict):
        raise ValueError("Script must be an object")
    scenes = script.get("scenes")
    if not isinstance(scenes, list) or len(scenes) != len(BEATS):
        raise ValueError("Expected four scenes")
    clean = []
    for scene, beat, seconds in zip(scenes, BEATS, DURATIONS):
        if not isinstance(scene, dict) or scene.get("beat") != beat:
            raise ValueError("Unexpected scene beat")
        if type(scene.get("seconds")) is not int or scene["seconds"] != seconds:
            raise ValueError("Unexpected scene duration")
        action = scene.get("action")
        cast = scene.get("characters")
        if not isinstance(action, str) or not 1 <= len(action.strip()) <= 1000:
            raise ValueError("Missing or invalid scene action")
        if (not isinstance(cast, list) or not cast
                or any(not isinstance(c, str) or c not in CHARACTERS for c in cast)):
            raise ValueError("Unknown or missing character")
        clean.append({"beat": beat, "seconds": seconds, "action": action.strip(),
                      "characters": list(dict.fromkeys(cast))})
    return clean

def produce(title, backend="demo", model="qwen2.5:3b", generator=None):
    title = title.strip()
    if not title:
        raise ValueError("Episode title is required")
    if backend == "demo":
        raw = demo_script(title)
    elif backend == "ollama":
        prompt = ("Write an original, dialogue-free robot comedy short for this title: "
                  + json.dumps(title) + ". Character bible: " + json.dumps(CHARACTERS)
                  + ". Return only a JSON object with scenes array. Each scene has beat, "
                  "seconds, action (visual action in English), characters (array of IDs). "
                  "Use exactly these beat-duration pairs in order: "
                  + json.dumps(list(zip(BEATS, DURATIONS))))
        raw = (generator or ollama_generate)(prompt, model)
    else:
        raise ValueError("Unsupported backend")
    scenes = validate_script(raw)
    return {"version": "0.2", "title": title, "backend": backend,
            "status": "draft", "publish_allowed": False,
            "review": {"schema": "passed", "human_review": "required",
                       "originality": "not_verified"},
            "agents": ["character_registry", "script_writer", "schema_reviewer"],
            "character_bible": CHARACTERS, "scenes": scenes}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", default="The Runaway Wheel")
    parser.add_argument("--backend", choices=("demo", "ollama"), default="demo")
    parser.add_argument("--model", default="qwen2.5:3b")
    parser.add_argument("--db", default="data/studio.db")
    parser.add_argument("--output", default="data/episode.json")
    args = parser.parse_args()
    plan = produce(args.title, args.backend, args.model)
    db, output = Path(args.db), Path(args.output)
    if db.resolve() == output.resolve():
        parser.error("Database and output must be different paths")
    db.parent.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    record = {"id": save_episode(db, plan), **plan}
    output.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    print(output)

if __name__ == "__main__":
    main()
