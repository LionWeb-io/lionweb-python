# Changelog fragments

Pull requests do not edit `CHANGELOG.md`. Each pull request adds one file `changelog.d/<key>.md`,
where `<key>` is the short name of the change (for example the branch name without `quality/`).

Format:

- the first line is the section: `### Added`, `### Changed`, `### Fixed` or `### Removed`;
- then a blank line and one bullet per entry (wrap lines at 100 characters).

```
### Changed

- `make check` runs `make quality` and the tests.
```

A fragment with entries in several sections repeats the section line before each group.
When the release is prepared the fragments are folded into the section of the new version of
`CHANGELOG.md` and deleted. This file is not a fragment and stays.
