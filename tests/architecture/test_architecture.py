"""Architecture rules for the ``lionweb`` package.

The dependencies between packages are checked against an explicit allow-list
(``ALLOWED_PACKAGE_DEPENDENCIES``). The test is the Python counterpart of ``ArchitectureTest.java``
of LionWeb-java. Imports inside functions and under ``TYPE_CHECKING`` count as dependencies.

Metacircularity
---------------
LionCore is defined with the classes of ``lionweb.language``: the elements of a language
(``Concept``, ``Property``, ...) are nodes, and nodes have a classifier, which is itself an
element of a language. The metamodel therefore depends on the node model, and the node model
depends on the metamodel. The cycles between ``language``, ``self`` (the LionCore language
itself), ``model`` and ``model.impl`` are intrinsic to LionWeb and are the only ones that are
expected to remain. Every other cycle in the allow-list is marked "to remove" with the issue
that removes it.

Moving code between modules never breaks these rules, while any new dependency between packages
does. When a new dependency is intended, add it to the allow-list; when one is removed, remove it
from the allow-list too (the test fails for a listed dependency that no longer exists).
"""

import unittest
from collections.abc import Iterable

import grimp

ROOT = "lionweb"
ROOT_PACKAGE = "lionweb"  # name of the pseudo-package made of the modules directly in lionweb/

# Sub-packages, most specific first, so that "model.impl" wins over "model".
PACKAGES = (
    "serialization.data",
    "serialization.proto",
    "model.impl",
    "api",
    "client",
    "generation",
    "language",
    "model",
    "presentation",
    "self",
    "serialization",
    "utils",
)

# Generated code: neither checked as importer nor as imported package.
IGNORED_PACKAGES = frozenset({"serialization.proto"})

ALL_PACKAGES = {ROOT_PACKAGE, *PACKAGES} - IGNORED_PACKAGES

ALLOWED_PACKAGE_DEPENDENCIES: dict[str, set[str]] = {
    # The modules directly in lionweb/ (lionweb_version, autoresolve) import no other package.
    ROOT_PACKAGE: set(),
    "api": {
        "model",
        # api.classifier_instance_resolver uses ProxyNode to represent unresolved references.
        "model.impl",
    },
    "client": {ROOT_PACKAGE, "language", "model", "model.impl", "serialization"},
    "generation": {ROOT_PACKAGE, "language", "model", "serialization"},
    "language": {
        ROOT_PACKAGE,
        # Cycle, intrinsic: metamodel elements are nodes, and nodes have a classifier.
        "model",
        # Cycle, intrinsic: the concrete nodes of model.impl have a classifier of language.
        "model.impl",
        # Cycle, intrinsic: LionCore is defined with the classes of language, and each metamodel
        # element returns its concept from LionCore.
        "self",
        # Classifier uses MetaPointer, a plain data class.
        "serialization.data",
        # Cycle, to remove: #32 (utils becomes a leaf package)
        "utils",
    },
    "model": {
        ROOT_PACKAGE,
        # Cycle, intrinsic: nodes have a classifier, which is a metamodel element.
        "language",
        # Cycle, to remove: #34 (model imports the default node implementation inside a
        # function; model.impl imports model)
        "model.impl",
    },
    "model.impl": {
        ROOT_PACKAGE,
        # Cycle, intrinsic: see language -> model.impl.
        "language",
        # Cycle, to remove: #34 (see model -> model.impl)
        "model",
    },
    "presentation": {"model"},
    "self": {
        ROOT_PACKAGE,
        # Cycle, intrinsic: see language -> self.
        "language",
        "model.impl",
        # Cycle, to remove: #32 (utils becomes a leaf package)
        "utils",
    },
    "serialization": {
        ROOT_PACKAGE,
        "api",
        "language",
        "model",
        "model.impl",
        "self",
        "serialization.data",
    },
    "serialization.data": set(),
    "utils": {
        ROOT_PACKAGE,
        # Cycle, to remove: #32 (see language -> utils)
        "language",
        # Cycle, to remove: #32 (utils is to become a leaf package; through language and
        # model.impl this closes cycles with them)
        "model",
        # Cycle, to remove: #32 (see self -> utils)
        "self",
    },
}

TEST_LIBRARIES = ("unittest", "pytest", "hypothesis", "testcontainers")


def package_of(module: str) -> str | None:
    """Package of a ``lionweb`` module, or None for an external module."""
    if module == ROOT:
        return ROOT_PACKAGE
    if not module.startswith(ROOT + "."):
        return None
    relative = module[len(ROOT) + 1 :]
    for package in PACKAGES:
        if relative == package or relative.startswith(package + "."):
            return package
    return ROOT_PACKAGE


