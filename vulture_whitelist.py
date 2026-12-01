# Vulture whitelist: false positives of `make vulture` (confidence >= 80).
# Each entry names an unused name and says why it must stay. Do not add real dead code here:
# remove it instead. Parameters of public functions are not removed or renamed: list them here.
# This file is only read by vulture, never imported.

# Parameter of the public abstract method HasFeatureValues.add_reference_value and of its
# override ProxyNode.add_reference_value (the override only raises). Part of the public API.
referred_node  # noqa: F821
