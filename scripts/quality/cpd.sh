#!/usr/bin/env bash
# Runs PMD CPD (copy/paste detector) on the production sources.
# Downloads a pinned PMD release into .cache/pmd, verifying its SHA-256. Requires Java.
set -euo pipefail

PMD_VERSION="7.30.0"
PMD_SHA256="14fbf34dbcb51e895e27c33898cd6d7e9d028b1cc22ae23a5e8b100f7538446e"
MIN_TOKENS=100

cd "$(dirname "$0")/../.."

if ! command -v java >/dev/null 2>&1; then
  echo "error: 'java' not found; PMD CPD needs a Java runtime (11 or later)." >&2
  exit 2
fi

CACHE=".cache/pmd"
PMD_HOME="$CACHE/pmd-bin-$PMD_VERSION"
if [ ! -x "$PMD_HOME/bin/pmd" ]; then
  mkdir -p "$CACHE"
  ZIP="$CACHE/pmd-dist-$PMD_VERSION-bin.zip"
  curl -fsSL --retry 3 -o "$ZIP" \
    "https://github.com/pmd/pmd/releases/download/pmd_releases/$PMD_VERSION/pmd-dist-$PMD_VERSION-bin.zip"
  if command -v sha256sum >/dev/null 2>&1; then
    ACTUAL=$(sha256sum "$ZIP" | cut -d' ' -f1)
  else
    ACTUAL=$(shasum -a 256 "$ZIP" | cut -d' ' -f1)
  fi
  if [ "$ACTUAL" != "$PMD_SHA256" ]; then
    rm -f "$ZIP"
    echo "error: SHA-256 mismatch for PMD $PMD_VERSION: expected $PMD_SHA256, got $ACTUAL" >&2
    exit 2
  fi
  unzip -q -o "$ZIP" -d "$CACHE"
  rm -f "$ZIP"
fi

exec "$PMD_HOME/bin/pmd" cpd --language python --minimum-tokens "$MIN_TOKENS" \
  --dir src/lionweb --exclude src/lionweb/serialization/proto "$@"
