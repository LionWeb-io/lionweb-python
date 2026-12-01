### Changed

- Development tools are declared in the `dev` dependency group of `pyproject.toml` and locked in
  `uv.lock`; contributors use `uv sync`. `pip install -e ".[dev]"` no longer works, and the
  `dev` extra is removed. `requirements.txt` is removed.
- `make quality` runs all quality checks; `make check` runs `make quality` and the tests.
- Ruff configuration moved to `ruff.toml`.
- CI: tests run on pull requests and on pushes to `main` (`ci.yml`), quality checks run in
  `quality.yml`, workflows have least-privilege permissions and pinned actions.
