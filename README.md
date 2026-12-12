# TOONCORE AI

Autonomous animation studio — v0.5 prototype.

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

## Blender 3D preview (v0.4)

A separate procedural scene builds reusable robot assemblies, materials, a workshop, animated wheel, articulated arms, lights and moving camera. It renders a fixed 3-second silent test at 360x640 and 12 fps with CPU Cycles, then encodes an MP4 in GitHub Actions.

Locally with Blender and FFmpeg installed:

```sh
blender -b -t 4 --python-exit-code 1 -P render_3d.py
ffmpeg -framerate 12 -start_number 1 -i output/frames3d/frame_%04d.png -c:v libx264 -pix_fmt yuv420p output/preview3d.mp4
```

The workflow **TOONCORE 3D preview** uploads MP4 and editable Blender scene in the `tooncore-3d-preview` artifact. This is a fixed 3D technical preview, not yet a general AI-to-animation system. Full HD, audio, dynamic scene compilation and target-machine performance remain unverified or unimplemented.

## Executable storyboard (v0.5)

```sh
python scene_plan.py --variant chase
```

Set TOONCORE_STORYBOARD=output/storyboard.json before running Blender. The renderer converts validated actor/action/wheel/camera/duration commands into keyframes. The two fixed demo variants (chase and greeting) can be selected in the **TOONCORE storyboard render** workflow. Local AI mode uses two Ollama calls to generate a script and compile it to the restricted action vocabulary:

```sh
python scene_plan.py --backend ollama --title "Robot Surprise"
```

The local Ollama mode is tested with a mock only; actual inference and semantic fidelity need validation. The preview is limited to two robots, a wheel, five actions and three camera views, at most 12 seconds. No automatic publishing.

## Roadmap

- [x] Episode planning and SQLite storage
- [x] Character registry, script writer interface and schema reviewer
- [ ] Real model validation and persistent story continuity
- [x] Fixed 2D storyboard render prototype
- [x] Procedural 3D preview (GitHub render validated)
- [x] Restricted storyboard compiler and Blender integration (render validation pending)
- [ ] General scene compiler, full-length 3D animation and audio
- [ ] Quality control and human approval interface
- [ ] YouTube integration and mobile dashboard

Never commit credentials, generated files or private data.
