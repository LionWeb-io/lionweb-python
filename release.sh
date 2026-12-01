#!/bin/bash
# Bumps the version and pushes the tag; CI builds and publishes to PyPI. See "Release process" in README.md.
# Usage: ./release.sh [patch|minor|major]   (default: patch)

set -euo pipefail

PART="${1:-patch}"
case "$PART" in
  patch|minor|major) ;;
  *) echo "Usage: $0 [patch|minor|major]" >&2; exit 1 ;;
esac

# Only release an up-to-date, clean main
if [ "$(git branch --show-current)" != "main" ]; then
  echo "Releases must be made from main" >&2; exit 1
fi
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "There are uncommitted changes" >&2; exit 1
fi
git fetch origin main --tags
if [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/main)" ]; then
  echo "Local main is not in sync with origin/main" >&2; exit 1
fi

# The entries of the release are in the "## Unreleased" section of CHANGELOG.md
if ! grep -qx '## Unreleased' CHANGELOG.md; then
  echo "CHANGELOG.md has no '## Unreleased' section" >&2; exit 1
fi
if [ -z "$(awk '/^## Unreleased$/ {s=1; next} /^## / {s=0} s && NF' CHANGELOG.md)" ]; then
  echo "The '## Unreleased' section of CHANGELOG.md is empty" >&2; exit 1
fi
NEW_VERSION=$(uv run bump2version --dry-run --list "$PART" | sed -n 's/^new_version=//p')
if [ -z "$NEW_VERSION" ]; then
  echo "Could not compute the new version" >&2; exit 1
fi

# Rename "## Unreleased" to "## <new version>" and stage it, so that it is part of the bump commit
sed -i.bak "s/^## Unreleased\$/## $NEW_VERSION/" CHANGELOG.md && rm CHANGELOG.md.bak
git add CHANGELOG.md

# Bump version: commits (including the staged CHANGELOG.md) and creates the vX.Y.Z tag
uv run bump2version --allow-dirty "$PART"
VERSION=$(sed -n 's/^current_version = //p' .bumpversion.cfg)

# Push the bump commit and the tag. The tag triggers .github/workflows/release.yml, which
# builds, publishes to PyPI (Trusted Publishing) and creates the GitHub release.
git push origin main "v$VERSION"
echo "Pushed v$VERSION. Follow the Release workflow in the Actions tab; the publish job waits for approval."
