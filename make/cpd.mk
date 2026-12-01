# Duplication check: PMD CPD, 100 tokens, production sources (src/lionweb, generated proto excluded).
# Same check and threshold as LionWeb-JVM. Needs Java; the script downloads a pinned PMD into .cache/pmd.
# Fix a finding by extracting the shared code; there is no suppression mechanism.
.PHONY: cpd

cpd:
	scripts/quality/cpd.sh

QUALITY_TARGETS += cpd
