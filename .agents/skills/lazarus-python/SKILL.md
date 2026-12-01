---
name: lazarus-python
description: >-
  Develop or troubleshoot Lazarus's Flask app, update dependencies with uv,
  or reproduce its Ruff and unittest pull request checks locally.
---

# Lazarus Python

Run commands from the repository root. App code and templates live in `server/`.
The smoke tests in `testing/test_app.py` use Flask's test client. The README
describes the local app baseline and the flags used by PR checks.

- Use `uv add`, `uv add --dev`, or `uv remove` for dependency changes. Review
  `pyproject.toml` and `uv.lock` together. For an existing checkout or a CI
  reproduction, use `uv sync --locked`. If it reports a stale lockfile,
  investigate the mismatch before regenerating it.
- Check `.python-version`, `pyproject.toml`, and `Dockerfile` when changing
  Python compatibility. The local and CI interpreter is 3.11, and the image
  uses 3.10 with runtime dependencies from the same lockfile.
- Run these checks for app changes. The workflow adds GitHub annotation output
  to the Ruff command and uses the same rule selection.

```sh
uv sync --locked
uv run --locked ruff check --isolated --select F server testing
uv run --locked python -m unittest discover -s testing -v
```

For a manual Flask check, use
`uv run --locked flask --app server.app run --host=127.0.0.1 --port=3000` and
exercise the affected routes using the README's baseline.
