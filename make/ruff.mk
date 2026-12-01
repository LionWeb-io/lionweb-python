# Ruff: lint and formatting. Configuration: ruff.toml.
# Fix findings with `make lint-fix` and `make format`; suppress a finding only with a reason:
#   x = 1  # noqa: E402  # why
# Generated code (src/lionweb/serialization/proto) is excluded per rule in ruff.toml.
.PHONY: lint lint-fix format format-check

lint:
	$(RUN) ruff check src/ tests/

lint-fix:
	$(RUN) ruff check --fix src/ tests/

format:
	$(RUN) ruff format src/ tests/

format-check:
	$(RUN) ruff format --check src/ tests/

QUALITY_TARGETS += lint format-check
