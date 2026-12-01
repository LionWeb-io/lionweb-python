# Tools run through uv so that every contributor and CI use the versions in uv.lock.
# In an already activated environment: make RUN= <target>
RUN ?= uv run --locked --

.PHONY: test test-setup coverage protobuf check quality quality-targets

comma := ,
space := $(subst ,, )

# Each make/<tool>.mk appends its target(s) to QUALITY_TARGETS. CI builds its job matrix from
# this list (see .github/workflows/quality.yml), so a new file there creates a new CI job.
QUALITY_TARGETS :=
include $(wildcard make/*.mk)

quality: $(QUALITY_TARGETS)

# Prints the quality targets as a JSON array (used by CI)
quality-targets:
	@printf '[%s]\n' '$(subst $(space),$(comma),$(patsubst %,"%",$(QUALITY_TARGETS)))'

test-setup:
	docker build -t model_repo_for_lwpython_tests -f tests/docker/Dockerfile tests/docker

test:
	PYTHONPATH=src $(RUN) python -m unittest discover tests

coverage:
	$(RUN) coverage run --rcfile=.coveragerc --source=src -m unittest discover tests
	$(RUN) coverage report -m $(COVERAGE_ARGS)
	$(RUN) coverage html
	@echo "HTML report: htmlcov/index.html"

protobuf:
	$(RUN) protoc --proto_path=./src --python_out=./src --mypy_out=./src -I . ./src/lionweb/serialization/proto/Chunk.proto

check: quality test
