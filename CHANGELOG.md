# Changelog

All notable changes to this project will be documented in this file.

## Unreleased

### Added

- `make deptry` checks that imports and declared dependencies agree.
- Optional extra `notebook` (`pip install "lionweb[notebook]"`) that installs IPython.

### Changed

- Development tools are declared in the `dev` dependency group of `pyproject.toml` and locked in
  `uv.lock`; contributors use `uv sync`. `pip install -e ".[dev]"` no longer works, and the
  `dev` extra is removed. `requirements.txt` is removed.
- `make quality` runs all quality checks; `make check` runs `make quality` and the tests.
- Ruff configuration moved to `ruff.toml`.
- CI: tests run on pull requests and on pushes to `main` (`ci.yml`), quality checks run in
  `quality.yml`, workflows have least-privilege permissions and pinned actions.
- `lionweb.presentation` raises an `ImportError` explaining how to install IPython when it is
  missing. `import lionweb` does not need IPython.

## 0.4.6

### Added

- `LanguageFactory.concept` accepts `extends`, `implements`, `abstract` and `partition`;
  `LanguageFactory.annotation` accepts `extends` and `implements`.
- `LanguageFactory` accepts `dependencies`, added to the built language.
- Types, extended and implemented classifiers passed to the factories can be elements of
  other languages (for example `LionCoreBuiltins.get_node()` or a concept of a language
  the new one depends on). Before, they were looked up by name in the language being
  built. A factory of another `LanguageFactory` is rejected with a clear error.

### Fixed

- `LanguageFactory.build` creates the elements in the order in which they are declared.
  Before, it created all primitive types, then all enumerations, then all classifiers.
- `set_extends` on a concept factory was ignored.

### Changed

- `ClassifierFactory.populate` takes the map of the built elements.

## 0.4.5

### Fixed

- Serialization output is now deterministic: serializing the same tree gives the
  same result in every process. Before, both the order of the nodes
  (`serialize_tree_to_json_element`, protobuf `serialize_tree`) and the order of the
  properties within a node depended on Python's hash randomization. Nodes are now
  serialized in tree order.

### Changed

- `Classifier.all_ancestors()` returns a `list` instead of a `set`, in a
  deterministic order: breadth-first, following the direct ancestors in declaration
  order.

## 0.4.4

### Fixed

- `import lionweb.language` (and `lionweb.serialization`, `lionweb.self.lioncore`,
  `lionweb.generation`) no longer fails with a circular import when it is the
  first `lionweb` import in the process. The autoresolve prefix constants moved
  to `lionweb.autoresolve`, so `lionweb.model` no longer imports the
  `lionweb.utils` package. `lionweb.utils.autoresolve` has been removed.

## 0.4.3

### Changed

- Added `__all__` to the `lionweb.language`, `lionweb.model`, `lionweb.model.impl`,
  `lionweb.self`, `lionweb.presentation`, `lionweb.utils`, `lionweb.serialization`
  and `lionweb.generation` packages to explicitly control their public API.
- Replaced generic `RuntimeError`/`ValueError` usages with more specific exception
  types where it improves clarity and lets callers handle failures precisely:
  - `lionweb.serialization.classifier_resolver.UnresolvedClassifierError` is now
    raised by `ClassifierResolver` when a classifier, concept, or annotation
    cannot be resolved from a `MetaPointer`.
  - `lionweb.utils.language_validator.InvalidLanguageError` is now raised by
    `LanguageValidator.ensure_is_valid` when a `Language` fails validation,
    carrying the offending language and its `ValidationResult`.
- Rewrote the `isinstance`-chain in `LanguageValidator.check_ancestors_helper`
  using `match`/`case` pattern matching for clarity.
- Added Google-style docstrings (with typed `Args`/`Returns`/`Raises` sections)
  to `ClassifierResolver` and `LanguageValidator`.
- Tightened type hints (e.g. `Sequence[object]`, forward-referenced `Concept`/
  `Annotation` dictionaries) in `ClassifierResolver` and `LanguageValidator`.

### Removed

- Removed `ROADMAP.md`; the items it tracked have been addressed.
