# Dead code check: vulture at confidence 80 (unused variables, arguments, imports, unreachable code).
# Lower confidence levels need knowledge of the users of a library and are not checked.
# Fix a finding by removing the dead code. Parameters of public functions are not removed or
# renamed: add them to vulture_whitelist.py with a comment saying why. Generated code
# (src/lionweb/serialization/proto) is excluded.
.PHONY: vulture

vulture:
	$(RUN) vulture src/lionweb vulture_whitelist.py --min-confidence 80 --exclude "*/proto/*"

QUALITY_TARGETS += vulture
