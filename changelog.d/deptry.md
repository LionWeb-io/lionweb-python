### Added

- `make deptry` checks that imports and declared dependencies agree.
- Optional extra `notebook` (`pip install "lionweb[notebook]"`) that installs IPython.

### Changed

- `lionweb.presentation` raises an `ImportError` explaining how to install IPython when it is
  missing. `import lionweb` does not need IPython.
