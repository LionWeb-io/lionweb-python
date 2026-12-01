# deptry: checks that imports match the declared dependencies (missing, unused, transitive,
# misplaced). Configuration: [tool.deptry] in pyproject.toml.
# Fix a finding by declaring the dependency (runtime in [project].dependencies, optional in
# [project.optional-dependencies], tools in [dependency-groups]) or removing the unused one.
# Suppress only with a reason, per rule and package:
#   [tool.deptry.per_rule_ignores]
#   DEP002 = ["pkg"]  # why
.PHONY: deptry

deptry:
	$(RUN) deptry src

QUALITY_TARGETS += deptry
