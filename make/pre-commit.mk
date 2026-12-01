# pre-commit: fast checks on every commit (format, lint, whitespace, yaml/toml), mypy on push.
# Configuration: .pre-commit-config.yaml. Install the git hooks once with:
#   uv run --locked pre-commit install --hook-type pre-commit --hook-type pre-push
.PHONY: pre-commit

pre-commit:
	$(RUN) pre-commit run --all-files --hook-stage pre-commit

QUALITY_TARGETS += pre-commit
