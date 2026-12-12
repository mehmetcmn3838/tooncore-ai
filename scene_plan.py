"""Compile an episode draft into a bounded, executable 3D storyboard."""
import argparse
import json
from pathlib import Path
from engine import produce, ollama_generate

ACTIONS = ("idle", "look", "reach", "wave", "hop")
WHEEL = ("still", "roll", "lift")
CAMERAS = ("wide", "medium", "side")
ACTORS = ("bolt", "pixel")

def validate(plan):
    if not isinstance(plan, dict) or not isinstance(plan.get("shots"), list):
        raise ValueError("Expected shots array")
    shots = plan["shots"]
    if not 1 <= len(shots) <= 8:
        raise ValueError("Expected 1-8 shots")
    cleaned = []
    for s in shots:
        if not isinstance(s, dict):
            raise ValueError("Invalid shot")
        if type(s.get("seconds")) is not int or not 1 <= s["seconds"] <= 3:
            raise ValueError("Shot duration must be 1-3 seconds")
        if s.get("actor") not in ACTORS or s.get("action") not in ACTIONS:
            raise ValueError("Unknown actor or action")
        if s.get("wheel") not in WHEEL or s.get("camera") not in CAMERAS:
            raise ValueError("Unknown wheel or camera command")
        cleaned.append({k: s[k] for k in ("seconds","actor","action","wheel","camera")})
    if sum(s["seconds"] for s in cleaned) > 12:
        raise ValueError("Preview duration exceeds 12 seconds")
    return {"shots": cleaned}

def demo(variant="chase"):
    if variant == "chase":
        rows = [("bolt","look","still","wide"),("bolt","reach","roll","side"),
                ("pixel","reach","lift","medium"),("bolt","hop","still","wide")]
    elif variant == "greeting":
        rows = [("pixel","wave","still","medium"),("bolt","wave","still","side"),
                ("pixel","hop","still","wide"),("bolt","look","still","medium")]
    else:
        raise ValueError("Unknown demo")
    return {"shots":[dict(seconds=1,actor=a,action=b,wheel=c,camera=d) for a,b,c,d in rows]}

def compile_episode(title, backend="demo", model="qwen2.5:3b", variant="chase", generator=None):
    if not title.strip():
        raise ValueError("Episode title is required")
    if backend == "demo":
        raw = demo(variant)
    elif backend == "ollama":
        gen = generator or ollama_generate
        story = produce(title, "ollama", model, gen)
        prompt = ("Compress the following robot episode into a 4-shot visual preview. "
                  "Return only JSON object with shots array. Each shot has seconds (integer 1-3), "
                  "actor from "+str(ACTORS)+", action from "+str(ACTIONS)+
                  ", wheel from "+str(WHEEL)+", camera from "+str(CAMERAS)+
                  ". Use only these animation capabilities; total at most 12 seconds. Episode: "
                  +json.dumps(story))
        raw = gen(prompt,model)
    else:
        raise ValueError("Unknown backend")
    return {"title":title.strip(),"backend":backend,"publish_allowed":False,**validate(raw)}

def timeline(plan,fps=12):
    if type(fps) is not int or not 1 <= fps <= 60:
        raise ValueError("Invalid FPS")
    cursor=1
    result=[]
    for shot in validate(plan)["shots"]:
        stop=cursor+shot["seconds"]*fps-1
        result.append({**shot,"start":cursor,"end":stop,"mid":(cursor+stop)//2})
        cursor=stop+1
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--title",default="The Runaway Wheel")
    p.add_argument("--backend",choices=("demo","ollama"),default="demo")
    p.add_argument("--variant",choices=("chase","greeting"),default="chase")
    p.add_argument("--model",default="qwen2.5:3b")
    p.add_argument("--output",default="output/storyboard.json")
    args=p.parse_args()
    plan=compile_episode(args.title,args.backend,args.model,args.variant)
    path=Path(args.output)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(plan,indent=2),encoding="utf-8")
    print(path)

if __name__=="__main__":
    main()
