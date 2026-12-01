### Changed

- mypy runs with `strict = true` and `warn_unreachable = true` for Python 3.11. Existing errors are
  exempted per lane in `pyproject.toml` and removed lane by lane.
