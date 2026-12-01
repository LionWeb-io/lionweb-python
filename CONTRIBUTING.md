# Contributing

## Setup

Install [uv](https://docs.astral.sh/uv/), then, from the repository root:

```
uv sync --locked
```

This creates `.venv` with the package in editable mode and all development tools at the versions
pinned in `uv.lock`. Note: `pip install -e ".[dev]"` no longer works; the development tools are
in the `dev` dependency group (`[dependency-groups]` in `pyproject.toml`), not in an extra.

All `make` targets run the tools through `uv run --locked --`. If you already work in an activated
environment, use `make RUN= <target>`.

## Checks

| Command | What it does |
|---|---|
| `make quality` | Runs every quality check (formatting, lint, type check, ...) |
| `make quality-targets` | Prints the quality checks as a JSON array |
| `make test-setup` | Builds the Docker image needed by some tests (run once) |
| `make test` | Runs the tests |
| `make check` | `make quality` followed by `make test` |
| `make coverage` | Runs the tests with coverage |

Run `make check` before opening a pull request. CI runs the same targets.

## Where checks are defined

- Each check is a file `make/<tool>.mk` that defines its targets and appends them to
  `QUALITY_TARGETS`. The file starts with a comment on what the check does and how to fix or
  suppress a finding. `make quality` runs all of them.
- CI (`.github/workflows/quality.yml`) builds one job per entry of `make quality-targets`, plus a
  single `quality-gate` job that is the required status check. Adding a `make/<tool>.mk` file
  therefore adds a CI job without editing any workflow.
- Tool configuration lives next to the tool: `ruff.toml`, `.coveragerc`, `[tool.mypy]` in
  `pyproject.toml`.
- Tool versions are defined once, in `[dependency-groups] dev` of `pyproject.toml` (pinned with
  `==`) and locked in `uv.lock`. To add or upgrade a tool, edit that list, run `uv lock` and commit
  both files. Do not put tool versions in workflows.

## Suppressions

A suppression carries a reason: `# noqa: RULE  # why`, `# type: ignore[code]  # why`.
Generated code (`src/lionweb/serialization/proto`) is excluded from every check.

## Changelog

Add your entries to the `## Unreleased` section of `CHANGELOG.md`, under the subsections `### Added`,
`### Changed`, `### Fixed` and `### Removed`.

## Workflows

Workflows must declare `permissions:` (top level `contents: read`), pin actions by commit SHA with
a `# vX.Y.Z` comment, use `persist-credentials: false` on checkout, and never use `${{ }}` inside
`run:` (pass values through `env:`).
