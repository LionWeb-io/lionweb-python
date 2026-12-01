# import-linter: contracts on the dependencies between packages. Configuration: .importlinter.
# The contracts state the intended architecture and also catch indirect imports.
# Fix a finding by removing the import. If a tolerated exception is really needed, add an
# `ignore_imports` entry to the contract in .importlinter with a comment saying why.
.PHONY: import-linter

import-linter:
	$(RUN) lint-imports

QUALITY_TARGETS += import-linter
