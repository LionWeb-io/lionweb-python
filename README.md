# LionWeb Python

[![PyPI version](https://img.shields.io/pypi/v/lionweb)](https://pypi.org/project/lionweb-python/)

This library contains an implementation in Python of the LionWeb specifications.

This library is released under the Apache V2 License.

Read the [Documentation](https://lionweb.io/lionweb-python)

We support Python 3.11 to 3.14

## Development

Install [uv](https://docs.astral.sh/uv/) and run `uv sync`. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Common tasks

All common tasks are available via `make`:

| Command | Description |
|---|---|
| `make check` | Run all quality checks (`make quality`) and the tests |
| `make test-setup` | Build the Docker image required for integration tests (run once) |
| `make test` | Run the test suite |
| `make coverage` | Run tests with coverage and generate an HTML report under `htmlcov/` |
| `make format` | Auto-format code with Ruff |
| `make format-check` | Check formatting without modifying files |
| `make lint` | Lint with Ruff |
| `make lint-fix` | Lint and auto-fix fixable issues |
| `make typecheck` | Type-check with MyPy |
| `make protobuf` | Regenerate Protobuf classes from `Chunk.proto` |

## Build locally

```
pip install build
python -m build
```

## Release process

Releases are built and published to PyPI by CI (`.github/workflows/release.yml`) with
[Trusted Publishing](https://docs.pypi.org/trusted-publishers/): there is no PyPI token, and
every file is uploaded with [PEP 740](https://peps.python.org/pep-0740/) attestations that
tie it to the tagged commit.

1. On `main`, move the entries of the upcoming version into their section in
   `CHANGELOG.md`, commit and push.
2. Run `./release.sh` (or `./release.sh minor` / `./release.sh major`).
3. Approve the `publish` job of the Release workflow (environment `pypi`).

The script checks that you are on a clean `main` in sync with `origin/main`, then:

* bumps the version in `src/lionweb/__init__.py` (the only place it is written;
  `pyproject.toml` reads it from there) and in `.bumpversion.cfg`, committing the
  change and creating the `vX.Y.Z` tag
* pushes `main` and the tag

The tag starts the workflow, which:

* `build`: checks that the tag equals `lionweb.__version__`, builds the sdist and wheel,
  runs `twine check` and uploads `dist/` as an artifact
* `publish`: downloads the artifact and publishes it to PyPI (the only job with
  `id-token: write`)
* `github-release`: creates the GitHub release with the files and the changelog section

Running the workflow manually (`workflow_dispatch`) only runs `build`.
