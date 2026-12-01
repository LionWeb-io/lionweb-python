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

# Bump version: commits and creates the vX.Y.Z tag
uv run bump2version "$PART"
VERSION=$(sed -n 's/^current_version = //p' .bumpversion.cfg)

# Push the bump commit and the tag. The tag triggers .github/workflows/release.yml, which
# builds, publishes to PyPI (Trusted Publishing) and creates the GitHub release.
git push origin main "v$VERSION"
echo "Pushed v$VERSION. Follow the Release workflow in the Actions tab; the publish job waits for approval."
