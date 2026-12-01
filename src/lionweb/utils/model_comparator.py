from typing import cast

from lionweb.language.classifier import Classifier
from lionweb.model import ClassifierInstance
from lionweb.model.annotation_instance import AnnotationInstance
from lionweb.model.node import Node
from lionweb.model.reference_value import ReferenceValue


class ComparisonResult:
    """Accumulates the differences found while comparing two model trees."""

    def __init__(self) -> None:
        self.differences: list[str] = []

    def get_differences(self) -> list[str]:
        """Return the list of differences found so far, as human-readable strings."""
        return self.differences

    def are_equivalent(self) -> bool:
        """Return True if no differences were recorded."""
        return len(self.differences) == 0

    def mark_different_ids(self, context: str, id_a: str, id_b: str):
        self.differences.append(f"{context}: different ids, a={id_a}, b={id_b}")

    def mark_different_annotated(self, context: str, id_a: str, id_b: str):
        self.differences.append(f"{context}: different annotated ids, a={id_a}, b={id_b}")

    def mark_different_concept(
        self, context: str, node_id: str, concept_id_a: str, concept_id_b: str
    ):
        self.differences.append(
            f"{context} (id={node_id}): different concepts, a={concept_id_a}, b={concept_id_b}"
        )

    def mark_different_property_value(
        self,
        context: str,
        node_id: str,
        property_name: str,
        value_a: object,
        value_b: object,
    ):
        self.differences.append(
            f"{context} (id={node_id}): different property value for {property_name}, a={value_a}, b={value_b}"
        )

    def mark_different_number_of_children(
        self,
        context: str,
        node_id: str,
        containment_name: str,
        children_a: int,
        children_b: int,
    ):
        self.differences.append(
            f"{context} (id={node_id}): different number of children for {containment_name}, a={children_a}, b={children_b}"
        )

    def mark_different_children(
        self,
        context: str,
        node_id: str,
        containment_name: str,
        children_a: list[str | None],
        children_b: list[str | None],
    ):
        self.differences.append(
            f"{context} (id={node_id}): different of children for {containment_name}, a={children_a}, b={children_b}"
        )

    def mark_different_number_of_references(
        self,
        context: str,
        node_id: str,
        reference_name: str,
        children_a: int,
        children_b: int,
    ):
        self.differences.append(
            f"{context} (id={node_id}): different number of referred for {reference_name}, a={children_a}, b={children_b}"
        )

    def mark_different_referred_id(
        self,
        context: str,
        node_id: str,
        reference_name: str,
        index: int,
        referred_a: str | None,
        referred_b: str | None,
    ):
        self.differences.append(
            f"{context} (id={node_id}): different referred id for {reference_name} index {index}, a={referred_a}, b={referred_b}"
        )

    def mark_different_resolve_info(
        self,
        context: str,
        node_id: str,
        reference_name: str,
        index: int,
        resolve_info_a: str | None,
        resolve_info_b: str | None,
    ):
        self.differences.append(
            f"{context} (id={node_id}): different resolve info for {reference_name} index {index}, a={resolve_info_a}, b={resolve_info_b}"
        )

    def mark_incompatible(self):
        self.differences.append("incompatible instances")
        return self

    def mark_different_number_of_annotations(self, context: str, na: int, nb: int):
        self.differences.append(f"{context} different number of annotations ({na} != {nb})")

    def mark_different_annotation(self, context: str, i: int):
        self.differences.append(f"{context} annotation {i} is different")

    def __str__(self) -> str:
        return f"ComparisonResult: {self.differences}"