class ArchitectureTest(unittest.TestCase):
    graph: grimp.ImportGraph
    # (importing package, imported package) -> [(importing module, imported module)]
    edges: dict[tuple[str, str], list[tuple[str, str]]]

    @classmethod
    def setUpClass(cls) -> None:
        cls.graph = grimp.build_graph(ROOT, include_external_packages=True)
        cls.edges = {}
        for module in sorted(cls.graph.modules):
            source = package_of(module)
            if source is None or source in IGNORED_PACKAGES:
                continue
            for imported in sorted(cls.graph.find_modules_directly_imported_by(module)):
                target = package_of(imported)
                if target is None or target in IGNORED_PACKAGES or target == source:
                    continue
                cls.edges.setdefault((source, target), []).append((module, imported))

    def _violations(self, sources: Iterable[str] | None, targets: Iterable[str]) -> list[str]:
        """Imports from ``sources`` (None: any package) to ``targets``."""
        source_set = None if sources is None else set(sources)
        target_set = set(targets)
        return [
            f"{module} imports {imported}"
            for (source, target), imports in sorted(self.edges.items())
            if (source_set is None or source in source_set) and target in target_set
            for module, imported in imports
        ]

    # ------------------------------------------------------------------------------------------
    # Package dependencies
    # ------------------------------------------------------------------------------------------

    def test_package_dependencies_are_allowed(self) -> None:
        problems = []
        for (source, target), imports in sorted(self.edges.items()):
            if source not in ALLOWED_PACKAGE_DEPENDENCIES:
                problems.append(f"package {source!r} is not in ALLOWED_PACKAGE_DEPENDENCIES")
            elif target not in ALLOWED_PACKAGE_DEPENDENCIES[source]:
                module, imported = imports[0]
                problems.append(
                    f"{module} imports {imported}: package {source!r} may not depend on "
                    f"{target!r}; allowed: {sorted(ALLOWED_PACKAGE_DEPENDENCIES[source])}. "
                    "Remove the import or, if it is intended, add it to "
                    "ALLOWED_PACKAGE_DEPENDENCIES in tests/architecture/test_architecture.py"
                )
        self.assertEqual([], problems, "Forbidden package dependencies")

    def test_allow_list_has_no_stale_entries(self) -> None:
        stale = [
            f"{source!r} -> {target!r}"
            for source, targets in sorted(ALLOWED_PACKAGE_DEPENDENCIES.items())
            for target in sorted(targets)
            if (source, target) not in self.edges
        ]
        self.assertEqual(
            [],
            stale,
            "ALLOWED_PACKAGE_DEPENDENCIES lists dependencies that no longer exist; remove them",
        )

    def test_allow_list_only_names_known_packages(self) -> None:
        listed = set(ALLOWED_PACKAGE_DEPENDENCIES) | {
            target for targets in ALLOWED_PACKAGE_DEPENDENCIES.values() for target in targets
        }
        self.assertEqual(set(), listed - ALL_PACKAGES)

    # ------------------------------------------------------------------------------------------
    # Layering
    # ------------------------------------------------------------------------------------------

    def test_serialization_is_not_used_by_lower_layers(self) -> None:
        """Serialization sits on top of the model: the model must not know how it is serialized."""
        lower = [
            ROOT_PACKAGE,
            "api",
            "language",
            "self",
            "model",
            "model.impl",
            "utils",
            "serialization.data",
        ]
        self.assertEqual([], self._violations(lower, ["serialization"]))

    def test_serialization_data_is_independent(self) -> None:
        """The data classes are plain data structures: they import no other lionweb package."""
        self.assertEqual([], self._violations(["serialization.data"], ALL_PACKAGES))

    def test_api_only_depends_on_the_model(self) -> None:
        """The repository API uses neither the metamodel nor serialization nor utils."""
        self.assertEqual(
            [], self._violations(["api"], ["language", "self", "serialization", "utils"])
        )

    def test_api_is_only_used_by_serialization(self) -> None:
        others = ALL_PACKAGES - {"api", "serialization"}
        self.assertEqual([], self._violations(others, ["api"]))

    def test_applications_are_not_imported_by_other_packages(self) -> None:
        """client, generation and presentation sit on top: no other package imports them."""
        applications = ["client", "generation", "presentation"]
        self.assertEqual([], self._violations(None, applications))

    # ------------------------------------------------------------------------------------------
    # General rules
    # ------------------------------------------------------------------------------------------

    def test_production_code_does_not_import_test_libraries(self) -> None:
        offenders = []
        for module in sorted(self.graph.modules):
            if package_of(module) is None or package_of(module) in IGNORED_PACKAGES:
                continue
            for imported in sorted(self.graph.find_modules_directly_imported_by(module)):
                if imported.split(".")[0] in TEST_LIBRARIES:
                    offenders.append(f"{module} imports {imported}")
        self.assertEqual([], offenders)


if __name__ == "__main__":
    unittest.main()
