# mypy: static type checking. Configuration: [tool.mypy] in pyproject.toml.
# Suppress a finding only with a reason:
#   x = f()  # type: ignore[code]  # why
.PHONY: typecheck

typecheck:
	$(RUN) mypy src/

QUALITY_TARGETS += typecheck