class ModelComparator:
    """Compares two model trees node-by-node, collecting differences.

    Containments listed in `unordered_links` are compared as sets (matched by
    ID after sorting) rather than positionally, which is useful for links whose
    order is not semantically significant.
    """

    def __init__(self, unordered_links: list | None = None) -> None:
        self.unordered_links = unordered_links if unordered_links is not None else []

    def compare(self, node_a: Node, node_b: Node) -> ComparisonResult:
        """Compare two node trees and return the differences found.

        Args:
            node_a: The first tree to compare.
            node_b: The second tree to compare.

        Returns:
            ComparisonResult: The differences found between the two trees.
        """
        comparison_result = ComparisonResult()
        self._compare_nodes(node_a, node_b, comparison_result, "<root>")
        return comparison_result

    def _compare_properties(
        self,
        concept: Classifier,
        node_a: ClassifierInstance,
        node_b: ClassifierInstance,
        comparison_result: ComparisonResult,
        context: str,
    ):
        for property in concept.all_properties():
            value_a = node_a.get_property_value(property=property)
            value_b = node_b.get_property_value(property=property)
            if value_a != value_b:
                comparison_result.mark_different_property_value(
                    context,
                    cast(str, node_a.id),
                    property.qualified_name(),
                    value_a,
                    value_b,
                )

    def _compare_references(
        self,
        concept: Classifier,
        node_a: ClassifierInstance,
        node_b: ClassifierInstance,
        comparison_result: ComparisonResult,
        context: str,
    ):
        for reference in concept.all_references():
            value_a = node_a.get_reference_values(reference)
            value_b = node_b.get_reference_values(reference)
            if len(value_a) != len(value_b):
                comparison_result.mark_different_number_of_references(
                    context,
                    cast(str, node_a.id),
                    reference.qualified_name(),
                    len(value_a),
                    len(value_b),
                )
            else:
                for i, (ref_a, ref_b) in enumerate(zip(value_a, value_b)):
                    if not isinstance(ref_a, ReferenceValue):
                        raise ValueError(f"Expected a ReferenceValue, got {ref_a!r}")
                    if not isinstance(ref_b, ReferenceValue):
                        raise ValueError(f"Expected a ReferenceValue, got {ref_b!r}")
                    if ref_a.get_referred_id() != ref_b.get_referred_id():
                        comparison_result.mark_different_referred_id(
                            context,
                            cast(str, node_a.id),
                            reference.qualified_name(),
                            i,
                            ref_a.get_referred_id(),
                            ref_b.get_referred_id(),
                        )
                    if ref_a.resolve_info != ref_b.resolve_info:
                        comparison_result.mark_different_resolve_info(
                            context,
                            cast(str, node_a.id),
                            reference.qualified_name(),
                            i,
                            ref_a.resolve_info,
                            ref_b.resolve_info,
                        )

    def _compare_containments(
        self,
        concept: Classifier,
        node_a: ClassifierInstance,
        node_b: ClassifierInstance,
        comparison_result: ComparisonResult,
        context: str,
    ):
        for containment in concept.all_containments():
            value_a = node_a.get_children(containment)
            value_b = node_b.get_children(containment)
            if len(value_a) != len(value_b):
                comparison_result.mark_different_number_of_children(
                    context,
                    cast(str, node_a.id),
                    containment.qualified_name(),
                    len(value_a),
                    len(value_b),
                )
            else:
                if containment in self.unordered_links:
                    children_a = sorted(value_a, key=lambda x: x.id)
                    children_b = sorted(value_b, key=lambda x: x.id)
                    children_a_ids = [c.id for c in children_a]
                    children_b_ids = [c.id for c in children_b]
                    if children_a_ids == children_b_ids:
                        for i, (child_a, child_b) in enumerate(zip(children_a, children_b)):
                            self._compare_nodes(
                                child_a,
                                child_b,
                                comparison_result,
                                f"{context}/{containment.get_name()}[{i}]",
                            )
                    else:
                        comparison_result.mark_different_children(
                            f"{context}/{containment.get_name()}",
                            cast(str, node_a.id),
                            cast(str, containment.get_name()),
                            children_a_ids,
                            children_b_ids,
                        )
                else:
                    for i, (child_a, child_b) in enumerate(zip(value_a, value_b)):
                        self._compare_nodes(
                            child_a,
                            child_b,
                            comparison_result,
                            f"{context}/{containment.get_name()}[{i}]",
                        )

    def _compare_annotations(
        self,
        concept: Classifier,
        node_a: ClassifierInstance,
        node_b: ClassifierInstance,
        comparison_result: ComparisonResult,
        context: str,
    ):
        if len(node_a.get_annotations()) != len(node_b.get_annotations()):
            comparison_result.mark_different_number_of_annotations(
                context, len(node_a.get_annotations()), len(node_b.get_annotations())
            )
        for i, (a, b) in enumerate(zip(node_a.get_annotations(), node_b.get_annotations())):
            if a.id != b.id:
                comparison_result.mark_different_annotation(context, i)

    def _compare_features(
        self,
        concept: Classifier,
        node_a: ClassifierInstance,
        node_b: ClassifierInstance,
        comparison_result: ComparisonResult,
        context: str,
    ):
        self._compare_properties(concept, node_a, node_b, comparison_result, context)
        self._compare_references(concept, node_a, node_b, comparison_result, context)
        self._compare_containments(concept, node_a, node_b, comparison_result, context)
        self._compare_annotations(concept, node_a, node_b, comparison_result, context)

    def _mark_different_concept(
        self,
        node_a: ClassifierInstance,
        node_b: ClassifierInstance,
        comparison_result: ComparisonResult,
        context: str,
    ):
        comparison_result.mark_different_concept(
            context,
            cast(str, node_a.id),
            cast(str, node_a.get_classifier().id),
            cast(str, node_b.get_classifier().id),
        )

    def _compare_nodes(
        self,
        node_a: Node,
        node_b: Node,
        comparison_result: ComparisonResult,
        context: str,
    ):
        if node_a.id != node_b.id:
            comparison_result.mark_different_ids(
                context, cast(str, node_a.id), cast(str, node_b.id)
            )
        else:
            if node_a.get_classifier().id == node_b.get_classifier().id:
                concept = node_a.get_classifier()
                self._compare_features(concept, node_a, node_b, comparison_result, context)
            else:
                self._mark_different_concept(node_a, node_b, comparison_result, context)

    def _compare_annotation_instances(
        self,
        node_a: AnnotationInstance,
        node_b: AnnotationInstance,
        comparison_result: ComparisonResult,
        context: str,
    ):
        if node_a.id != node_b.id:
            comparison_result.mark_different_ids(
                context, cast(str, node_a.id), cast(str, node_b.id)
            )
        else:
            if node_a.get_annotation_definition().id == node_b.get_annotation_definition().id:
                concept = node_a.get_annotation_definition()
                if cast(Node, node_a.get_parent()).id != cast(Node, node_b.get_parent()).id:
                    comparison_result.mark_different_annotated(
                        context, cast(str, node_a.id), cast(str, node_b.id)
                    )

                self._compare_features(concept, node_a, node_b, comparison_result, context)
            else:
                self._mark_different_concept(node_a, node_b, comparison_result, context)
