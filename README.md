# TOONCORE AI

Autonomous animation studio — v0.2 prototype.

## Run locally

Python 3.10+; no external Python packages.

```sh
python engine.py
python -m unittest discover -s tests -v
```

Demo mode uses a fixed sample story, not AI. Episode JSON and SQLite records are stored under data/. The original v0.1 planner remains available via studio.py.

## Local AI mode

Install Ollama separately, start its local service, then download the model (requires internet initially):

```sh
ollama pull qwen2.5:3b
python engine.py --backend ollama --title "The Lost Bolt"
```

The model receives a reusable character bible and scene contract. Invalid scene structure, durations or character IDs are rejected. The real Ollama integration has not yet been tested on the target machine. There is no silent fallback to the demo. Human review and originality checks are still required; publishing is disabled.

## Roadmap

- [x] Episode planning and SQLite storage
- [x] Character registry, script writer interface and schema reviewer
- [ ] Real model validation and persistent story continuity
- [ ] Animation, audio and rendering
- [ ] Quality control and human approval interface
- [ ] YouTube integration and mobile dashboard

Never commit credentials, generated files or private data.
