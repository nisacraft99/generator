"""Bewertet generierte Testfälle mit vier Metriken."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ..resources import Resources
from .ac_coverage import evaluate_ac_coverage
from .navigation import (
    evaluate_navigation_path,
    evaluate_target_node_coverage,
    path_not_evaluated,
    target_nodes_not_evaluated,
)
from .role_coverage import evaluate_role_coverage

# Nur diese Funktion wird von außen genutzt.
__all__ = ["evaluate_test_cases"]


def evaluate_test_cases(
    resources: Resources,
    story_id: str,
    story: str,
    ac_blob: str,
    cases: list[dict[str, Any]],
    use_ui_context: bool,
    judge_state: dict[str, Any] | None = None,
    persist: Callable[[], None] | None = None,
) -> dict[str, Any]:
    """Berechnet alle vier Metriken. Die Navigations-Metriken nur mit UI-Kontext."""
    # Im Bulk-Lauf werden die Judge-Urteile direkt gespeichert.
    ac = evaluate_ac_coverage(resources.client, story, cases, ac_blob, judge_state, persist)

    if use_ui_context:
        target_node = evaluate_target_node_coverage(resources.ui_context, resources.navigation_targets, story_id, cases)
        navigation = evaluate_navigation_path(resources.ui_context, resources.navigation_targets, story_id, cases)
    else:
        target_node = target_nodes_not_evaluated()
        navigation = path_not_evaluated()

    return {
        "ac": ac,
        "target_node": target_node,
        "navigation_path": navigation,
        "role": evaluate_role_coverage(story, ac_blob, cases),
    }
