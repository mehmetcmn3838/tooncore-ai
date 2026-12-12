# TOONCORE AI

Autonomous animation studio — v0.1 prototype.

## Run locally

Python 3.10+; no external dependencies.

```sh
python studio.py
python -m unittest discover -s tests -v
```

The prototype creates a deterministic 30-second episode outline and stores it in SQLite. No AI model, rendering, or publishing is implemented yet. Publishing is disabled by design.

## Roadmap

- [x] Episode planning and job storage prototype
- [ ] Local language model and character continuity
- [ ] Animation and rendering
- [ ] Quality control and human approval
- [ ] YouTube integration and mobile dashboard

Never commit secrets or API credentials. Keep generated databases outside version control.
