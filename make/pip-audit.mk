# pip-audit: fails when a locked dependency (runtime or development) has a known vulnerability.
# The lock is exported from uv.lock with hashes (no temporary file) and audited without building
# an environment. quality.yml also runs weekly, so new advisories are reported without waiting
# for a PR.
#
# Fix a finding by upgrading the package (`uv lock --upgrade-package <name>`). If no fix exists,
# ignore the advisory in PIP_AUDIT_IGNORES with a comment giving the reason and a date to
# re-check, for example:
#   # GHSA-xxxx-xxxx-xxxx: affects <feature we do not use>, no fix yet. Re-check by 2027-01-31.
#   PIP_AUDIT_IGNORES += --ignore-vuln GHSA-xxxx-xxxx-xxxx
.PHONY: pip-audit

PIP_AUDIT_IGNORES :=

pip-audit: SHELL := /bin/bash
pip-audit:
	@set -o pipefail; \
	uv export --locked --no-emit-project --format requirements-txt --quiet \
	  | $(RUN) pip-audit --require-hashes --disable-pip $(PIP_AUDIT_IGNORES) -r /dev/stdin

QUALITY_TARGETS += pip-audit
