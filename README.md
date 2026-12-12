# TOONCORE AI

Autonomous animation studio — v0.3 prototype.

## Run locally

Python 3.10+. The planning engine uses the standard library; render and full tests need Pillow and FFmpeg.

```sh
python -m pip install Pillow==11.3.0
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

## First video prototype

Install FFmpeg and Pillow, then run:

```sh
python render_demo.py
```

The 30-second, silent 480x854, 24 fps H.264 MP4 depicts Bolt and Pixel chasing a runaway wheel. This is a fixed procedural 2D storyboard, not a general AI-script-to-video engine or 3D renderer. The GitHub Actions workflow **TOONCORE demo render** uploads `tooncore-demo-mp4` for download. No YouTube upload occurs.

## Roadmap

- [x] Episode planning and SQLite storage
- [x] Character registry, script writer interface and schema reviewer
- [ ] Real model validation and persistent story continuity
- [x] Fixed 2D storyboard render prototype
- [ ] General scene compiler, 3D animation and audio
- [ ] Quality control and human approval interface
- [ ] YouTube integration and mobile dashboard

Never commit credentials, generated files or private data.
